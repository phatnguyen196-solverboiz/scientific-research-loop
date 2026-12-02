import argparse
import json
import subprocess
import sys
from pathlib import Path
from .agents import cycle, prepare
from .ledger import Ledger, StudyError, exclusive


def main(argv=None):
    parser = argparse.ArgumentParser(description="Run an evidence-bound scientific study.")
    parser.add_argument("action",choices=["prepare","cycle","freeze","dev","select","confirm","verify"])
    parser.add_argument("--study",type=Path,required=True)
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--agents",type=Path,help="Role commands for cycle; defaults to agents.json in the study.")
    parser.add_argument("--proposal",type=Path,help="Run cycle with a reviewed research-proposal.json from prepare.")
    parser.add_argument("--method",help="Candidate JSON file relative to study.")
    parser.add_argument("--run-id",help="Completed development run to select.")
    parser.add_argument("--reason",default="Manual scientific decision.")
    args = parser.parse_args(argv)
    ledger = Ledger(args.study,args.out)
    try:
        if args.action == "verify":
            ledger.verify()
            print("Evidence verified.")
            return 0
        with exclusive(ledger.out):
            if args.action == "prepare":
                config_path = args.agents or ledger.study/"agents.json"
                prepare(ledger.study, ledger.out, json.loads(config_path.read_bytes()))
                print("Research proposal recorded. Review it before designing the evaluator.")
            elif args.action == "cycle":
                print(cycle(ledger,args.agents or ledger.study/"agents.json",args.proposal))
            elif args.action == "freeze":
                ledger.freeze()
            elif args.action == "dev":
                if not args.method:
                    parser.error("dev requires --method")
                print(ledger.run("dev",args.method,args.reason))
            elif args.action == "select":
                if not args.run_id:
                    parser.error("select requires --run-id")
                ledger.select(args.run_id,args.reason)
            elif args.action == "confirm":
                print(ledger.run("confirm",None,args.reason))
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as exc:
        print(str(exc),file=sys.stderr)
        return 2
    return 0
