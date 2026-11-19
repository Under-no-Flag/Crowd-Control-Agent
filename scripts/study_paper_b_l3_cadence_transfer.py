"""Hold L3 histories and return-time choices fixed while crossing cadence and working library."""
import argparse
from collections import Counter
from pathlib import Path
from statistics import mean

from experiment_paper_b_bund_misspec_cadence import compare, observations
from experiment_paper_b_camera_cadence import field_schedule
from paper_b_pilot import ROOT
from run_paper_b_bund_direction import load, sha
from run_paper_b_l3_shared_service import CONFIG, paths, unchanged
from score_paper_b_l3_shared_service import service_choice, verify_fixed, work_inputs


def signatures():
    cfg,out,native = paths()
    spec = ROOT / "config/paper_b_bund_misspec_cadence.json"
    inputs = [Path(__file__), spec, CONFIG, out/"fixed_seal.json", out/"cadence_decisions.json",
              ROOT/"scripts/experiment_paper_b_bund_misspec_cadence.py",ROOT/"scripts/experiment_paper_b_camera_cadence.py"]
    fc = ROOT/load(spec)["field_config"]
    inputs.append(fc)
    field = load(fc)["field_sampling"]
    for d in field["days"]:
        inputs += [ROOT/field["source"]/d/"public"/f for f in ("contract.json","observations.csv")]
    return {str(p.relative_to(ROOT)):sha(p) for p in inputs}


def freeze():
    verify_fixed()
    cfg,out,native = paths()
    spec = load(ROOT / "config/paper_b_bund_misspec_cadence.json")
    stat,costs,gates = work_inputs(cfg)
    source = {}
    tol = {}
    for h in cfg["work_histories"]:
        file = ROOT/cfg["work_initial"]/h/"reference/two_way/observation_bundle.json"
        source[h] = observations(load(file))
        tol[h] = {}
        for cam,blocks in stat[h].items():
            n = [v[0] for v in blocks]
            tol[h][cam] = max([gates["minimum_width"][0], *[abs(a-b) for a,b in zip(n,n[1:])]]) if None not in n else None
    field = load(ROOT/spec["field_config"])["field_sampling"]
    cadence = {"full_count_60s":[(i,i) for i in range(-59,1)]}
    for day in field["days"]:
        cadence["field_"+day] = field_schedule(ROOT/field["source"],day,field["series"],59)
    assert set(cadence) == set(spec["observation_modes"])
    rows = []
    for item in cfg["histories"]:
        h = item["id"]
        data = load(native/"public"/h/"reference/two_way/observation_bundle.json")
        current = observations(data)
        for mode,schedule in cadence.items():
            times = [t for t,a in schedule if t<=a<=0]
            assert len(times) == len(schedule)
            checks = {w:compare(v,current,tol[w],data["camera_ids"],times) for w,v in source.items()}
            for lib,members in spec["source_sets"].items():
                eligible = [w for w in members if checks[w]["accepted"]]
                decisions = [service_choice(eligible,"standard",4,lambda w,t:costs[w,index,t],cfg["material_person_s"])
                             for index in (1,2)]
                rows.append(dict(history=h,mode=mode,seconds=len(times),library=lib,eligible=eligible,
                                 checks={w:checks[w] for w in members},decisions=decisions))
    unchanged(out/"cadence_decisions.json",rows)
    unchanged(out/"cadence_seal.json",signatures())


def evaluate():
    cfg,out,native = paths()
    verify_fixed()
    assert load(out/"cadence_seal.json") == signatures()
    assert (out/"cadence_seal.json").stat().st_mtime_ns < (out/"native_scores.json").stat().st_mtime_ns
    scores = {(r["history"],r["start"],r["timing"]):r["burden"] for r in load(out/"native_scores.json")}
    spec = load(ROOT/"config/paper_b_bund_misspec_cadence.json")
    truth = {h["id"]:spec["reference_family"][h["template"]] for h in cfg["histories"]}
    # Check the family labels against the generating schedules before treating them as truth.
    sz = lambda v: (v["warmup_requests"],v["request_block_s"],v["world_first_rates_up_down"])
    for h,label in truth.items():
        target = sz(load(native/"public"/h/"effective_config.json"))
        for w in cfg["work_histories"]:
            reference = sz(load(ROOT/cfg["work"] / "presets" / (w+".json")))
            assert (target == reference) == (w == label)
    rows = []
    for r in load(out/"cadence_decisions.json"):
        h = r["history"]
        matched = truth[h]
        service = []
        regret = []
        for i,decision in enumerate(r["decisions"],1):
            actual = scores[h,i,decision["action"]]
            service.append(actual-scores[h,i,"original"])
            regret.append(actual-min(scores[h,i,t] for t in ("original","early")))
        rows.append(dict(history=h,mode=r["mode"],library=r["library"],sampled_seconds=r["seconds"],
                         supported=matched in spec["source_sets"][r["library"]],
                         retained_true=matched in r["eligible"],retained_other=any(w!=matched for w in r["eligible"]),
                         direct=bool(r["eligible"]),delta=mean(service),regret=mean(regret)))
    grouped = []
    for mode in spec["observation_modes"]:
        for lib in spec["source_sets"]:
            vals = [r for r in rows if r["mode"]==mode and r["library"]==lib]
            assert len(vals)==len(cfg["histories"])
            grouped.append(dict(mode=mode,library=lib,events=len(vals),seconds=vals[0]["sampled_seconds"],
                                **{k:sum(r[k] for r in vals) for k in ("direct","supported","retained_true","retained_other")},
                                false_accept_unsupported=sum(r["direct"] and not r["supported"] for r in vals),
                                false_reject_supported=sum(r["supported"] and not r["retained_true"] for r in vals),
                                service_delta=mean(r["delta"] for r in vals),service_regret=mean(r["regret"] for r in vals)))
    unchanged(out/"cadence_scores.json",rows)
    unchanged(out/"cadence_summary.json",grouped)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("phase",choices=["freeze","evaluate"])
    a=p.parse_args()
    (freeze if a.phase=="freeze" else evaluate)()
