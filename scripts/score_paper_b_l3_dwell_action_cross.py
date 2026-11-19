"""Independently reconstruct T07 service effects and their interaction with hidden dwell."""
from pathlib import Path
from statistics import mean

from check_paper_b_baseline_t07 import frames
from evaluate_paper_b_l3_shared_service import sdk
from package_paper_b_scene_bank import check_database
from paper_b_pilot import ROOT
from run_paper_b_bund_direction import load,sha
from run_paper_b_l3_dwell_action_cross import context,verify_seal
from run_paper_b_l3_shared_service import unchanged
from summarize_paper_b_bund_direction import restore_camera_rounding
from verify_paper_b_bund_service_archive import reconstruct


def category(value,band):
    return int(value>band)-int(value< -band)


def readback(cfg,src,out,durations,seeds):
    records=[]
    for seed in seeds:
        prev=src/"native/test"/seed
        archived=prev/"reference/two_way"
        raw=sha(archived/"trajectories.csv")
        source=load(archived/"run_report.json")
        reference=frames(archived)
        old_model=load(prev/"effective_config.json")
        assert old_model.pop("history_only")
        actions=load(out/"native"/seed/"ready/effective_config.json")["controls"]
        old_model["controls"]=actions
        for state,duration in durations.items():
            d=out/"native"/seed/state
            bound=load(d/"bound.json")
            assert bound["manifest"]==sha(d/"manifest.json") and bound["duration"]==duration
            assert (out/"seal.json").stat().st_mtime_ns <= (d/"bound.json").stat().st_mtime_ns
            m=load(d/"manifest.json")
            model=load(d/"effective_config.json")
            assert model==dict(old_model,remaining_dwell_at_cutoff_s={"reference":duration})==m["effective_protocol"]
            assert all(sha(ROOT/p)==v for p,v in m["input_hashes"].items())
            branches=[Path(p).parent for p in m["branches"]]
            restore_camera_rounding(d,branches,model)
            sdk("verify_paper_b_replays_sdk.py",d,"PAPER_B_EXPERIMENT","reopen.log")
            reopen=load(d/"replay_sdk_verification.json")
            assert reopen["success"] and len(reopen["projects"])==3
            ordinary=frames(branches[0])
            cut=model["cutoff_s"]
            for i,b in enumerate(branches):
                rep=load(b/"run_report.json")
                assert rep["native_done"] and rep["success"] and not rep["issues"] and rep["observed_gate_violations"]==0
                assert load(b/"process_report.json")["exit_code"]==0 and rep["history_sha256"]==source["history_sha256"]
                assert sha(b/"trajectories.csv")==raw
                assert rep["deferred_requests"]==duration*sum(model["world_first_rates_up_down"]["reference"])
                if i:
                    direction=b.name.split("_")[0]
                    assert sum(rep["rerouted"])>0
                    assert any(p=="control" and ch==model["study_channel"] and side==direction and n>0 for p,ch,side,n in rep["physical_entries"])
                    assert any(p=="recovery" and ch==model["study_channel"] and side!=direction and n>0 for p,ch,side,n in rep["physical_entries"])
                trace=frames(b)
                assert trace[:len(reference)]==reference and reference[-1]["second"]==cut
                assert all(r["active"]+r["exited"]==2*model["initial_per_level"] for r in trace)
                assert all((r["up_requests"],r["down_requests"])==(s["up_requests"],s["down_requests"])
                           for r,s in zip(trace,ordinary,strict=True))
                result=reconstruct(b,model,cfg["horizon"])
                minimum=check_database(b/"behavior.mmdb",1,rep["final_second"])
                assert minimum==rep["minimum_active"]>5000
                at=[r for r in trace if cut<r["second"]<=cut+cfg["horizon"]]
                assert len(at)==cfg["horizon"] and sum(r["unfinished_first_trips"] for r in at)==result["burden"]
                assert result["completed"]==at[-1]["up_arrivals"]+at[-1]["down_arrivals"]
                records.append(dict(seed=seed,state=state,action=b.name,minimum=minimum,native_s=load(b/"process_report.json")["elapsed_s"],
                                    deferred=rep["deferred_requests"],pending=at[-1]["unfinished_first_trips"],net=result["burden"]+2*cfg["switch_cost"]*bool(i),
                                    public_sha=sha(archived/"observation_bundle.json"),**result))
    assert len(records)==len(seeds)*6 and len({r["db_sha256"] for r in records})==len(records)
    unchanged(out/"cells.json",records)
    return records


