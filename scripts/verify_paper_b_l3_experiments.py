"""Verify archive identity and the two L3 headline comparisons without rerunning simulations."""
import argparse
from math import inf
from pathlib import Path
from statistics import mean

from calibrate_paper_b_l3_o3_support import CONFIG
from paper_b_pilot import ROOT
from run_paper_b_bund_direction import load,sha
from run_paper_b_l3_shared_service import paths,unchanged
from score_paper_b_l3_shared_service import verify_decisions


def service():
    cfg,out,native=paths()
    verify_decisions()
    signed=load(out/"verification.json")
    assert all(sha(out/f)==v for f,v in signed["files"].items())
    rows=load(out/"native_scores.json")
    archive={}
    for row in rows:
        model=load(native/"public"/row["history"]/"effective_config.json")
        branch=native/row["timing"]/row["history"]/"reference"/model["controls"][row["start"]]
        assert sha(branch/"behavior.mmdb")==row["db_sha256"]
        archive[row["history"],row["start"],row["timing"]]=row["burden"]
    assert len(archive)==signed["cells"]==20
    scored=load(out/"policy_scores.json")
    for r in scored:
        h,i=r["history"],r["start"]
        delta=archive[h,i,r["rolling_action"]]-archive[h,i,r["fixed_action"]]
        assert delta==r["rolling_minus_fixed"]
    deltas=[archive[h["id"],i,"early"]-archive[h["id"],i,"original"] for h in cfg["histories"] for i in (1,2)]
    attainable=load(out/"timing_opportunity.json")
    assert mean(max(0,-v) for v in deltas)==attainable["mean_oracle_gain"]
    assert sum(abs(v)>cfg["material_person_s"] for v in deltas)==attainable["material_differences"]
    signs=["verification.json","support_diagnosis.json","work_action_support.json","noise_registration.json",
           "noise_seal.json","noise_summary.json","cadence_seal.json","cadence_summary.json","service_and_support.png"]
    unchanged(out/"archive_audit.json",dict(native_readback=len(archive),checks={f:sha(out/f) for f in signs}))


def calibration():
    spec=load(CONFIG)
    out=ROOT/spec["panel"]
    scores={phase:load(out/(phase+"_scores.json")) for phase in ("calibration","test")}
    signed=load(out/"verification.json")
    assert all(sha(out/f)==v for f,v in signed["hashes"].items())
    for phase,rows in scores.items():
        for r in rows:
            folder=out/"native"/phase/str(r["seed"])/"reference/two_way"
            assert sha(folder/"behavior.mmdb")==r["database_sha256"]
            assert sha(folder/"observation_bundle.json")==r["packet_sha256"]
    def score(r,w):
        cell=r["checks"][w]
        return cell["largest_scaled_error"] if cell["observed"]>0 and cell["mask_mismatch"]==0 else inf
    q={w:max(score(r,w) for r in scores["calibration"] if r["family"]==w) for w in spec["work_histories"]}
    assert load(out/"thresholds.json")=={w:(None if v==inf else v) for w,v in q.items()}
    for r in scores["test"]:
        assert set(r["original"])=={w for w in q if score(r,w)<=1}
        assert set(r["calibrated"])=={w for w in q if q[w]<inf and score(r,w)<=q[w]}
    signs=["verification.json","original_panel_secondary.json","calibration_and_holdout.png"]
    unchanged(out/"archive_audit.json",dict(native_readback=sum(map(len,scores.values())),checks={f:sha(out/f) for f in signs}))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("experiment",choices=["service","calibration"])
    (service if parser.parse_args().experiment=="service" else calibration)()
