"""Transfer independent family thresholds back to the original four events as a secondary analysis."""
from pathlib import Path
from statistics import mean

from calibrate_paper_b_l3_o3_support import CONFIG, residual, verify_calibration
from paper_b_pilot import ROOT
from run_paper_b_bund_direction import load,sha
from run_paper_b_l3_shared_service import paths,unchanged
from score_paper_b_l3_shared_service import service_choice,verify_fixed,work_inputs


if __name__=="__main__":
    cfg,original,_=paths()
    experiment=load(CONFIG)
    out=ROOT/experiment["panel"]
    verify_fixed()
    verify_calibration(out)
    calibrated=load(out/"thresholds.json")
    work=cfg["work_histories"]
    diagnostics=load(original/"support_diagnosis.json")["rows"]
    _,costs,_=work_inputs(cfg)
    results={(r["history"],r["start"],r["timing"]):r for r in load(original/"native_scores.json")}
    fixed=load(original/"fixed.json")
    rows=[]
    for initial in fixed:
        if initial["budget"]!=4:
            continue
        h,i=initial["history"],initial["start"]
        scores={r["work"]:residual(r) for r in diagnostics if r["history"]==h}
        assert set(scores)==set(work)
        supported=[w for w in work if calibrated[w] is not None and scores[w]<=calibrated[w]]
        old=initial["decisions"]["standard"]
        new=service_choice(supported,"standard",4,lambda w,t:costs[w,i,t],cfg["material_person_s"])
        delta=results[h,i,new["action"]]["burden"]-results[h,i,old["action"]]["burden"]
        rows.append(dict(history=h,start=i,retained=supported,direct_before=old["status"]=="direct",
                         direct_after=new["status"]=="direct",action_changed=new["action"]!=old["action"],delta=delta))
    groups=[{key:r[key] for key in ("direct_before","direct_after","retained")} for r in rows if r["start"]==1]
    assert len(groups)==4 and all(all(r[key]==s[key] for key in groups[0]) for r,s in zip(rows[::2],rows[1::2],strict=True))
    unchanged(out/"original_panel_secondary.json",dict(histories=len(groups),direct_before=sum(r["direct_before"] for r in groups),
              direct_after=sum(r["direct_after"] for r in groups),changes=sum(r["action_changed"] for r in rows),
              delta=mean(r["delta"] for r in rows),rows=rows,code=sha(Path(__file__)),calibration_sha=sha(out/"calibration_seal.json")))