def summarize(cfg,out,seeds,cells):
    actions=list(dict.fromkeys(r["action"] for r in cells))
    states=["ready","remaining_dwell"]
    table={(r["seed"],r["state"],r["action"]):r for r in cells}
    net={k:v["net"]-table[k[0],k[1],actions[0]]["net"] for k,v in table.items()}
    rows=[]
    events=[]
    for seed in seeds:
        for a in actions[1:]:
            ready,delayed=[net[seed,s,a] for s in states]
            rows.append(dict(seed=seed,action=a,ready_delta=ready,delayed_delta=delayed,interaction=delayed-ready,
                             ready_class=category(ready,cfg["material"]),delayed_class=category(delayed,cfg["material"]),
                             harm_flip=(ready>cfg["material"])!=(delayed>cfg["material"]),
                             benefit_flip=(ready< -cfg["material"])!=(delayed< -cfg["material"])))
        costs=[[net[seed,s,a] for a in actions] for s in states]
        informed=mean(min(v) for v in costs)
        fixed=min(map(mean,zip(*costs)))
        assert fixed>=informed
        optimum=[[a for a,v in zip(actions,group) if v==min(group)] for group in costs]
        events.append(dict(seed=seed,mean_interaction=mean(r["interaction"] for r in rows if r["seed"]==seed),
                           informed_gain=fixed-informed,common_optimum=bool(set(optimum[0])&set(optimum[1])),
                           ordinary_dwell_delta=table[seed,states[1],actions[0]]["net"]-table[seed,states[0],actions[0]]["net"]))
    policies=[]
    errors=[]
    for r in load(out/"policies.json"):
        seed=r["seed"]
        actual=r["action"] or actions[0]
        changes=[net[seed,s,actual] for s in states]
        best=[min(net[seed,s,a] for a in actions) for s in states]
        policies.append(dict(seed=seed,method=r["method"],direct=r["action"] is not None,
                             loss=mean(changes),service_harm=mean(x>cfg["material"] for x in changes),
                             regret=mean(x-y for x,y in zip(changes,best))))
        if r["method"]=="maintain":
            continue
        for s in states:
            for a in actions:
                permission="unknown" if r["allowed"] is None else ("permit" if a in r["allowed"] else "reject")
                errors.append(dict(seed=seed,state=s,action=a,method=r["method"],work_claim=permission,
                                   actually_harmful=net[seed,s,a]>cfg["material"]))
    unchanged(out/"paired_interactions.json",rows)
    unchanged(out/"events_scored.json",events)
    unchanged(out/"policy_scores.json",policies)
    unchanged(out/"permission_scores.json",errors)
    bounds=lambda vals:[min(vals),max(vals)]
    summary=dict(events=len(events),cells=len(cells),minimum=min(r["minimum"] for r in cells),
                 effect_range=bounds([r[k] for k in ("ready_delta","delayed_delta") for r in rows]),
                 interaction_range=bounds([r["interaction"] for r in rows]),material_interactions=sum(abs(r["interaction"])>cfg["material"] for r in rows),
                 common_optimum_histories=sum(r["common_optimum"] for r in events),
                 sign_reversals=sum(r["ready_delta"]*r["delayed_delta"]<0 for r in rows),
                 mean_interaction=mean(r["mean_interaction"] for r in events),harm_flips=sum(r["harm_flip"] for r in rows),
                 benefit_flips=sum(r["benefit_flip"] for r in rows),mean_value_of_dwell=mean(r["informed_gain"] for r in events),
                 pending_range=bounds([r["pending"] for r in cells]),base_state_difference=bounds([r["ordinary_dwell_delta"] for r in events]))
    unchanged(out/"summary.json",summary)
    files=["seal.json","cells.json","paired_interactions.json","events_scored.json","policy_scores.json","permission_scores.json","summary.json"]
    unchanged(out/"verification.json",dict(code=sha(Path(__file__)),files={f:sha(out/f) for f in files}))


if __name__=="__main__":
    cfg,_,src,out,durations,seeds=context()
    verify_seal(out)
    summarize(cfg,out,seeds,readback(cfg,src,out,durations,seeds))
