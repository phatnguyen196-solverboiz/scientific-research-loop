"""Run configurable role adapters on explicit JSON envelopes, with an auditable decision trail."""
import json
import re
import subprocess
import sys
from pathlib import Path
from .ledger import StudyError, digest, local, read, save

ROLE_BRIEFS = {
    "ideator": "Propose at least two distinct research questions. Return an ideas array. Give each id, question, contribution, prior_evidence, data, feasibility and falsifier. Mark literature still requiring verification. Retain IDs for existing candidates. Never infer novelty from an incomplete search.",
    "lead": "Act as a senior scientific lead. At the idea stage also return ranking, an ordered array of {id,reason} for every proposal. For each decision identify the strongest rival explanation, a discriminating test, what would falsify the claim, the information gained per cost, and the narrowest defensible claim. Use the registered gates and the critic's evidence. Return idea_id, rival, decisive_test, falsifier, value_of_next_test, claim_scope, action and reason. Actions are select, revise, advance or stop.",
    "designer": "State the unit of inference, instrument validity, control, plausible confounds, leakage controls and stop rule. Report the approved protocol SHA in protocol_sha256. Return unit, baseline, threats, split_policy and stop_rule. Work from the operator's protocol.",
    "proposer": "Propose one changed mechanism for the next bounded development trial, conditional on prior failures. Return method_file, change, expected_observation and failure_interpretation. Use a method that the evaluator supports.",
    "critic": "Review the development observations and the rival explanation independently from the proposer. Cite the run and relevant comparison in reason. Consider confounds, sensitivity and the plausibility of the proposed mechanism. Return verdict (advance, revise or stop), reason and counterexample.",
    "writer": "Write a title, abstract, introduction, methods, results, discussion, limitations, conclusion and disclosure from the supplied protocol, verified observations and final scientific review. Use [@source_id] for entries in the supplied bibliography. Cite quantitative outcomes only with registered [[claim_id]] tokens. Write an inconclusive report when confirmation failed or was not reached. Return these nine string fields."
}
FIELDS = {
    "ideator": (),
    "lead": ("idea_id","rival","decisive_test","falsifier","value_of_next_test","claim_scope","action","reason"),
    "designer": ("protocol_sha256","unit","baseline","threats","split_policy","stop_rule"),
    "proposer": ("method_file","change","expected_observation","failure_interpretation"),
    "critic": ("verdict","reason","counterexample"),
    "writer": ("title","abstract","introduction","methods","results","discussion","limitations","conclusion","disclosure")
}


def invoke(role, payload, study, out, config):
    spec = config["roles"][role]
    argv = spec["argv"]
    if not isinstance(argv, list) or not argv or not all(isinstance(x,str) and x for x in argv):
        raise StudyError(f"Invalid command for role {role}.")
    runner = [sys.executable if v == "{python}" else v.replace("{study}",str(study)) for v in argv]
    calls = out / "messages"
    calls.mkdir(exist_ok=True)
    folder = calls / f"{len(list(calls.iterdir())) + 1:03d}-{role}"
    folder.mkdir()
    instructions = ROLE_BRIEFS[role]
    if role == "lead":
        charter = Path(__file__).resolve().parents[2] / "references/lead-charter.md"
        instructions += "\n\n" + charter.read_text(encoding="utf-8")
    request = {"version":1,"role":role,"instructions":instructions,"input":payload}
    save(folder / "request.json", request)
    response = subprocess.run(runner, cwd=study, input=json.dumps(request,ensure_ascii=False).encode(),
                              capture_output=True, timeout=spec.get("timeout",120))
    (folder / "stderr.log").write_bytes(response.stderr)
    (folder / "response.raw").write_bytes(response.stdout)
    if response.returncode:
        raise StudyError(f"{role} exited {response.returncode}. See {folder.name}/stderr.log.")
    data = json.loads(response.stdout)
    if not isinstance(data, dict):
        raise StudyError(f"{role} must return a JSON object.")
    for name in FIELDS[role]:
        if not isinstance(data.get(name),str) or not data[name].strip():
            raise StudyError(f"{role} omitted {name}.")
    if role == "lead" and data["action"] not in ("select","advance","revise","stop"):
        raise StudyError("Unknown lead decision.")
    if role == "ideator":
        ideas = data.get("ideas")
        keys = ("id","question","contribution","prior_evidence","data","feasibility","falsifier")
        if (not isinstance(ideas, list) or len(ideas) < 2
                or any(not isinstance(idea, dict) or any(not isinstance(idea.get(k), str)
                       or not idea[k].strip() for k in keys) for idea in ideas)
                or len({idea["id"] for idea in ideas}) != len(ideas)):
            raise StudyError("Ideator must supply distinct, testable proposals and evidence constraints.")
    if role == "lead" and payload.get("stage") == "idea" and data["action"] == "select":
        ranking = data.get("ranking")
        offered = {item["id"] for item in payload["brief"]["ideas"]}
        if (not isinstance(ranking, list) or len(ranking) != len(offered)
                or any(not isinstance(item, dict) or not isinstance(item.get("id"), str)
                       or not isinstance(item.get("reason"), str) or not item["reason"].strip() for item in ranking)
                or {item["id"] for item in ranking} != offered or ranking[0]["id"] != data["idea_id"]):
            raise StudyError("Lead must rank every candidate with reasons and select the first.")
    if role == "critic" and data["verdict"] not in ("advance","revise","stop"):
        raise StudyError("Unknown critic verdict.")
    save(folder / "response.json", data)
    return data


