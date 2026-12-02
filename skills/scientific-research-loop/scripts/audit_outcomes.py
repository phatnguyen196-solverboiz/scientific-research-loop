"""Audit protocol outcomes against the manuscript's verified claim map."""
import argparse
from pathlib import Path

from researchloop.ledger import Ledger, read
from researchloop.reporting import write_audit


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for arg in ("study","run","claim-map","out"):
        parser.add_argument("--"+arg,type=Path,required=True)
    parser.add_argument("--crosswalk",type=Path,help="Versioned mapping from a narrative protocol.")
    parser.add_argument("--dispositions",type=Path,help="JSON object mapping omitted secondary outcome IDs to reasons.")
    args=parser.parse_args()
    try:
        ledger=Ledger(args.study,args.run)
        ledger.verify()
        crosswalk=read(args.crosswalk) if args.crosswalk else None
        dispositions=read(args.dispositions) if args.dispositions else None
        args.out.parent.mkdir(parents=True,exist_ok=True)
        report=write_audit(ledger,args.claim_map,args.out,crosswalk,dispositions)
    except (OSError,ValueError,KeyError,TypeError) as error:
        parser.exit(2,f"Outcome audit failed: {error}\n")
    if not report["complete"]:
        parser.exit(2,"Unreconciled outcomes: " + ", ".join(report["missing"])+"\n")
    print(f"{len(report['outcomes'])} outcomes reconciled. Confirmation: {report['confirmation']}.")


if __name__=="__main__":
    main()
