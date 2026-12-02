"""Reconcile each declared outcome with its confirmation record and manuscript claims."""
from .ledger import StudyError, digest, dimension, gates, observations, read, save


CONTEXT_KEYS = ("condition", "metric", "stat", "unit")


def audit_outcomes(ledger, claim_map, crosswalk=None, dispositions=None):
    protocol = ledger.check_protocol()
    declaration = [(row, "primary", f"/gates/{i}") for i,row in enumerate(protocol["gates"])]
    declaration.extend((row, "secondary", f"/reporting_endpoints/{i}")
                       for i,row in enumerate(protocol.get("reporting_endpoints", [])))
    if crosswalk is not None:
        if crosswalk["protocol_sha256"] != read(ledger.lock)["files"]["protocol.json"]:
            raise StudyError("Outcome crosswalk applies to a different locked protocol.")
        for row in crosswalk["endpoints"]:
            pointer = row["declared_at"]
            if pointer not in ("/external", "/sensitivity") or not protocol.get(pointer[1:]):
                raise StudyError("The protocol does not contain the stated narrative declaration.")
            declaration.append((row, "secondary_crosswalk", pointer))

    ids = [row["id"] for row,_,_ in declaration]
    if len(set(ids)) != len(ids):
        raise StudyError("Outcome IDs must be unique.")
    dispositions = dispositions or {}
    if set(dispositions)-set(ids):
        raise StudyError("An omission refers to an unknown outcome.")
    if any(not isinstance(reason,str) or not reason.strip() for reason in dispositions.values()):
        raise StudyError("Each omission requires a concrete reason.")

    rec, records = None, {}
    if ledger.final.exists():
        rec, data = ledger.verified_confirmation()
        records = observations(data)
        gate_results = {g["id"]:g for g in gates(protocol,data)}
        confirmation = "completed"
        artifact = ledger.runs / "confirm-001/results.json"
        artifact_sha = digest(artifact)
    else:
        folder = ledger.runs / "confirm-001"
        confirmation = "technical_failure" if folder.exists() else "not_attempted"
        if folder.exists():
            ledger.verify_failure(folder)
        if any(item.get("split")=="confirm" or item.get("run_id")=="confirm-001" for item in claim_map.values()):
            raise StudyError("Manuscript cites a confirmation that produced no verified observations.")
    result = []
    for row, importance, pointer in declaration:
        key = dimension(row)
        identifier = row["id"]
        output = {"id":identifier,"importance":importance,"declared_at":pointer,
                  **dict(zip(CONTEXT_KEYS,key))}
        if rec is None:
            output.update(status="not_measured",reason=confirmation)
        elif key not in records:
            output.update(status="missing_observation",reason="The confirmation output has no matching observation.")
        else:
            matching = {}
            for name, evidence in claim_map.items():
                if evidence.get("run_id") != rec["run_id"] or tuple(evidence.get(k) for k in CONTEXT_KEYS) != key:
                    continue
                if (evidence.get("split") != "confirm" or evidence.get("candidate_sha256") != rec["candidate_sha256"]
                        or evidence.get("sha256") != artifact_sha or evidence.get("value") != records[key]
                        or evidence.get("artifact") != "runs/confirm-001/results.json"):
                    raise StudyError(f"Outcome {identifier} cites unverified evidence in claim {name}.")
                places = evidence.get("locations")
                if not isinstance(places,list) or not places or any(not isinstance(x,str) or not x.strip() for x in places):
                    raise StudyError(f"Outcome {identifier} lacks a manuscript location in claim {name}.")
                matching[name] = places
            output.update(value=records[key],claim_locations=matching)
            if importance=="primary":
                output["criterion"]=gate_results[identifier]
            if matching:
                output["status"]="reported"
            elif identifier in dispositions and importance!="primary":
                output.update(status="omitted_with_reason",reason=dispositions[identifier])
            else:
                output["status"]="missing_from_manuscript"
        result.append(output)
    incomplete = [r["id"] for r in result if r["status"] in ("missing_observation", "missing_from_manuscript")]
    return {"schema":1,"study_id":protocol["study_id"],
            "protocol_sha256":read(ledger.lock)["files"]["protocol.json"],
            "confirmation":confirmation,"complete":not incomplete,"missing":incomplete,"outcomes":result}


def write_audit(ledger, claim_map_path, destination, crosswalk=None, dispositions=None):
    report = audit_outcomes(ledger,read(claim_map_path),crosswalk,dispositions)
    report["claim_map_sha256"]=digest(claim_map_path)
    save(destination,report)
    return report
