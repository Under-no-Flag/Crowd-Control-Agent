"""Score actual services and independently audit closed-loop actions on each native path."""
import argparse
import csv
import sqlite3
from collections import Counter
from pathlib import Path
from statistics import mean

from check_paper_b_baseline_t07 import sha
from experiment_paper_b_baselines import load
from paper_b_pilot import dump
from paper_b_queue_feedback import choose
from run_paper_b_rolling_delivery import verify


def exact_action(protocol, observations, issue, effective, applied, current):
    """Independent exhaustive model answer, used by the evaluator after execution."""
    old, now = observations[-2:]
    elapsed = now["observed_at"]-old["observed_at"]
    rates = [(q-q0+b-b0)/elapsed for q,q0,b,b0 in
             zip(now["queue"],old["queue"],now["admitted"],old["admitted"])]
    rows = []
    for offset in protocol["rate_offsets"]:
        arrivals = [max(0,r+d) for r,d in zip(rates,offset)]
        choices = {}
        for action,capacity in protocol["actions"].items():
            q = now["queue"].copy()
            peak = max(q)
            cost = int(action!=current)*protocol["switch_cost_person_s"]
            for t in range(now["observed_at"],effective+protocol["forecast_s"]):
                slots = protocol["actions"][applied[t]] if t<issue else protocol["actions"][current] if t<effective else capacity
                q = [v-min(s,v)+new for v,s,new in zip(q,slots,arrivals)]
                peak = max(peak,*q)
                cost += sum(q)
            if peak<=protocol["queue_limit"]:
                choices[action] = cost
        rows.append(choices)
    feasible = [a for a in protocol["actions"] if all(a in w for w in rows)]
    if feasible:
        return min(feasible,key=lambda a:max(w[a]-min(w.values()) for w in rows))
    return None


