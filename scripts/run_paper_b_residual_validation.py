"""Paper B preset: observation screen, physical trend, active search, separate native audit, decision freeze."""
import argparse
import subprocess
import time
from pathlib import Path
from statistics import mean

from decide_paper_b_multi_history import order_templates
from experiment_paper_b_baselines import load
from paper_b_certify_actions import certify
from paper_b_physical_queue import constant_rate_interval, overflow_lower_bound, predict_queue
from paper_b_pilot import ROOT, dump, sha
from paper_b_residual_search import run_search
from run_paper_b_residual_reference import CONFIG, digest


METHODS = ("rule","point","mean","unpaired","blackbox","uniform","ocba","residual")


def public_pool(packet, design, widths):
    if packet["available_at"] > packet["issue"] or packet["issue"] != design["issue_s"]:
        raise ValueError("Observation outside the decision information set")
    if (len(packet["features"])!=len(widths) or len(widths)!=len(design["public_features"])
            or any(v<=0 for v in widths) or len(packet["booked"])!=2):
        raise ValueError("Observation dimension or calibration scale mismatch")
    templates = {"observed": {"features": design["public_features"]}}
    distances, admitted = order_templates(packet["features"],templates,widths,"all_strict")
    lo, hi = packet.get("total_range", [packet["total"]]*2)
    candidates = [w for w, s in design["worlds"].items() if lo <= sum(s["rates"]) <= hi and
                  all(a >= b for a,b in zip(s["rates"],packet["booked"],strict=True))]
    return (candidates if admitted else []), distances["observed"]


class NativeBank:
    def __init__(self, folder, role, design, terminal_s):
        selection = load(folder / f"{role}.json")
        if selection["design_sha256"] != sha(folder / "design.json") or selection["role"] != role:
            raise ValueError("Native library fingerprint mismatch")
        self.rows = {}
        self.seeds = list(range(len(design[f"{role}_seeds"])))
        self.terminal_s = terminal_s
        for row in selection["rows"]:
            key = row["world"],row["action"],row["replicate"]
            if key in self.rows or row["minimum_population"] <= 5000 or row["role"] != role:
                raise ValueError("Invalid native replicate")
            if row["order_seed"] != design[f"{role}_seeds"][row["replicate"]] or row["history_sha256"] != design["predecision_history_sha256"]:
                raise ValueError("Unpaired native history or order")
            self.rows[key] = row
        expected = {(w,a,s) for w in design["worlds"] for a in design["actions"] for s in self.seeds}
        if set(self.rows) != expected:
            raise ValueError("Incomplete native library")

    def query(self, world, action, seed):
        row = self.rows[world,action,seed]
        return dict(J=row["J"] + self.terminal_s * row["pending_at_end"], g=row["g"])


def no_action(status):
    return dict(status=status, action=None, menu=[], conditions=[])


def physical_grid(design, terminal_s):
    cfg = design["physical_config"]
    result, proofs = {}, {}
    horizon = cfg["evaluation_s"]
    for w in design["worlds"]:
        result[w], proofs[w] = {}, {}
        for a in design["actions"]:
            physical = predict_queue(cfg,w,a)
            physical["raw_J"] = physical["J"]
            physical["J"] += terminal_s * physical["pending"]
            result[w][a] = physical
            proofs[w][a] = []
            for side, capacity in enumerate(cfg["admission_capacity_per_s"][a]):
                # At a receiver, issued requests include people still walking. Only a documented
                # lower bound on arrivals at its queue can witness unavoidable spillback.
                guarantee = design.get("receiver_flow_bounds",{}).get(w,{}).get(a,{}).get(str(side))
                if guarantee is None:
                    guarantee = dict(initial_lower=0, arrivals_lower=[0]*(horizon+1),
                                     admissions_upper=[t*capacity for t in range(horizon+1)],
                                     diversions_upper=[0]*(horizon+1))
                proof = overflow_lower_bound(**guarantee,queue_limit=cfg["queue_limit_per_direction_people"])
                certificate = {k:v for k,v in proof.items() if k!="lower_bounds"}
                # B11 requires an independently known continuous inflow at the gate.
                terms = design.get("constant_receiver_flows",{}).get(w,{}).get(a,{}).get(str(side))
                certificate["constant_rate_interval"] = (constant_rate_interval(**terms) if terms else
                    {"applicable":False,"feasible":None,"reason":"Continuous inflow and unblocked service at receiver unverified"})
                proofs[w][a].append(certificate)
    return result, proofs