def prepare(study, out, config):
    brief = read(study / "brief.json")
    if "ideator" in config["roles"]:
        proposals = invoke("ideator", {"brief":brief}, study, out, config)
        brief = dict(brief, ideas=proposals["ideas"])
    if not brief.get("ideas"):
        raise StudyError("Provide seed ideas or configure an ideator adapter.")
    lead = invoke("lead", {"stage":"idea","brief":brief}, study, out, config)
    save(out / "research-proposal.json", {"brief":brief,"lead":lead})
    if lead["action"] != "select":
        raise StudyError("Lead declined to launch this idea: " + lead["reason"])
    return brief, lead


def cycle(ledger, config_path, proposal_path=None):
    from .evidence import render_text
    if ledger.lock.exists() or (ledger.out / "messages").exists():
        raise StudyError("Use a fresh output directory for a full replay. Inspect the existing ledger for manual recovery.")
    config = read(config_path)
    save(ledger.out / "adapter_record.json", {"config_sha256":digest(config_path),"roles":config["roles"]})
    def call(role, payload):
        return invoke(role, payload, ledger.study, ledger.out, config)
    if proposal_path is None:
        brief, lead = prepare(ledger.study, ledger.out, config)
    else:
        proposal = read(proposal_path)
        brief, lead = proposal["brief"], proposal["lead"]
        if (lead["action"] != "select" or lead["idea_id"] not in {item["id"] for item in brief["ideas"]}
                or any(not isinstance(lead.get(k), str) or not lead[k].strip() for k in FIELDS["lead"])):
            raise StudyError("The reviewed proposal does not contain a complete selection.")
        save(ledger.out / "research-proposal.json", proposal)
    protocol_file = ledger.study / "protocol.json"
    protocol = read(protocol_file)
    if lead["idea_id"] != protocol["idea_id"]:
        raise StudyError("Prepare a matching approved protocol for the selected idea before running.")
    plan_hash = digest(protocol_file)
    plan = call("designer",{"lead":lead,"protocol":protocol,"protocol_sha256":plan_hash})
    if plan["protocol_sha256"] != plan_hash or digest(protocol_file) != plan_hash:
        raise StudyError("The designer reviewed a different protocol.")
    ledger.freeze()
    history = []
    outcome = "inconclusive"
    for _ in range(protocol["max_dev_runs"]):
        proposal = call("proposer",{"brief":brief,"history":history,"design":plan})
        method = local(ledger.study, proposal["method_file"])
        planned_id = f"dev-{len(list(ledger.runs.glob('dev-*'))) + 1:03d}"
        try:
            run_id = ledger.run("dev",proposal["method_file"],proposal["change"])
        except (StudyError, subprocess.SubprocessError) as exc:
            failed = ledger.runs / planned_id / "receipt.json"
            if not failed.exists() or read(failed).get("status") != "failed":
                raise
            ledger.check_protocol()
            history.append({"run_id":planned_id,"method":method.name,"proposal":proposal,
                            "gates":[],"status":"failed","error":str(exc)})
            continue
        receipt, result_data = ledger.verify_run(run_id)
        evidence = {"run_id":run_id,"receipt_sha256":digest(ledger.runs/run_id/"receipt.json"),
                    "observations":result_data["observations"],"artifacts":receipt["artifacts"]}
        critique = call("critic",{"idea":lead,"proposal":proposal,"gates":receipt["gates"],"evidence":evidence})
        decision = call("lead",{"stage":"decision","idea":lead,"critic":critique,"gates":receipt["gates"],
                                "remaining":protocol["max_dev_runs"]-len(history)-1,"proposal":proposal,
                                "evidence":evidence})
        record = {"run_id":run_id,"method":method.name,"proposal":proposal,"critic":critique,
                  "gates":receipt["gates"],"lead":decision}
        if decision["idea_id"] != lead["idea_id"]:
            raise StudyError("The lead changed the scientific question mid-study.")
        history.append(record)
        save(ledger.runs/run_id/"review.json", record)
        if decision["action"] == "stop" or critique["verdict"] == "stop":
            break
        if decision["action"] not in ("revise","advance"):
            raise StudyError("Invalid development decision by the lead.")
        if decision["action"] == "advance" and critique["verdict"] == "advance" and all(x["passed"] for x in receipt["gates"]):
            ledger.select(run_id,decision["reason"])
            try:
                ledger.run("confirm",None,"One registered test of the frozen candidate.")
            except (StudyError, subprocess.SubprocessError):
                folder = ledger.runs/"confirm-001"
                ledger.verify_failure(folder)
                ledger.check_protocol()
            if ledger.final.exists():
                outcome = read(ledger.final)["outcome"]
            break
    save(ledger.out / "decision.json", {"outcome":outcome,"attempts":len(history),
         "reason":("One locked confirmation completed." if ledger.final.exists() else
                   "Exploration stopped before the joint criteria qualified a candidate."),
         "confirmation":ledger.final.exists(),"confirmation_attempted":(ledger.runs/"confirm-001").exists(),
         "final_gates": ledger.verified_confirmation()[0]["gates"] if ledger.final.exists() else []})
    catalog = read(ledger.study/"claims.json")
    if not ledger.final.exists():
        catalog = {k:v for k,v in catalog.items() if v["split"] == "dev" and (ledger.runs/v["run_id"]/"receipt.json").exists()}
    final_review(ledger, config)
    bib_path=ledger.study/"bibliography.json"
    bibliography=read(bib_path) if bib_path.is_file() else {}
    result = call("writer",{"outcome":outcome,"history":history,"claim_keys":list(catalog),
                            "confirmed":ledger.final.exists(),"confirmation_attempted":(ledger.runs/"confirm-001").exists(),
                            "protocol":protocol,"bibliography":bibliography,
                            "observations":ledger.verified_confirmation()[1]["observations"] if ledger.final.exists() else [],
                            "lead_review":read(ledger.out/"lead-review.json")})
    save(ledger.out/"draft.template.json",result)
    if any(ch.isdigit() for ch in re.sub(r"\[\[[A-Za-z][A-Za-z0-9_]*\]\]","",result["results"])):
        raise StudyError("Use a claim token for each numeric result in the Results text.")
    proof = {}
    draft = {k:render_text(result[k],catalog,ledger,proof) for k in FIELDS["writer"]}
    save(ledger.out/"draft.json",draft)
    save(ledger.out/"draft-claims.json",proof)
    from .manuscript import export
    sections=[("Abstract","abstract"),("Introduction","introduction"),("Methods","methods"),
              ("Results","results"),("Discussion","discussion"),("Limitations","limitations"),
              ("Conclusion","conclusion"),("AI and data disclosure","disclosure")]
    blocks=[]
    for title,key in sections:
        blocks.extend([{"kind":"heading","text":title},{"kind":"result" if key=="results" else "p","text":result[key]}])
    article={"title":result["title"],"byline":"Research artifact | author review pending","outcome":outcome,
             "blocks":blocks,"references":bibliography}
    save(ledger.out/"article.json",article)
    export(article,ledger,ledger.out/"manuscript")
    ledger.seal()
    return outcome


def final_review(ledger, config):
    decision = read(ledger.out / "decision.json")
    if ledger.final.exists():
        _, data = ledger.verified_confirmation()
        outcome = read(ledger.final)["outcome"]
        if decision["outcome"] != outcome:
            raise StudyError("Decision and confirmation disagree.")
        evidence = data["observations"]
    else:
        if decision["outcome"] != "inconclusive":
            raise StudyError("A supported claim requires confirmation.")
        evidence = []
    review = invoke("lead", {"stage":"synthesis","decision":decision,"observations":evidence},
                    ledger.study,ledger.out,config)
    selected_idea = ledger.check_protocol()["idea_id"]
    if review["action"] != "stop" or review["idea_id"] != selected_idea:
        raise StudyError("Confirmation is terminal. Further experiments require a new protocol.")
    save(ledger.out / "lead-review.json",review)