def branch(directory, cfg, world, policy):
    protocol = cfg["delayed_feedback"]
    method = protocol["policies"][policy]
    rules = protocol["actions"]
    cut = cfg["cutoff_s"]
    stop = cut+cfg["evaluation_s"]
    native = load(directory/"native.json")
    proc = load(directory/"process.json")
    assert native["success"] and not native["issues"] and proc["exit_code"]==0
    with (directory/"frames.csv").open(newline="") as f:
        rows = {int(r["second"]):{k:int(v) for k,v in r.items()} for r in csv.DictReader(f)}
    assert list(rows)==list(range(cut,stop+1))
    trace = load(directory/"feedback.json")
    samples = trace["samples"]
    period = protocol["period_s"]
    lag = protocol["report_lag_s"]
    delay = protocol["action_lag_s"]
    assert [s["observed_at"] for s in samples]==list(range(cut-period,stop+1,period))
    for s in samples:
        at = s["observed_at"]
        assert s["available_at"]==at+lag
        if at>=cut:
            assert s["queue"]==[rows[at]["q_a"],rows[at]["q_b"]]
            assert s["admitted"]==[rows[at]["admitted_a"],rows[at]["admitted_b"]]
    logged = {d["issue"]:d for d in trace["decisions"]}
    assert list(logged)==list(range(cut+lag,stop-delay,period))
    assert len(logged)==len(trace["decisions"])
    issued = {}
    applied = {}
    current = "baseline"
    burden = switches = revert_seconds = model_cells = 0
    peak = [0,0]
    above = [[],[]]
    checked = Counter()
    uncertified_feasible = 0
    receipts = [sum(cfg["history_rates_per_side"])]*2
    for t in range(cut,stop):
        active = issued.pop(t,current)
        switches += int(active!=current)
        current = active
        if t in logged:
            row = logged[t]
            visible = [s for s in samples if s["available_at"]<=t]
            assert row==choose(protocol,method,visible,t,t+delay,applied,current)
            assert row["available_at"]<=t and row["effective"]==t+delay
            if method.replace("once_","") in ("cell_boundary","cell_stratified") and row["state"]!="held":
                expected = exact_action(protocol,visible,t,t+delay,applied,current)
                cells = [tuple(v) for v in row["queried_cells"]]
                assert len(set(cells))==len(cells)==row["model_cells"]<=protocol["action_budget"]
                if row["state"]=="common":
                    assert expected==row["action"]
                if row["state"]=="no_common":
                    assert expected is None
                if row["state"]=="undecided" and expected is not None:
                    uncertified_feasible += 1
                checked[row["state"]] += 1
            issued[t+delay] = row["action"]
            model_cells += row["model_cells"]
        applied[t] = current
        assert trace["executed"][str(t)]==current
        offset = t-cut
        before,after = rows[t],rows[t+1]
        delivered = rules["baseline"] if offset%cfg["extra_service_interval_by_world"][world] else rules[current]
        revert_seconds += int(delivered!=rules[current])
        assert delivered==[after["service_limit_a"],after["service_limit_b"]]
        for i,side in enumerate(("a","b")):
            if cfg["remaining_dwell_s"][world]<=offset<cfg["remaining_dwell_s"][world]+cfg["internal_request_window_s"]:
                receipts[i] += cfg["world_requests_per_s"][world][i]
            if offset<cfg["external_arrival_window_s"]:
                receipts[i] += cfg["external_people_per_direction_per_s"]
            assert receipts[i]==after["requests_"+side]
            assert after["admitted_"+side]-before["admitted_"+side]==min(before["q_"+side],delivered[i])
            n = after["q_"+side]
            peak[i] = max(peak[i],n)
            if n>protocol["queue_limit"]:
                above[i].append(offset+1)
        completed = after["completed_a"]+after["completed_b"]
        pending = sum(receipts)-completed
        assert pending==after["approaching"]+after["walking"]+after["q_a"]+after["q_b"]
        initial = cfg["grid_columns"]*cfg["grid_rows"]
        births = 2*cfg["external_people_per_direction_per_s"]*min(offset+1,cfg["external_arrival_window_s"])
        assert after["active"]+completed==initial+births
        burden += pending
    if method.startswith("once_"):
        assert {d["action"] for d in logged.values()}=={next(iter(logged.values()))["action"]}
        assert all(d["state"]=="held" and d["model_cells"]==0 for d in list(logged.values())[1:])
    dbfile = directory/"result.mmdb"
    with sqlite3.connect(dbfile.resolve().as_uri()+"?mode=ro",uri=True) as db:
        assert db.execute("pragma quick_check").fetchone()==("ok",)
        n,minimum=db.execute("select count(*),min(PopulationCount) from Population").fetchone()
        states=dict(db.execute("select EndState,count(*) from AgentInfo group by EndState"))
        assert n==native["final_second"]==stop and states.get(0,0)==after["active"] and states.get(1,0)==completed
    minimum = min(minimum,native["min_active"],min(r["active"] for r in rows.values()))
    assert minimum>5000
    proof = {k:sha(directory/k) for k in ("result.mmdb","frames.csv","feedback.json","native.json","process.json","replay.mm")}
    return dict(policy=policy,world=world,peak=peak,violation=int(any(above)),seconds_above=[len(s) for s in above],
                first_above=[s[0] if s else None for s in above],last_above=[s[-1] if s else None for s in above],
                burden=burden,switches=switches,loss=burden+switches*protocol["switch_cost_person_s"],
                pending_at_end=pending,model_cells=model_cells,revert_seconds=revert_seconds,checks=dict(checked),
                uncertified_feasible=uncertified_feasible,
                minimum=minimum,issues=len(logged),native_wall_s=proc["elapsed_s"],files=proof), trace


