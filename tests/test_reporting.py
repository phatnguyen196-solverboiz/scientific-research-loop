import copy
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"skills/scientific-research-loop/scripts"))
from researchloop.ledger import Ledger, StudyError, read
from researchloop.reporting import audit_outcomes


class TestReporting(unittest.TestCase):
    def setUp(self):
        self.ledger=Ledger(ROOT/"studies/denoising",ROOT/"evidence/reference")
        self.claims=read(ROOT/"paper/claim-map.json")
        self.crosswalk=read(ROOT/"paper/outcome-crosswalk.json")

    def test_real_paper_covers_each_primary_and_planned_secondary(self):
        coverage=audit_outcomes(self.ledger,self.claims,self.crosswalk)
        self.assertTrue(coverage["complete"])
        self.assertEqual(coverage["confirmation"],"completed")
        self.assertEqual([r["status"] for r in coverage["outcomes"]],["reported"]*6)
        self.assertTrue(coverage["outcomes"][1]["criterion"]["passed"])

    def test_development_copy_cannot_substitute_for_confirmation(self):
        claims=copy.deepcopy(self.claims)
        claims["clean_lo"]["run_id"]="dev-001"
        claims["clean_lo"]["split"]="dev"
        coverage=audit_outcomes(self.ledger,claims,self.crosswalk,{"clean_guard":"A primary endpoint was missed."})
        self.assertFalse(coverage["complete"])
        self.assertEqual(coverage["missing"],["clean_guard"])

    def test_changed_export_or_secondary_omission_stays_visible(self):
        claims=copy.deepcopy(self.claims)
        claims["spike_lo"]["candidate_sha256"]="0"*64
        with self.assertRaisesRegex(StudyError,"unverified evidence"):
            audit_outcomes(self.ledger,claims,self.crosswalk)
        claims["spike_lo"]=self.claims["spike_lo"]
        del claims["sun_abl"]
        coverage=audit_outcomes(self.ledger,claims,self.crosswalk,{"historical_shape_smoothing_ablation":"Restricted artifact."})
        self.assertTrue(coverage["complete"])
        last=coverage["outcomes"][-1]
        self.assertEqual(last["status"],"omitted_with_reason")
        self.assertEqual(last["reason"],"Restricted artifact.")

    def test_paper_build_reports_unopened_confirmation(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            study=root/"study"
            shutil.copytree(self.ledger.study,study)
            protocol=read(study/"protocol.json")
            protocol["max_dev_runs"]=1
            protocol["gates"][0]["threshold"]=999
            (study/"protocol.json").write_text(json.dumps(protocol),encoding="utf-8")
            subprocess.run([sys.executable,str(ROOT/"run.py"),"cycle","--study",str(study),
                            "--out",str(root/"run")],check=True,capture_output=True)
            subprocess.run([sys.executable,str(ROOT/"paper/build.py"),"--study",str(study),
                            "--run",str(root/"run"),"--destination",str(root/"paper")],
                           check=True,capture_output=True)
            audit=read(root/"paper/outcome-audit.json")
            self.assertEqual(audit["confirmation"],"not_attempted")
            self.assertTrue(audit["complete"])
            self.assertEqual(set(o["status"] for o in audit["outcomes"]),{"not_measured"})
