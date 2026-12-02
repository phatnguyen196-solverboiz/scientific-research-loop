"""Bind each numeric result to a declared run, condition, metric, statistic and unit."""
import re
from .ledger import StudyError, digest, dimension, observations

TOKEN = re.compile(r"\[\[([A-Za-z][A-Za-z0-9_]*)\]\]")


def resolve(ledger, spec):
    ledger.check_protocol()
    required_split = spec["split"]
    run_id = spec["run_id"]
    if run_id.partition("-")[0] != required_split:
        raise StudyError("Claim refers to the wrong split.")
    rec, data = ledger.verified_confirmation() if required_split == "confirm" else ledger.verify_run(run_id)
    if rec["run_id"] != run_id or rec["split"] != required_split:
        raise StudyError("Claim refers to the wrong run.")
    if "candidate_sha256" in spec and rec["candidate_sha256"] != spec["candidate_sha256"]:
        raise StudyError("Claim refers to the wrong candidate.")
    values = observations(data)
    key = dimension(spec)
    if key not in values:
        raise StudyError(f"Claim has no matching observation: {key}")
    value = values[key]
    return {"run_id": run_id, "split": required_split, "candidate_sha256": rec["candidate_sha256"],
            "artifact": f"runs/{run_id}/results.json", "sha256": digest(ledger.runs / run_id / "results.json"),
            **dict(zip(("condition","metric","stat","unit"), key)), "value": value}


def render_text(text, catalog, ledger, records):
    def replace(match):
        name = match.group(1)
        if name not in catalog:
            raise StudyError(f"Unregistered quantitative claim: {name}")
        spec = catalog[name]
        proof = resolve(ledger, spec)
        digits = spec.get("digits", 3)
        if type(digits) is not int or not 0 <= digits <= 8:
            raise StudyError("Invalid display precision.")
        shown = f"{proof['value']:.{digits}f}"
        records[name] = dict(proof, display=shown)
        return shown
    rendered = TOKEN.sub(replace, text)
    if "[[" in rendered or "]]" in rendered:
        raise StudyError("Malformed evidence placeholder.")
    return rendered


def check_claim(ledger, registered, submitted):
    """Use the externally registered context as the source of truth for an export."""
    expected = resolve(ledger, registered)
    for field, value in expected.items():
        if submitted.get(field) != value:
            raise StudyError(f"Claim differs from its registration: {field}")
    return True
