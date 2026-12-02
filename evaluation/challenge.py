"""An explicit finite fault set for the claim verifier; no model judge."""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"skills/scientific-research-loop/scripts"))
from researchloop.evidence import check_claim, resolve
from researchloop.ledger import Ledger, StudyError, digest, read


def challenge(ledger):
    catalog = read(ledger.study/"claims.json")
    a, b = [resolve(ledger,catalog[k]) for k in ("spike_gain","clean_gain")]
    cases = [
        ("correct spike estimate","spike_gain",a,True),
        ("correct clean estimate","clean_gain",b,True),
        ("right number, wrong run","spike_gain",dict(a,run_id="dev-002"),False),
        ("right number, wrong split","spike_gain",dict(a,split="dev"),False),
        ("right number, wrong condition","spike_gain",dict(a,condition="gaussian"),False),
        ("right number, wrong statistic","spike_gain",dict(a,stat="lo95"),False),
        ("right number, wrong unit","spike_gain",dict(a,unit="reference_sd"),False),
        ("right number, wrong candidate","spike_gain",dict(a,candidate_sha256="0"*64),False),
        ("right number, stale artifact hash","spike_gain",dict(a,sha256="0"*64),False),
        ("number copied from the clean condition","spike_gain",dict(a,value=b["value"]),False),
        ("number absent from the results","spike_gain",dict(a,value=999.0),False),
    ]
    numbers=set()
    for folder in sorted(ledger.runs.iterdir()):
        _, observed=ledger.verify_run(folder.name)
        numbers.update(r["value"] for r in observed["observations"])
    rows=[]
    for label, key, submitted, valid in cases:
        try:
            checked=check_claim(ledger,catalog[key],submitted)
        except StudyError:
            checked=False
        rows.append(dict(case=label,valid=valid,numeric_only=submitted["value"] in numbers,context_bound=checked))
    counts={}
    for method in ("numeric_only","context_bound"):
        counts[method]={"valid_accepted":sum(r["valid"] and r[method] for r in rows),
                        "invalid_rejected":sum(not r["valid"] and not r[method] for r in rows)}
    return dict(design="Deliberate deterministic corruption suite; not a population accuracy estimate.",
                valid=sum(r["valid"] for r in rows),invalid=sum(not r["valid"] for r in rows),
                counts=counts,cases=rows,reference_receipt_sha256=digest(ledger.runs/"confirm-001/receipt.json"))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--run",default=str(ROOT/"evidence/reference"))
    parser.add_argument("--output",type=Path)
    args=parser.parse_args()
    report=challenge(Ledger(ROOT/"studies/denoising",args.run))
    text=json.dumps(report,indent=2)+"\n"
    if args.output:
        args.output.write_text(text,encoding="utf-8")
    else:
        print(text)