def initial_design(worlds, scenarios, booked):
    # Select a central and an extreme published demand vector before observing native outcomes.
    mid = [(min(scenarios[w]["rates"][j] for w in worlds)+max(scenarios[w]["rates"][j] for w in worlds))/2
           for j in (0,1)]
    def distance(w):
        return sum((v-c)**2 for v,c in zip(scenarios[w]["rates"],mid))
    centre = min(worlds,key=lambda w:(distance(w),scenarios[w]["dwell_s"],w))
    other = [w for w in worlds if w != centre]
    if not other:
        return [centre]
    target = 0 if booked[0] >= booked[1] else 1
    return [centre,max(other,key=lambda w:(distance(w),scenarios[w]["rates"][target],w))]


def proxy_choice(margins, costs, actions, base, tolerance, average=False):
    """Point, mean and black-box decisions share the same terminal cost and local limits."""
    worlds = list(costs)
    aggregate = mean if average else max
    menu = [a for a in actions if all(aggregate(margins[w][a][j] for w in worlds) <= 0
            for j in range(len(margins[worlds[0]][a]))) and aggregate(costs[w][a]-costs[w][base] for w in worlds)<=tolerance]
    if not menu:
        return no_action("no_predicted_action")
    if average:
        choice = min(menu,key=lambda a:mean(costs[w][a] for w in worlds))
    else:
        choice = min(menu,key=lambda a:max(costs[w][a]-min(costs[w][x] for x in actions if max(margins[w][x])<=0)
                                          for w in worlds))
    return dict(status="direct",action=choice,menu=menu,conditions=[])


