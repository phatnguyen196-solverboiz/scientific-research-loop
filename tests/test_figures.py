import csv
import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/scientific-research-loop"
RENDERER = SKILL / "scripts/render_figures.py"
EXAMPLES = SKILL / "assets/figure-example"
MPL_AVAILABLE = all(importlib.util.find_spec(name) is not None for name in ("matplotlib", "PIL", "numpy"))


@unittest.skipUnless(MPL_AVAILABLE, "Install the optional figure dependencies.")
class TestFigures(unittest.TestCase):
    def test_publication_exports_and_integrity(self):
        from PIL import Image

        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory) / "figure"
            process = self.command(EXAMPLES / "results.json", out)
            self.assertEqual(process.returncode, 0, process.stderr)
            manifest = json.loads((out / "figure-manifest.json").read_text(encoding="utf-8"))
            self.assertEqual([3, 96], [row["data_rows"] for row in manifest["panels"]])
            for name, expected in manifest["files"].items():
                self.assertEqual(hashlib.sha256((out / name).read_bytes()).hexdigest(), expected)
            for panel in manifest["panels"]:
                self.assertEqual(hashlib.sha256((EXAMPLES / panel["source"]).read_bytes()).hexdigest(),
                                 panel["sha256"])
            self.assertTrue((out / "figure.pdf").read_bytes().startswith(b"%PDF"))
            self.assertIn('Paired MAE gain', (out / "figure.svg").read_text(encoding="utf-8"))
            with (out / "panel-B-data.csv").open(encoding="utf-8",newline="") as handle:
                panel = csv.DictReader(handle)
                self.assertEqual(set(panel.fieldnames),{"_source_record","baseline_mae","candidate_mae","seed","condition"})
                self.assertEqual(len(list(panel)),96)
            self.assertEqual(self.command(EXAMPLES / "results.json", out, "--verify").returncode,0)
            with (out / "panel-B-data.csv").open("a",encoding="utf-8") as handle:
                handle.write("changed\n")
            self.assertEqual(self.command(EXAMPLES / "results.json", out, "--verify").returncode,2)
            with Image.open(out / "figure.png") as png, Image.open(out / "figure.tiff") as tiff:
                self.assertEqual(png.size, tiff.size)
                self.assertAlmostEqual(tiff.info["dpi"][0],350,places=0)
            self.assertEqual(self.command(EXAMPLES / "results.json", out).returncode,2)

    def test_rejects_wrong_sample_count_and_unmarked_images(self):
        with tempfile.TemporaryDirectory() as directory:
            tmp = Path(directory)
            example = EXAMPLES / "results.json"
            recipe = json.loads(example.read_bytes())
            shutil.copyfile(EXAMPLES / "estimates.csv", tmp / "estimates.csv")
            recipe["panels"][0]["expected_n"] = 100
            spec = tmp / "spec.json"
            spec.write_text(json.dumps(recipe),encoding="utf-8")
            out = tmp / "failed"
            result = self.command(spec, out)
            self.assertEqual(result.returncode,2)
            self.assertIn("expected 100 rows",result.stderr)
            self.assertFalse(out.exists())
            example = EXAMPLES / "raster.json"
            recipe = json.loads(example.read_bytes())
            shutil.copyfile(EXAMPLES / "simulated-raster.pgm", tmp / "simulated-raster.pgm")
            del recipe["panels"][0]["image_status"]
            spec.write_text(json.dumps(recipe),encoding="utf-8")
            result = self.command(spec, out)
            self.assertEqual(result.returncode,2)
            self.assertIn("Declare image_status",result.stderr)

    def test_publication_rejects_undeclared_limits_and_requires_interval_type(self):
        with tempfile.TemporaryDirectory() as directory:
            tmp = Path(directory)
            recipe = json.loads((EXAMPLES / "results.json").read_bytes())
            recipe["panels"] = recipe["panels"][:1]
            recipe["ncols"] = 1
            recipe["formats"] = ["svg"]
            shutil.copyfile(EXAMPLES / "estimates.csv", tmp / "estimates.csv")
            panel = recipe["panels"][0]
            spec, out = tmp/"recipe.json",tmp/"result"
            panel["xlim"] = [0,0.04]
            spec.write_text(json.dumps(recipe),encoding="utf-8")
            self.assertIn("saturate source rows",self.command(spec,out).stderr)
            panel["clipping_reason"] = "Zoom complements the full range provided separately."
            spec.write_text(json.dumps(recipe),encoding="utf-8")
            rendered = self.command(spec,out)
            self.assertEqual(rendered.returncode,0,rendered.stderr)
            result = json.loads((out/"figure-manifest.json").read_bytes())
            self.assertEqual(result["panels"][0]["outside_display"],{"x":[1,2]})
            del panel["uncertainty"]
            spec.write_text(json.dumps(recipe),encoding="utf-8")
            self.assertIn("Declare uncertainty",self.command(spec,tmp/"no-interval-type").stderr)

    def test_ecdf_matches_raw_values_and_forbids_mismatched_comparison_scales(self):
        with tempfile.TemporaryDirectory() as directory:
            tmp = Path(directory)
            shutil.copyfile(EXAMPLES / "ecdf-data.csv", tmp / "ecdf-data.csv")
            recipe = json.loads((EXAMPLES / "comparable-ecdf.json").read_bytes())
            recipe["formats"] = ["svg"]
            spec=tmp/"recipe.json"
            spec.write_text(json.dumps(recipe),encoding="utf-8")
            out=tmp/"result"
            result=self.command(spec,out)
            self.assertEqual(result.returncode,0,result.stderr)
            manifest=json.loads((out/"figure-manifest.json").read_bytes())
            panel=manifest["panels"][1]
            calculated=panel["computed_coordinates"]["Selected"]
            with (out/"panel-B-data.csv").open(encoding="utf-8",newline="") as handle:
                observed=sorted(float(r["mae"]) for r in csv.DictReader(handle) if r["method"]=="Selected")
            self.assertEqual(calculated["x"],sorted(set(observed)))
            self.assertEqual(calculated["fraction"],[sum(y<=x for y in observed)/len(observed) for x in calculated["x"]])
            recipe["panels"][1]["x_unit"]="percent"
            spec.write_text(json.dumps(recipe),encoding="utf-8")
            self.assertIn("Inconsistent scale",self.command(spec,tmp/"error").stderr)

    def test_pixel_duplicates_survive_reencoding_and_dpi_uses_original_pixels(self):
        from PIL import Image

        with tempfile.TemporaryDirectory() as directory:
            tmp = Path(directory)
            with Image.open(EXAMPLES/"simulated-raster.pgm") as original:
                original.save(tmp/"a.png")
                original.save(tmp/"b.tiff")
            self.assertNotEqual((tmp/"a.png").read_bytes(),(tmp/"b.tiff").read_bytes())
            recipe=json.loads((EXAMPLES/"raster.json").read_bytes())
            recipe["formats"]=["png"]
            panel=recipe["panels"][0]
            panel["source"]="a.png"
            recipe["panels"].append(dict(panel,source="b.tiff"))
            spec=tmp/"recipe.json"
            spec.write_text(json.dumps(recipe),encoding="utf-8")
            self.assertIn("identical decoded pixels",self.command(spec,tmp/"duplicate").stderr)
            recipe["panels"][1]["reuse_reason"]="The same calibration image is intentionally reused."
            spec.write_text(json.dumps(recipe),encoding="utf-8")
            out=tmp/"declared"
            result=self.command(spec,out)
            self.assertEqual(result.returncode,0,result.stderr)
            manifest=json.loads((out/"figure-manifest.json").read_bytes())
            self.assertEqual(manifest["panels"][1]["identical_pixels_to_panel"],"A")
            panel["min_effective_dpi"]=300
            spec.write_text(json.dumps(recipe),encoding="utf-8")
            self.assertIn("effective raster resolution",self.command(spec,tmp/"low-res").stderr)

    @staticmethod
    def command(recipe, out, *options):
        return subprocess.run([sys.executable, str(RENDERER), "--recipe", str(recipe), "--out", str(out), *options],
                              env=dict(os.environ,PYTHONDONTWRITEBYTECODE="1"),
                              text=True,capture_output=True)

    def test_rotated_reflected_image_is_flagged(self):
        from PIL import Image

        with tempfile.TemporaryDirectory() as directory:
            tmp=Path(directory)
            with Image.open(EXAMPLES/"simulated-raster.pgm") as original:
                original.save(tmp/"plain.png")
                transformed=original.transpose(Image.Transpose.ROTATE_90).transpose(Image.Transpose.FLIP_LEFT_RIGHT)
                transformed.save(tmp/"reoriented.png")
            recipe=json.loads((EXAMPLES/"raster.json").read_bytes())
            recipe["formats"]=["png"]
            recipe["panels"][0]["source"]="plain.png"
            recipe["panels"].append(dict(recipe["panels"][0],source="reoriented.png"))
            spec=tmp/"spec.json"
            spec.write_text(json.dumps(recipe),encoding="utf-8")
            result=self.command(spec,tmp/"blocked")
            self.assertEqual(result.returncode,2)
            self.assertIn("after a rotation or reflection",result.stderr)
            recipe["panels"][1]["reuse_reason"]="Rotated copy visualizes the documented orientation change."
            spec.write_text(json.dumps(recipe),encoding="utf-8")
            out=tmp/"accepted"
            result=self.command(spec,out)
            self.assertEqual(result.returncode,0,result.stderr)
            report=json.loads((out/"figure-manifest.json").read_bytes())
            self.assertEqual(report["panels"][1]["rotated_or_reflected_pixels_to_panel"],"A")
