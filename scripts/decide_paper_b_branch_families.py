"""Freeze the existing Paper B decision policies on a new anonymous native scenario family."""
import argparse
import subprocess
from pathlib import Path

from build_paper_b_residual_bank import publish
from experiment_paper_b_baselines import load
from experiment_paper_b_visible_count_rule import action as visible_action, public_counts
from paper_b_pilot import ROOT, sha
from run_paper_b_residual_reference import digest
from run_paper_b_residual_validation import METHODS, NativeBank, physical_grid, public_pool, run_policy


PRESET = ROOT / "config/paper_b_branch_family_validation.json"


def receipts(trace, bank, confirm, budget, one_stage):
    cost = {}
    for phase, adapter, seed_key in (("search", bank, "seed"), ("confirmation", confirm, "replicate")):
        calls = trace[phase]["trace"]
        keys = {(r["world"], r["action"], r[seed_key]) for r in calls}
        if len(calls) != trace[phase]["used"] or len(keys) != len(calls):
            raise ValueError("Query trace does not match its receipts")
        for r in calls:
            expected = adapter.query(r["world"], r["action"], r[seed_key])
            if r["J"] != expected["J"] or list(r["g"]) != expected["g"]:
                raise ValueError("Query receipt differs from native branch")
        limit = (budget["search"] + budget["confirmation"] if phase == "search" else 0) if one_stage else budget[phase]
        if len(keys) > limit:
            raise ValueError("Registered query budget exceeded")
        cost[phase] = len(keys)
    return dict(**cost, total=sum(cost.values()))


def verify_seal(folder):
    seal = load(folder/"decision_seal.json")
    for name, expected in seal["inputs"].items():
        if sha(ROOT/name) != expected:
            raise ValueError(f"Changed decision input: {name}")
    for name, expected in seal["outputs"].items():
        if sha(folder/name) != expected:
            raise ValueError(f"Changed decision output: {name}")
    return seal


