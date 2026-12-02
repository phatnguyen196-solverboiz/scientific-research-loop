"""Freeze an evaluation protocol, bound exploration and reserve a single confirmation."""
import hashlib
import json
import math
import os
import platform
import re
import subprocess
import sys
import time
from contextlib import contextmanager
from pathlib import Path


class StudyError(ValueError):
    """An experiment or one of its evidence checks failed."""


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def save(path, data):
    """Create a new artifact without overwriting a previous decision."""
    with Path(path).open("x", encoding="utf-8", newline="\n") as handle:
        json.dump(data, handle, ensure_ascii=False, allow_nan=False, indent=2)
        handle.write("\n")


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def local(root, path):
    target = (root / path).resolve()
    if target == root.resolve() or not target.is_relative_to(root.resolve()):
        raise StudyError(f"Path outside the study: {path}")
    return target


@contextmanager
def exclusive(out):
    """An interrupted operation remains visible and needs inspection before recovery."""
    out.mkdir(parents=True, exist_ok=True)
    marker = out / ".active"
    save(marker, {"pid": os.getpid(), "start_unix": time.time()})
    try:
        yield
    finally:
        marker.unlink(missing_ok=True)


def dimension(row):
    return tuple(row[k] for k in ("condition", "metric", "stat", "unit"))


def artifact_hashes(folder, omit=()):
    return {path.relative_to(folder).as_posix(): digest(path) for path in sorted(folder.rglob("*"))
            if path.is_file() and path.relative_to(folder).as_posix() not in omit}


def observations(data):
    found = {}
    for row in data["observations"]:
        key = dimension(row)
        if not all(isinstance(v, str) and v for v in key) or key in found:
            raise StudyError(f"Ambiguous observation: {key}")
        value = row["value"]
        if type(value) not in (int, float) or not math.isfinite(value):
            raise StudyError(f"Invalid numeric observation: {key}")
        found[key] = value
    if not found:
        raise StudyError("The evaluator returned no observations.")
    return found


def gates(protocol, data):
    values = observations(data)
    assessments = []
    for gate in protocol["gates"]:
        key = dimension(gate)
        if key not in values:
            raise StudyError(f"Missing registered endpoint: {key}")
        value, limit, op = values[key], gate["threshold"], gate["operator"]
        if op not in (">=", "<="):
            raise StudyError(f"Unsupported gate operator: {op}")
        passed = value >= limit if op == ">=" else value <= limit
        assessments.append({"id": gate["id"], "value": value, "threshold": limit,
                            "operator": op, "passed": passed})
    return assessments


