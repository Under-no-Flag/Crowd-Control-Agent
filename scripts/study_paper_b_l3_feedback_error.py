"""Publish count-noise sensitivity for the fixed L3 trend rule before scoring its branches."""
import argparse
from hashlib import sha256
from pathlib import Path
from random import Random
from statistics import mean

from experiment_paper_b_bund_o3_transfer import summarize
from paper_b_pilot import ROOT
from run_paper_b_bund_direction import sha,load
from run_paper_b_l3_shared_service import paths,unchanged
from score_paper_b_l3_shared_service import feedback_inputs,signatures,verify_decisions


SPEC = ROOT / "config/paper_b_l3_feedback_error.json"


def observed(data, history, offset, radius, seed):
    result = {}
    for cam,value in data.items():
        token = f"{history}/{offset}/{radius}/{seed}/{cam}".encode()
        rng = Random(int.from_bytes(sha256(token).digest(),"big"))
        result[cam] = max(0,value+rng.randint(-radius,radius))
    return result


def seal(out):
    return {p.name:sha(p) for p in (SPEC,Path(__file__),out/"rolling_seal.json",out/"noise_decisions.json")}


def freeze():
    cfg,out,native = paths()
    register()
    verify_decisions()
    spec = load(SPEC)
    truth = {(r["history"],r["start"]):r["decisions"]["trend"]["action"] for r in load(out/"rolling.json")}
    packets = native/"packets"
    ids = signatures(packets)
    rows = []
    gate = load(ROOT/cfg["observation_gate"])
    for event in cfg["histories"]:
        h = event["id"]
        history = load(native/"public"/h/"reference/two_way/observation_bundle.json")
        before = summarize(history,gate["block_s"],gate["blocks"])
        for index in (1,2):
            counts = feedback_inputs(packets,h,index,cfg,ids)
            channels = [c for c in counts[0].keys() & counts[1].keys() if all(b[0] is not None for b in before[c][-2:])]
            for radius in spec["radius_people"]:
                for seed in spec["replicates"]:
                    first,last = [observed(source,h,offset,radius,seed) for source,offset in zip(counts,[0,cfg["offset_s"]],strict=True)]
                    disagree = sum((last[c]-first[c])*(before[c][-1][0]-before[c][-2][0])<0 for c in channels)
                    action = "early" if not channels or 2*disagree>len(channels) else "original"
                    if not radius:
                        assert action == truth[h,index]
                    rows.append(dict(history=h,start=index,radius=radius,replicate=seed,action=action))
    unchanged(out/"noise_decisions.json",rows)
    unchanged(out/"noise_seal.json",seal(out))


def register():
    cfg,out,native = paths()
    unchanged(out/"noise_registration.json",{p.name:sha(p) for p in (SPEC,Path(__file__),ROOT/cfg["observation_gate"])})


def evaluate():
    cfg,out,native = paths()
    register()
    assert load(out/"noise_seal.json") == seal(out)
    assert (out/"noise_seal.json").stat().st_mtime_ns < (out/"native_scores.json").stat().st_mtime_ns
    vals = {(r["history"],r["start"],r["timing"]):r["burden"] for r in load(out/"native_scores.json")}
    predictions = load(out/"noise_decisions.json")
    spec = load(SPEC)
    nominal = {(r["history"],r["start"]):r["action"] for r in predictions if not r["radius"]}
    summary = []
    for radius in spec["radius_people"]:
        events = []
        for event in cfg["histories"]:
            h = event["id"]
            samples = [r for r in predictions if r["radius"]==radius and r["history"]==h]
            assert len(samples) == len(spec["replicates"])*2
            costs = [vals[h,r["start"],r["action"]]-vals[h,r["start"],"original"] for r in samples]
            events.append(dict(history=h,delta=mean(costs),changed_vs_clean=mean(r["action"]!=nominal[h,r["start"]] for r in samples)))
        summary.append(dict(radius=radius,events=events,delta=mean(e["delta"] for e in events),
                            changed_vs_clean=mean(e["changed_vs_clean"] for e in events)))
    unchanged(out/"noise_summary.json",summary)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("phase",choices=["register","freeze","evaluate"])
    {"register":register,"freeze":freeze,"evaluate":evaluate}[p.parse_args().phase]()