def simple(method, worlds, initial, booked, actions, bank, budget, tolerance):
    if method == "rule":
        a = actions[0] if booked[0]==booked[1] else actions[1 if booked[0]>booked[1] else 2]
        return dict(status="direct",action=a,menu=[a],conditions=[]), []
    selected = initial[:1] if method=="point" else worlds
    per_cell = min(len(bank.seeds), budget//(len(selected)*len(actions)))
    if per_cell == 0:
        return no_action("budget_unresolved"), []
    trace, costs, margins = [], {}, {}
    for w in selected:
        costs[w], margins[w] = {}, {}
        for a in actions:
            rows = []
            for s in bank.seeds[:per_cell]:
                obs=bank.query(w,a,s)
                rows.append(obs)
                trace.append(dict(world=w,action=a,seed=s,**obs))
            costs[w][a] = mean(r["J"] for r in rows)
            margins[w][a] = [mean(v) for v in zip(*(r["g"] for r in rows),strict=True)]
    return proxy_choice(margins,costs,actions,actions[0],tolerance,average=method=="mean"), trace


def run_policy(method, worlds, packet, design, coarse, proofs, bank, final, settings, budget, risk):
    actions, scenarios = design["actions"], design["worlds"]
    tolerance = settings["epsilon_loss"]
    total_cap = budget["search"] + budget["confirmation"]
    if method == "rule" or not worlds:
        if method == "rule":
            d, trace = simple(method,worlds,[],packet["booked"],actions,bank,total_cap,tolerance)
        else:
            d,trace = no_action("no_compatible_scenario"), []
        return d, {"search":{"trace":trace,"used":0},"confirmation":{"trace":[],"used":0}}
    initial = initial_design(worlds,scenarios,packet["booked"])
    if method in ("point","mean"):
        d, trace = simple(method,worlds,initial,packet["booked"],actions,bank,total_cap,tolerance)
        return d, {"search":{"trace":trace,"used":len(trace)},"confirmation":{"trace":[],"used":0}}
    x = {w:[*scenarios[w]["rates"],scenarios[w]["dwell_s"]] for w in worlds}
    algorithm = "uniform" if method=="unpaired" else method
    physics_rejected = {a:dict(world=w,reason="certified_flow_bound",region=j)
                        for a in actions for w in worlds for j,p in enumerate(proofs[w][a]) if p["certified_overflow"]}
    # A physically vetoed incumbent is retained only as the common cost reference.
    searched_actions = [a for a in actions if a == actions[0] or a not in physics_rejected] if method=="residual" else actions
    grid = {w:{a:coarse[w][a] for a in searched_actions} for w in worlds}
    search = run_search(x,grid,searched_actions,bank.seeds,
                        total_cap if method=="blackbox" else budget["search"],bank.query,
                        initial_worlds=initial, method=algorithm, settings=settings)
    if method=="blackbox":
        post = search["posterior"]
        g = {w:{a:post[w][a]["g"] for a in actions} for w in worlds}
        costs = {w:{a:post[w][a]["dJ"] for a in actions} for w in worlds}
        d = proxy_choice(g,costs,actions,actions[0],tolerance)
        return d,dict(search=search,confirmation={"trace":[],"used":0})
    d, native = certify(worlds,actions,scenarios,search,final.query,final.seeds,budget["confirmation"],
                        z=risk["z"], tolerance=tolerance, interval=method=="unpaired",
                        physics_rejected=physics_rejected if method=="residual" else None,
                        posterior_order=method=="residual")
    d["proof_excluded"] = physics_rejected if method=="residual" else {}
    return d,dict(search=search,confirmation=native)


def read_packets(spec, out, design):
    archive = ROOT / spec["t10"]
    signed = load(archive/"evaluation_seal.json")["packets"]
    public_paths = sorted((archive/"public/evaluation").glob("*.json"))
    if {p.name:sha(p) for p in public_paths} != signed:
        raise ValueError("Frozen transfer histories changed")
    transfer = {p.stem:load(p) for p in public_paths}
    mechanism = dict(issue=design["issue_s"],available_at=design["available_at_s"],
                     features=design["public_features"], total=12,booked=[0,0],total_range=[6,24])
    return dict(prospective=load(out/"public.json"),transfer=transfer,mechanism={"all_ten":mechanism})


def decide(config):
    spec=load(config)
    if set(spec) != {"bank","output","native_root","t10","calibration","loss","risk","search","budgets","methods","prospective"}:
        raise ValueError("Unexpected experiment configuration fields")
    if len(set(spec["methods"]))!=len(spec["methods"]) or not set(spec["methods"])<=set(METHODS):
        raise ValueError("Invalid method list")
    bank_dir, out = ROOT/spec["bank"], ROOT/spec["output"]
    if (out/"decision_seal.json").exists():
        raise FileExistsError("Decisions already sealed")
    registration = load(out/"design_seal.json")
    if sha(config)!=registration["config_sha256"] or sha(bank_dir/"design.json")!=registration["bank_design"]:
        raise ValueError("Experiment registration changed")
    audit=load(bank_dir/"audit.json") if (bank_dir/"audit.json").exists() else load(bank_dir/"bank.json")["audit"]
    if any(sha(bank_dir/f)!=h for f,h in audit["hashes"].items()):
        raise ValueError("Bank audit failed")
    design=load(bank_dir/"design.json")
    cfg, risk=design["physical_config"],spec["risk"]
    if cfg["queue_limit_per_direction_people"]!=risk["queue_limit_people"]:
        raise ValueError("Different reference and work queue thresholds")
    terminal=spec["loss"]["terminal_pending_s"]
    bank,final=(NativeBank(bank_dir,role,design,terminal) for role in ("search","confirmation"))
    if set(design["search_seeds"]) & set(design["confirmation_seeds"]) or len(final.seeds)<risk["min_confirmation_reps"]:
        raise ValueError("Invalid confirmation orders")
    settings=dict(spec["search"])
    if settings.pop("method")!="residual":
        raise ValueError("Unsupported primary method")
    settings.update(z=risk["z"],epsilon_loss=spec["loss"]["material_person_s"])
    widths=load(ROOT/spec["calibration"])["widths"]
    dump(out/"effective_config.json",dict(preset=spec,physics=cfg,free_speed_m_s=1.25,public_feature_widths=widths,
         search=settings,search_seeds=design["search_seeds"],confirmation_seeds=design["confirmation_seeds"],
         confirmation_ordering={"residual":"search posterior","other_paired_methods":"fixed registration order"},
         scope="Finite registered controls and worlds; unresolved unmeasured worlds receive no safety clearance."))
    started=time.perf_counter()
    coarse, proofs=physical_grid(design,terminal)
    physics_seconds=time.perf_counter()-started
    dump(out/"physical.json",dict(cells=coarse,proofs=proofs,wall_seconds=physics_seconds))
    packets=read_packets(spec,out,design)
    traces,cache,rows={},{},[]
    for panel,events in packets.items():
        for event,packet in events.items():
            worlds, distance=public_pool(packet,design,widths)
            for budget in spec["budgets"]:
                for method in spec["methods"]:
                    # Identical admissible worlds and public direction bounds imply an identical experiment.
                    key=digest([method,worlds,packet["booked"],budget])
                    if key not in cache:
                        started=time.perf_counter()
                        d,t=run_policy(method,worlds,packet,design,coarse,proofs,bank,final,settings,budget,risk)
                        policy_seconds=time.perf_counter()-started
                        for act in d["menu"]:
                            if act not in design["actions"]:
                                raise ValueError("Unknown issued action")
                        if d["action"] is not None:
                            d["controls"]=dict(location="anonymous receiver A and B",rate_people_per_s=cfg["admission_capacity_per_s"][d["action"]],
                                start_after_issue_s=0,valid_for_s=cfg["evaluation_s"])
                        for condition in d["conditions"]:
                            condition["controls"]=dict(location="anonymous receiver A and B",
                                rate_people_per_s=cfg["admission_capacity_per_s"][condition["action"]],
                                start_after_issue_s=0,valid_for_s=cfg["evaluation_s"])
                        sc,fc=t["search"]["used"],t["confirmation"]["used"]
                        if sc+fc > budget["search"]+budget["confirmation"]:
                            raise ValueError("Native budget exceeded")
                        native_seconds=sum(bank.rows[r["world"],r["action"],r["seed"]]["elapsed_s"] for r in t["search"]["trace"])
                        native_seconds+=sum(final.rows[r["world"],r["action"],r["replicate"]]["elapsed_s"] for r in t["confirmation"]["trace"])
                        trace_path=f"traces/{key}.json"
                        dump(out/trace_path,t)
                        traces[trace_path]=sha(out/trace_path)
                        cache[key]=(d,dict(search=sc,confirmation=fc,total=sc+fc,native_seconds_sum=native_seconds,
                                          policy_replay_seconds=policy_seconds),trace_path)
                    d,cost,trace_path=cache[key]
                    rows.append(dict(panel=panel,event=event,budget_name=budget["name"],method=method,
                                     source_distance=distance,worlds=worlds,decision=d,cost=cost,trace=trace_path))
    dump(out/"decisions.json",rows)
    sources=[config,out/"effective_config.json",ROOT/spec["calibration"],ROOT/spec["t10"]/"evaluation_seal.json",
             *[bank_dir/n for n in ("bank.json","design.json","search.json","confirmation.json","public.json")],
             *[ROOT/"scripts"/n for n in ("run_paper_b_residual_validation.py","paper_b_physical_queue.py",
                "paper_b_certify_actions.py","paper_b_residual_search.py","run_paper_b_residual_reference.py",
                "decide_paper_b_multi_history.py")]]
    dump(out/"decision_seal.json",dict(design=sha(out/"design_seal.json"),public=sha(out/"public.json"),
         decisions=sha(out/"decisions.json"),traces=traces,physical=sha(out/"physical.json"),
         inputs={p.resolve().relative_to(ROOT).as_posix():sha(p) for p in sources},
         code_version=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()))
    print(f"Sealed {len(rows)} decisions and {len(traces)} distinct query transcripts.")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config",type=Path,default=CONFIG)
    decide(parser.parse_args().config)