class Ledger:
    def __init__(self, study, out):
        self.study = Path(study).resolve()
        self.out = Path(out).resolve()
        self.runs = self.out / "runs"
        self.lock = self.out / "protocol.lock.json"
        self.selection = self.out / "selection.json"
        self.final = self.out / "confirmed.json"

    def fingerprint(self):
        plan_path = self.study / "protocol.json"
        p = read(plan_path)
        if type(p["max_dev_runs"]) is not int or p["max_dev_runs"] < 1 or not p["gates"]:
            raise StudyError("Provide a positive exploration budget and explicit gates.")
        if not p.get("question") or not p.get("baseline") or not p.get("selection_rule"):
            raise StudyError("Register a question, baseline and selection rule.")
        gate_ids = set()
        for gate in p["gates"]:
            dimension(gate)
            if gate["operator"] not in (">=", "<=") or gate["id"] in gate_ids:
                raise StudyError("Invalid or duplicate gate.")
            if type(gate["threshold"]) not in (int, float) or not math.isfinite(gate["threshold"]):
                raise StudyError("Invalid threshold.")
            gate_ids.add(gate["id"])
        files = sorted(set(["protocol.json", p["runner"], *p["frozen_files"]]))
        return {"study_id": p["study_id"], "files": {x: digest(local(self.study, x)) for x in files}}

    def freeze(self):
        signature = self.fingerprint()
        self.runs.mkdir(parents=True, exist_ok=True)
        save(self.lock, signature)

    def check_protocol(self):
        if read(self.lock) != self.fingerprint():
            raise StudyError("Frozen protocol, evaluator or inputs changed.")
        return read(self.study / "protocol.json")

    def verify_run(self, run_id):
        if not re.fullmatch(r"(dev|confirm)-[0-9]{3,}", run_id):
            raise StudyError(f"Invalid run identifier: {run_id}")
        folder = self.runs / run_id
        receipt = read(folder / "receipt.json")
        if (receipt["status"] != "ok" or receipt["run_id"] != run_id
                or receipt["split"] != run_id.partition("-")[0]
                or receipt["protocol_sha256"] != digest(self.lock)):
            raise StudyError(f"Unusable receipt: {run_id}")
        for name, expected in receipt["artifacts"].items():
            if digest(local(folder, name)) != expected:
                raise StudyError(f"Changed artifact: {run_id}/{name}")
        needed = {"results.json", "method.json"}
        if not needed.issubset(receipt["artifacts"]) or receipt["candidate_sha256"] != digest(folder / "method.json"):
            raise StudyError(f"Candidate or results missing from receipt: {run_id}")
        result = read(folder / "results.json")
        if (result["run_id"], result["split"], result["candidate_sha256"]) != (
                run_id, receipt["split"], receipt["candidate_sha256"]):
            raise StudyError("Result context and receipt disagree.")
        observations(result)
        return receipt, result

    def run(self, split, method_file, reason):
        p = self.check_protocol()
        if split == "dev":
            if self.selection.exists() or (self.out / "decision.json").exists():
                raise StudyError("Exploration is closed for this study.")
            count = len(list(self.runs.glob("dev-*")))
            if count >= p["max_dev_runs"]:
                raise StudyError("Development budget exhausted.")
            run_id = f"dev-{count + 1:03d}"
            source = local(self.study, method_file)
        elif split == "confirm":
            if (self.out / "decision.json").exists():
                raise StudyError("This study already has a terminal decision.")
            picked = self.check_selection()
            run_id = "confirm-001"
            source = self.runs / picked["run_id"] / "method.json"
            if (self.runs / run_id).exists():
                raise StudyError("Confirmation has already been reserved in this ledger.")
        else:
            raise StudyError(f"Unknown split: {split}")
        method_data = source.read_bytes()
        json.loads(method_data)
        folder = self.runs / run_id
        folder.mkdir()  # A trial, including a failed trial, consumes its slot.
        method = folder / "method.json"
        method.write_bytes(method_data)
        cmd = [sys.executable, str(local(self.study, p["runner"])), "--protocol",
               str(self.study / "protocol.json"), "--method", str(method),
               "--output", str(folder), "--split", split, "--run-id", run_id]
        intended_hash = hashlib.sha256(method_data).hexdigest()
        base = {"run_id": run_id, "split": split, "reason": reason,
                "candidate_sha256": intended_hash, "protocol_sha256": digest(self.lock),
                "python": platform.python_version(), "platform": platform.platform(),
                "runner": p["runner"]}
        save(folder / "started.json", base)
        start = time.monotonic()
        try:
            with (folder / "stdout.log").open("wb") as out, (folder / "stderr.log").open("wb") as err:
                subprocess.run(cmd, cwd=self.study, stdout=out, stderr=err, check=True,
                               timeout=p.get("trial_timeout_seconds", 600))
            self.check_protocol()
            if digest(method) != intended_hash:
                raise StudyError("Evaluator modified the candidate.")
            data = read(folder / "results.json")
            if (data["run_id"], data["split"], data["candidate_sha256"]) != (run_id, split, intended_hash):
                raise StudyError("Evaluator identified the wrong run, split or candidate.")
            assessed = gates(p, data)
            files = artifact_hashes(folder)
            save(folder / "receipt.json", dict(base, status="ok", gates=assessed,
                 elapsed_seconds=round(time.monotonic() - start, 4), artifacts=files))
        except Exception as exc:
            if not (folder / "receipt.json").exists():
                save(folder / "receipt.json", dict(base, status="failed", error=str(exc),
                     artifacts=artifact_hashes(folder)))
            raise
        if split == "confirm":
            save(self.final, {"run_id": run_id, "receipt_sha256": digest(folder / "receipt.json"),
                 "selection_sha256": digest(self.selection),
                 "outcome": "supported" if all(x["passed"] for x in assessed) else "inconclusive"})
        return run_id

    def select(self, run_id, reason):
        plan = self.check_protocol()
        if (self.out / "decision.json").exists():
            raise StudyError("This study already has a terminal decision.")
        rec, result = self.verify_run(run_id)
        if rec["split"] != "dev" or not all(g["passed"] for g in gates(plan, result)):
            raise StudyError("This development result does not pass the frozen gates.")
        save(self.selection, {"run_id": run_id, "reason": reason, "candidate_sha256": rec["candidate_sha256"],
             "protocol_sha256": digest(self.lock), "receipt_sha256": digest(self.runs / run_id / "receipt.json")})

    def check_selection(self):
        self.check_protocol()
        sel = read(self.selection)
        rec, _ = self.verify_run(sel["run_id"])
        if (rec["split"] != "dev" or sel["receipt_sha256"] != digest(self.runs / sel["run_id"] / "receipt.json")
                or rec["candidate_sha256"] != sel["candidate_sha256"] or sel["protocol_sha256"] != digest(self.lock)):
            raise StudyError("The selected development run no longer matches the decision.")
        return sel

    def verified_confirmation(self):
        sel = self.check_selection()
        stamp = read(self.final)
        rec, data = self.verify_run("confirm-001")
        if (stamp["run_id"] != rec["run_id"] or stamp["receipt_sha256"] != digest(self.runs / rec["run_id"] / "receipt.json")
                or stamp["selection_sha256"] != digest(self.selection) or sel["candidate_sha256"] != rec["candidate_sha256"]):
            raise StudyError("Unbound confirmation.")
        passed = all(g["passed"] for g in gates(self.check_protocol(), data))
        if stamp["outcome"] != ("supported" if passed else "inconclusive"):
            raise StudyError("Verdict conflicts with the registered gates.")
        return rec, data

    def verify_failure(self, folder):
        rec = read(folder / "receipt.json")
        if (rec["status"] != "failed" or not rec["error"] or rec["run_id"] != folder.name
                or rec["split"] != folder.name.partition("-")[0] or rec["protocol_sha256"] != digest(self.lock)):
            raise StudyError("Incomplete failure record.")
        files = artifact_hashes(folder, ("receipt.json", "review.json"))
        if rec["artifacts"] != files or rec["candidate_sha256"] != files["method.json"]:
            raise StudyError(f"Failed trial no longer matches its artifacts: {folder.name}")

    def seal(self):
        files = artifact_hashes(self.out, (".active", "seal.json"))
        save(self.out / "seal.json", {"format":1, "files":files})

    def verify(self):
        from .agents import FIELDS
        from .evidence import render_text
        plan = self.check_protocol()
        folders = list(self.runs.iterdir())
        for folder in folders:
            rec = read(folder / "receipt.json")
            if rec["status"] == "failed":
                self.verify_failure(folder)
            else:
                rec, result = self.verify_run(folder.name)
                if rec["gates"] != gates(plan, result):
                    raise StudyError(f"Recorded gates differ from observations: {folder.name}")
        if self.selection.exists():
            self.check_selection()
        if self.final.exists():
            self.verified_confirmation()
        seal = self.out / "seal.json"
        if seal.exists():
            if read(seal)["files"] != artifact_hashes(self.out, (".active","seal.json")):
                raise StudyError("A sealed trial, message, decision or manuscript artifact changed.")
            decision = read(self.out / "decision.json")
            outcome = read(self.final)["outcome"] if self.final.exists() else "inconclusive"
            dev_count = sum(f.name.startswith("dev-") for f in folders)
            if decision["outcome"] != outcome or decision["attempts"] != dev_count:
                raise StudyError("Decision disagrees with the scientific record.")
            catalog = read(self.study / "claims.json")
            proof = {}
            template = read(self.out / "draft.template.json")
            derived = {k:render_text(template[k],catalog,self,proof) for k in FIELDS["writer"]}
            if derived != read(self.out / "draft.json") or proof != read(self.out / "draft-claims.json"):
                raise StudyError("Manuscript text or claim mapping differs from the verified observations.")
        elif (self.out / "messages").exists() or (self.out / "decision.json").exists():
            raise StudyError("The agent workflow is incomplete or its closing seal is missing.")
