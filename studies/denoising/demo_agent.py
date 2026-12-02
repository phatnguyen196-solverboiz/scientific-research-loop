"""Deterministic agents for the reproducibility fixture; no model or network required."""
import json
import sys


def act(role, x):
    if role == "ideator":
        info = {
            "denoise": ("A checkable workflow for paired signal restoration.",
                        "Existing work supports traceable research. Paired error attribution is the local case.",
                        "A benefit under spikes disappears after applying the clean-data guard."),
            "field_forecast": ("Test transfer to naturally occurring faults.",
                               "Field fault labels and their collection process need a source review.",
                               "Held-out sites fail to improve against a temporal baseline."),
            "general_agent_rank": ("Compare research quality between agent systems.",
                                   "A common task collection and independent judges need to be assembled.",
                                   "With matched budgets and blinding, rankings do not separate.")
        }
        return {"ideas": [dict(id=i["id"], question=i["question"], contribution=info[i["id"]][0],
                               prior_evidence=info[i["id"]][1], data=i["evidence"],
                               feasibility=i["evidence"], falsifier=info[i["id"]][2])
                          for i in x["brief"]["ideas"]]}
    if role == "lead":
        if x["stage"] == "synthesis":
            final = x["decision"]
            return dict(idea_id="denoise",action="stop",reason="Registered outcome: "+final["outcome"]+". End this study.",
                rival="Robustness may depend entirely on outliers being isolated.",
                decisive_test="Replicate with independently acquired sensor recordings and natural faults.",
                falsifier="Negligible benefit under adjacent bursts restricts the isolated-spike claim.",
                value_of_next_test="A new measurement source would address external validity better than replaying the same seeds.",
                claim_scope="Paired MAE within the registered conditions. Historical results are conditional on one measured series.")
        idea = x["stage"] == "idea"
        passed = not idea and all(g["passed"] for g in x["gates"])
        ranking = [{"id":i["id"],"reason":i.get("feasibility",i.get("evidence",""))}
                   for i in x["brief"]["ideas"]] if idea else []
        return dict(idea_id="denoise",ranking=ranking,rival="Extra smoothing alone may explain apparent improvement.",
            decisive_test="Compare with a moving average on identical inputs and remove final smoothing.",
            falsifier="A clean-noise loss above the registered tolerance or weak held-out gain defeats the joint claim.",
            value_of_next_test="A cheap paired development test isolates clean-data degradation before one confirmation.",
            claim_scope="Known reference curves under the registered perturbations; field sensor accuracy remains open.",
            action="select" if idea else "advance" if passed else "revise",
            reason="This proposal has a known reference, a matched control and independent repetitions." if idea else
                   "Both development gates passed; freeze this version." if passed else "Retain the failed gate and test selective impulse correction.")
    if role == "designer":
        return dict(protocol_sha256=x["protocol_sha256"],unit="One independently seeded trace or noise realization.",
            baseline=x["protocol"]["baseline"],threats="Within-trace dependence, edge handling and tuning on confirmation.",
            split_policy="Separate seed ranges. Use measured historical shape only during confirmation.",
            stop_rule=x["protocol"]["selection_rule"])
    if role == "proposer":
        n = len(x["history"])
        proposals = [
            ("methods/median5.json","Replace the moving average by a median.","Resistance to isolated impulses.","An unconditional median may degrade Gaussian-only precision."),
            ("methods/screen-mean5.json","Replace samples far from a local median, then apply the original moving average.","Preserve clean smoothing while reducing isolated spikes.","Adjacent outliers can evade the local detector."),
            ("methods/mean3.json","Reduce the averaging window.","A shorter filter may reduce curvature bias.","A narrow window still propagates spikes.")]
        route = n
        if n and any(g["id"]=="clean_guard" and not g["passed"] for g in x["history"][-1]["gates"]):
            route = 1 if n == 1 else 2
        method, change, expect, fail = proposals[route]
        return dict(method_file=method,change=change,expected_observation=expect,failure_interpretation=fail)
    if role == "critic":
        bad = [g["id"] for g in x["gates"] if not g["passed"]]
        return dict(verdict="revise" if bad else "advance",reason="Failed gates: "+", ".join(bad) if bad else "Both prespecified development bounds passed.",
                    counterexample="Adjacent spikes can agree with their local median. Examine the registered burst condition.")
    if role == "writer":
        if x["confirmed"]:
            results="On the untouched split the mean paired MAE gain was [[spike_gain]] under impulses and [[clean_gain]] under Gaussian noise."
        elif x["confirmation_attempted"]:
            results="The reserved confirmation failed technically. Its receipt is retained and the candidate has no confirmed effect."
        else:
            results="The development sequence ended without a qualifying candidate. Confirmation remained unopened."
        return dict(title="An evidence-bound workflow for paired denoising experiments",
            abstract="We evaluated a bounded research workflow with a paired denoising task. The registered joint verdict was "+x["outcome"]+".",
            introduction="Autonomous experiments require traceable data and a way to separate development from confirmation [@ifargan]. We examined that separation in a signal denoising case.",
            methods="We paired each candidate and the moving-average baseline on the same input trace. Separate seed ranges were reserved for development and confirmation. The independent resampling unit was an entire trace [@morris].",
            results=results,limitations="The demonstration uses deterministic role adapters and controlled perturbations of reference curves.",
            discussion="The clean-noise guard addresses damage caused by a filter that improves an impulsive condition. The registered burst stress test probes an adjacent-outlier failure mechanism.",
            conclusion="The experiment demonstrates an auditable decision path within the declared simulation. Transfer to field recordings requires new observations.",
            disclosure="The reference adapters are scripted. A human must review authorship, claims, venue policy and release decisions.")
    raise ValueError(role)


if __name__=="__main__":
    message=json.loads(sys.stdin.buffer.read())
    print(json.dumps(act(message["role"],message["input"]),allow_nan=False))