def decide(family):
    protocol = load(PRESET)
    out = ROOT / protocol["families"][family]
    if (out/"decision_seal.json").exists():
        verify_seal(out)
        print("Verified signed decisions", out, flush=True)
        return
    if (out/"reference.json").exists():
        raise ValueError("Cannot make fresh decisions after evaluation results are available")
    source = ROOT / protocol["parent_preset"]
    original = load(source)
    rule_path = ROOT/protocol["visible_rule"]
    rule = load(rule_path)
    design = load(out/"design.json")
    actions = design["actions"]
    risk = original["risk"]
    terminal = original["loss"]["terminal_pending_s"]
    settings = dict(original["search"])
    if settings.pop("method") != "residual" or actions[0] != protocol["base_action"]:
        raise ValueError("Unexpected residual preset or incumbent")
    settings.update(z=risk["z"],epsilon_loss=original["loss"]["material_person_s"])
    if set(protocol["decision_methods"]) != set(METHODS) | {"visible_count_rule"}:
        raise ValueError("Expected original comparators and visible-count baseline")
    cfg = design["physical_config"]
    if cfg["queue_limit_per_direction_people"] != risk["queue_limit_people"]:
        raise ValueError("Work bank uses a different queue threshold")
    if set(design["search_seeds"]) & set(design["confirmation_seeds"]):
        raise ValueError("Search and confirmation orders overlap")
    bank = NativeBank(out,"search",design,terminal)
    confirm = NativeBank(out,"confirmation",design,terminal)
    if len(confirm.seeds) < risk["min_confirmation_reps"]:
        raise ValueError("Insufficient independent confirmation replicates")
    calibration = ROOT/original["calibration"]
    widths = load(calibration)["widths"]
    sources = [PRESET,source,rule_path,calibration,Path(__file__),
               *(ROOT/"scripts"/name for name in ("paper_b_certify_actions.py","paper_b_residual_search.py",
                 "paper_b_physical_queue.py","run_paper_b_residual_validation.py","experiment_paper_b_visible_count_rule.py",
                 "decide_paper_b_multi_history.py","run_paper_b_residual_reference.py")),
               *(out/name for name in ("study.json","design.json","search.json","confirmation.json","public.json"))]
    native_inputs = [ROOT/"config"/f"paper_b_{family}.json", ROOT/"scripts"/f"build_paper_b_{family}.py",
                     ROOT/"scripts"/f"paper_b_{family}_order.py",ROOT/"scripts"/f"paper_b_{family}_sdk.py"]
    sources.extend(p for p in native_inputs if p.is_file())
    if (out/"coarse.json").is_file():
        sources.append(out/"coarse.json")
        coarse = load(out/"coarse.json")
        # Only a documented receiver lower bound permits a proof-based veto.
        if design.get("receiver_flow_bounds"):
            raise ValueError("Custom predictor and receiver certificates require a joint adapter")
        proofs = {w:{a:[{"certified_overflow":False} for _ in ("a","b")] for a in actions} for w in design["worlds"]}
    else:
        coarse,proofs = physical_grid(design,terminal)
    for w in design["worlds"]:
        for a in actions:
            c=coarse[w][a]
            if len(c["g"])!=2 or abs(c["J"]-(c["raw_J"]+terminal*c["pending"]))>1e-6:
                raise ValueError("Physical prediction has inconsistent units or terminal weight")
    public = load(out/"public.json")
    gates = dict(risk=risk, loss=original["loss"], search=settings, widths=widths,
                 budgets=original["budgets"],methods=protocol["decision_methods"],
                 equal_weight_worlds=True, target=protocol["endpoints"][family])
    publish(out/"effective_policy.json",gates)
    sources.append(out/"effective_policy.json")
    decisions, cache, trace_files = [], {}, {}
    (out/"policy_traces").mkdir(exist_ok=True)

    def evaluate(event, packet, methods, visible=None):
        worlds, distance=public_pool(packet,design,widths)
        rows=[]
        for budget in original["budgets"]:
            for method in methods:
                key=digest([method,worlds,packet["booked"],budget,visible if method=="visible_count_rule" else None])
                if key not in cache:
                    if method == "visible_count_rule":
                        selected = visible_action(visible,rule)
                        if selected not in actions:
                            raise ValueError(f"Unrepresented fixed control {selected}")
                        d=dict(status="direct",action=selected,menu=[selected],conditions=[],visible_people=visible)
                        trace={stage:dict(used=0,trace=[]) for stage in ("search","confirmation")}
                    else:
                        d,trace=run_policy(method,worlds,packet,design,coarse,proofs,bank,confirm,settings,budget,risk)
                    cost=receipts(trace,bank,confirm,budget,method in ("rule","visible_count_rule","point","mean","blackbox"))
                    def controls(a):
                        return dict(location="anonymous receiving gates A/B", rate_people_per_s=cfg["admission_capacity_per_s"][a],
                                    applies_for_s=cfg["evaluation_s"])
                    if d["action"] is not None:
                        d["controls"]=controls(d["action"])
                    for condition in d["conditions"]:
                        condition["controls"]=controls(condition["action"])
                    path=f"policy_traces/{key}.json"
                    publish(out/path,trace)
                    trace_files[path]=sha(out/path)
                    cache[key]=(d,cost,path)
                d,cost,path=cache[key]
                rows.append(dict(event=event,method=method,budget_name=budget["name"],worlds=worlds,
                                 source_distance=distance,decision=d,cost=cost,trace=path))
        return rows

    for event,packet in public.items():
        stream=Path(packet["public_positions"])
        if sha(stream)!=packet["public_positions_sha256"]:
            raise ValueError("Published camera time series changed")
        count=public_counts(stream,packet["issue"],packet["history"])[-1]
        decisions.extend(evaluate(event,packet,protocol["decision_methods"],count))
    # Conditional-on-template diagnostic. It is outside the independent event panel.
    anchor=dict(next(iter(public.values())),features=design["public_features"])
    mechanism=evaluate("work_template",anchor,METHODS)
    publish(out/"unscored_mechanism.json",mechanism)
    publish(out/"decisions.json",decisions)
    files = {f:sha(out/f) for f in ("decisions.json","unscored_mechanism.json")}
    publish(out/"decision_seal.json", dict(family=family,public=sha(out/"public.json"),decisions=files["decisions.json"],
            inputs={p.resolve().relative_to(ROOT).as_posix():sha(p) for p in sources},outputs={**files,**trace_files},
            code_version=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()))
    print(f"Signed {len(decisions)} decisions for {family}",flush=True)


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("family",choices=tuple(load(PRESET)["families"]))
    decide(parser.parse_args().family)
