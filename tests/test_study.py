import copy
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"skills/scientific-research-loop/scripts"),str(ROOT/"evaluation")]
from researchloop.ledger import Ledger, StudyError, gates, read, save
from researchloop.evidence import resolve, check_claim, render_text
from challenge import challenge

STUDY=ROOT/"studies/denoising"


class TestEvidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp=tempfile.TemporaryDirectory()
        cls.run_path=Path(cls.temp.name)/"run"
        child_env=dict(os.environ,PYTHONDONTWRITEBYTECODE="1")
        subprocess.run([sys.executable,str(ROOT/"run.py"),"cycle","--study",str(STUDY),"--out",str(cls.run_path)],
                       check=True,stdout=subprocess.PIPE,env=child_env)
        cls.ledger=Ledger(STUDY,cls.run_path)

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def test_reference_loop_keeps_failed_trial_and_confirms_once(self):
        self.assertEqual(read(self.run_path/"decision.json")["outcome"],"supported")
        first,_=self.ledger.verify_run("dev-001")
        self.assertFalse(next(g["passed"] for g in first["gates"] if g["id"]=="clean_guard"))
        self.assertEqual(read(self.ledger.selection)["run_id"],"dev-002")
        with self.assertRaises(StudyError):
            self.ledger.run("confirm",None,"retry")
        with self.assertRaises(StudyError):
            self.ledger.run("dev","methods/mean3.json","late")
        self.assertEqual(read(self.run_path/"lead-review.json")["action"],"stop")

    def test_wrong_split_metric_unit_and_digest(self):
        spec=read(STUDY/"claims.json")["spike_gain"]
        correct=resolve(self.ledger,spec)
        for field, bad in (("unit","percent"),("split","dev"),("stat","lo95"),("metric","raw_mae"),("sha256","0"*64)):
            with self.subTest(field=field), self.assertRaises(StudyError):
                check_claim(self.ledger,spec,dict(correct,**{field:bad}))

    def test_tampered_raw_scores(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"run"
            shutil.copytree(self.run_path,out)
            with (out/"runs/confirm-001/per_series.csv").open("ab") as f:
                f.write(b"tampered")
            with self.assertRaises(StudyError):
                Ledger(STUDY,out).verified_confirmation()

    def test_missing_or_changed_data(self):
        with tempfile.TemporaryDirectory() as tmp:
            study=Path(tmp)/"study"
            shutil.copytree(STUDY,study)
            ledger=Ledger(study,Path(tmp)/"run")
            ledger.freeze()
            data=study/"data/sunspots.csv"
            data.write_bytes(data.read_bytes()+b"\n")
            with self.assertRaises(StudyError):
                ledger.check_protocol()
            data.unlink()
            with self.assertRaises(FileNotFoundError):
                ledger.check_protocol()

    def test_unbound_claim_and_duplicate_observation(self):
        with self.assertRaises(StudyError):
            render_text("[[missing]]",{},self.ledger,{})
        _,data=self.ledger.verify_run("dev-001")
        dupe=copy.deepcopy(data)
        dupe["observations"].append(dupe["observations"][0])
        with self.assertRaises(StudyError):
            gates(read(STUDY/"protocol.json"),dupe)

    def test_bounded_inconclusive_study(self):
        with tempfile.TemporaryDirectory() as tmp:
            study=Path(tmp)/"study"
            shutil.copytree(STUDY,study)
            plan=read(study/"protocol.json")
            plan["gates"][0]["threshold"]=999
            plan["max_dev_runs"]=1
            (study/"protocol.json").write_text(json.dumps(plan),encoding="utf-8")
            out=Path(tmp)/"run"
            subprocess.run([sys.executable,str(ROOT/"run.py"),"cycle","--study",str(study),"--out",str(out)],
                           check=True,stdout=subprocess.PIPE)
            self.assertFalse((out/"runs/confirm-001").exists())
            self.assertEqual(read(out/"decision.json")["outcome"],"inconclusive")
            self.assertTrue((out/"draft.json").exists())
            with self.assertRaises(StudyError):
                Ledger(study,out).select("dev-001","premature promotion")

    def test_fault_suite(self):
        report=challenge(self.ledger)
        self.assertEqual(report["counts"]["context_bound"],{"valid_accepted":2,"invalid_rejected":9})
        self.assertEqual(report["counts"]["numeric_only"],{"valid_accepted":2,"invalid_rejected":1})

    def test_audit_detects_altered_draft_and_missing_seal(self):
        self.ledger.verify()
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"audited"
            shutil.copytree(self.run_path,out)
            draft=out/"manuscript/manuscript.md"
            draft.write_text(draft.read_text(encoding="utf-8")+"\nWrong result: 0.99.\n",encoding="utf-8")
            with self.assertRaisesRegex(StudyError,"artifact changed"):
                Ledger(STUDY,out).verify()
            (out/"seal.json").unlink()
            with self.assertRaisesRegex(StudyError,"closing seal"):
                Ledger(STUDY,out).verify()

    def test_recovery_retains_failed_artifacts(self):
        with tempfile.TemporaryDirectory() as tmp:
            study=Path(tmp)/"study"
            shutil.copytree(STUDY,study)
            bad_method=study/"methods/median5.json"
            changed=read(bad_method)
            changed["window"]=7
            bad_method.write_text(json.dumps(changed),encoding="utf-8")
            out=Path(tmp)/"run"
            subprocess.run([sys.executable,str(ROOT/"run.py"),"cycle","--study",str(study),"--out",str(out)],
                           check=True,stdout=subprocess.PIPE)
            ledger=Ledger(study,out)
            ledger.verify()
            receipt=read(out/"runs/dev-001/receipt.json")
            self.assertEqual(receipt["status"],"failed")
            self.assertIn("stderr.log",receipt["artifacts"])
            self.assertEqual(read(ledger.selection)["run_id"],"dev-002")

    def test_prepare_allows_a_reviewed_proposal_handoff(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            basic=[sys.executable,str(ROOT/"run.py")]
            subprocess.run(basic+["prepare","--study",str(STUDY),"--out",str(root/"ideas")],
                           check=True,stdout=subprocess.PIPE)
            proposal=root/"ideas/research-proposal.json"
            record=read(proposal)
            self.assertEqual(record["lead"]["ranking"][0]["id"],"denoise")
            self.assertEqual(len(record["lead"]["ranking"]),3)
            subprocess.run(basic+["cycle","--study",str(STUDY),"--out",str(root/"run"),"--proposal",str(proposal)],
                           check=True,stdout=subprocess.PIPE)
            self.assertEqual(read(root/"run/research-proposal.json"),record)
            Ledger(STUDY,root/"run").verify()


if __name__=="__main__":
    unittest.main()