def score(out):
    spec,configs,root = verify(out)
    results = []
    pairs = []
    scheduler_pairs = []
    for event,cfg in configs.items():
        path = root/event
        assert (out/"seal.json").stat().st_mtime_ns<=(path/"effective_config.json").stat().st_mtime_ns
        assert cfg==load(path/"effective_config.json")
        manifest=load(path/"manifest.json")
        assert all(sha(path/k)==v for k,v in manifest["frozen_sha256"].items())
        signed=load(out/"seal.json")["files"]
        assert all(v==signed[n] for n,v in manifest["frozen_sha256"].items() if n in signed)
        replay = load(path/"replay_verification.json")
        summaries = load(path/"summary.json")
        expected={(w,p) for w in spec["delivery"] for p in cfg["admission_capacity_per_s"]}
        assert {(r["world"],r["measure"]) for r in summaries}==expected and len(summaries)==len(expected)
        assert replay["success"] and len(replay["branches"])==len(expected)
        assert len({r["public_archive_sha256"] for r in replay["branches"]})==1
        assert len({r["full_history_sha256"] for r in summaries})==1
        assert len({r["history_sha256"] for r in summaries})==1
        first_samples = None
        baselines = []
        for world in spec["delivery"]:
            paths = {}
            scores = {}
            for p in cfg["admission_capacity_per_s"]:
                r,trace = branch(path/world/p,cfg,world,p)
                assert first_samples is None or trace["samples"][:2]==first_samples
                first_samples = trace["samples"][:2]
                paths[p] = trace
                scores[p] = r
                r["event"] = event
                r["net_vs_default"] = r["loss"]-scores["baseline"]["loss"]
                r["harm"] = int(r["violation"] or r["net_vs_default"]>spec["material_loss_person_s"])
                results.append(r)
            baselines.append(scores["baseline"]["files"]["frames.csv"])
            for method in spec["methods"]:
                roll,once = "rolling_"+method,"once_"+method
                left,right = scores[roll],scores[once]
                assert paths[roll]["decisions"][0]==paths[once]["decisions"][0]
                pairs.append(dict(event=event,world=world,method=method,
                           action_changes=sum(a["action"]!=b["action"] for a,b in zip(paths[roll]["decisions"],paths[once]["decisions"])),
                           sensor_changes=sum(a["queue"]!=b["queue"] or a["admitted"]!=b["admitted"]
                                              for a,b in zip(paths[roll]["samples"],paths[once]["samples"])),
                           **{k:left[k]-right[k] for k in ("loss","burden","violation","harm","switches","model_cells")}))
            for mode in ("rolling","once"):
                left,right=(mode+"_"+m for m in ("cell_boundary","cell_stratified"))
                scheduler_pairs.append(dict(event=event,world=world,mode=mode,
                    differing_actions=sum(a["action"]!=b["action"] for a,b in zip(paths[left]["decisions"],paths[right]["decisions"])),
                    differing_queries=sum(a.get("queried_cells")!=b.get("queried_cells") for a,b in zip(paths[left]["decisions"],paths[right]["decisions"])),
                    identical_native_series=scores[left]["files"]["frames.csv"]==scores[right]["files"]["frames.csv"],
                    **{k:scores[left][k]-scores[right][k] for k in ("loss","violation","harm","model_cells")}))
        assert len(set(baselines))==1
    groups = []
    for scope in ["both",*spec["delivery"]]:
        for p in next(iter(configs.values()))["admission_capacity_per_s"]:
            rows=[r for r in results if r["policy"]==p and (scope=="both" or scope==r["world"])]
            groups.append(dict(scope=scope,policy=p,paths=len(rows),violations=sum(r["violation"] for r in rows),
                harms=sum(r["harm"] for r in rows), **{k:mean(r[k] for r in rows) for k in
                ("burden","loss","switches","net_vs_default","model_cells","revert_seconds")}))
    summaries=[]
    for scope in ["both",*spec["delivery"]]:
        for method in spec["methods"]:
            rows=[r for r in pairs if r["method"]==method and (scope=="both" or scope==r["world"])]
            means=[mean(r["loss"] for r in rows if r["event"]==h) for h in configs]
            summaries.append(dict(scope=scope,method=method,paths=len(rows),events=len(means),
                worlds_with_changed_feedback=sum(r["sensor_changes"]>0 for r in rows),
                events_improved=sum(x<0 for x in means),events_worse=sum(x>0 for x in means),events_tied=means.count(0),
                **{k:mean(r[k] for r in rows) for k in ("loss","burden","violation","harm","switches","model_cells")}))
    response=[]
    for method in spec["methods"]:
        for h in configs:
            worlds={r["world"]:r for r in pairs if r["event"]==h and r["method"]==method}
            response.append(dict(event=h,method=method,**{
                k:worlds["alternating"][k]-worlds["full"][k] for k in ("loss","violation","switches","harm")}))
    outputs = dict(branches=results,paired_paths=pairs,policy_scores=groups,paired_scores=summaries,
                   scheduler_pairs=scheduler_pairs,delivery_interaction=response)
    for k,v in outputs.items():
        dump(out/(k+".json"),v)
    assert len(results)==len(configs)*len(spec["delivery"])*len(cfg["admission_capacity_per_s"])
    dump(out/"audit.json",dict(registration=sha(out/"seal.json"),scorer=sha(Path(__file__)),events=len(configs),
        native_runs=len(results),minimum=min(r["minimum"] for r in results),decision_slots=sum(r["issues"] for r in results),
        massmotion_version=manifest["version_output"],database_root=str(root),outputs={k:sha(out/(k+".json")) for k in outputs}))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out",type=Path)
    score(parser.parse_args().out.resolve())
