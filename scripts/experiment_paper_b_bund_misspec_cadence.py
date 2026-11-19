"""Cross a fixed set of candidate mechanisms with publication cadence before unsealing action outcomes."""
import argparse
from collections import Counter
from pathlib import Path

from check_paper_b_baseline_t07 import sha
from experiment_paper_b_baselines import load
from experiment_paper_b_bund_o3_transfer import summarize
from experiment_paper_b_camera_cadence import field_schedule
from paper_b_pilot import ROOT,dump


def observations(packet):
    count=Counter()
    for r in packet["records"]:
        assert r["observed_at"]<=r["available_at"]<=packet["issue_time"]
        count[r["camera_id"],r["observed_at"]-packet["issue_time"]]+=1
    return count


def masked_mean(data,camera,times):
    values=[data.get((camera,t)) for t in times]
    measured=[v for v in values if v is not None]
    return tuple(v is not None for v in values),sum(measured)/len(measured) if measured else None


def compare(src,obs,widths,cameras,times):
    tested=outside=mismatch=0
    for camera in cameras:
        mask,a=masked_mean(src,camera,times)
        target_mask,b=masked_mean(obs,camera,times)
        if mask!=target_mask or (a is not None and widths[camera] is None):
            mismatch+=1
        elif a is not None:
            tested+=1
            outside+=int(abs(a-b)>widths[camera])
    return dict(accepted=tested>0 and outside+mismatch==0,observed=tested,outside=outside,mask_mismatch=mismatch)


def freeze(out):
    dest=out/"misspec_cadence"
    dest.mkdir(exist_ok=False)
    cfg=load(ROOT/"config/paper_b_bund_misspec_cadence.json")
    dump(dest/"registration.json",cfg)
    parent=load(out/"registration.json")
    panel=ROOT/parent["source_panel"]
    main=load(panel/"registration.json")
    gate=load(out/"gate_registration.json")
    field=load(ROOT/cfg["field_config"])["field_sampling"]
    schedules={"full_count_60s":list(range(-59,1))}
    for day in field["days"]:
        schedules["field_"+day]=[t for t,_ in field_schedule(ROOT/field["source"],day,field["series"],59)]
    assert set(schedules)==set(cfg["observation_modes"])
    scores=load(panel/"service_pairs.json")
    sources={}
    for h in parent["sources"]:
        bundle=load(ROOT/main["archive"]/h/"reference/two_way/observation_bundle.json")
        stats=summarize(bundle,gate["block_s"],gate["blocks"])
        widths={}
        for camera,blocks in stats.items():
            values=[v[0] for v in blocks]
            widths[camera]=max(gate["minimum_width"][0],*(abs(v-u) for u,v in zip(values,values[1:]))) if all(v is not None for v in values) else None
        costs={r["action"]:r["delta_pending_person_s"] for r in scores if r["history"]==h and r["horizon_s"]==main["horizon_s"]}
        sources[h]=observations(bundle),widths,costs
    results=[]
    for h in parent["histories"]:
        name=h["id"]
        bundle=load(out/name/"reference/two_way/observation_bundle.json")
        obs=observations(bundle)
        for mode,times in schedules.items():
            validations={k:compare(data,obs,width,bundle["camera_ids"],times) for k,(data,width,_) in sources.items()}
            for library,members in cfg["source_sets"].items():
                accepted=[s for s in members if validations[s]["accepted"]]
                action=None
                if accepted:
                    costs=[sources[s][2] for s in accepted]
                    action=min(main["controls"],key=lambda a:max(c[a]-min(c.values()) for c in costs))
                    if -max(c[action] for c in costs)<=main["material_service_difference_person_s"]:
                        action=main["controls"][0]
                results.append(dict(history=name,mode=mode,observed_seconds=len(times),library=library,
                                    checks={s:validations[s] for s in members},accepted=accepted,action=action))
    dump(dest/"predictions.json",results)
    dump(dest/"seal.json",dict(predictions=sha(dest/"predictions.json"),config=sha(dest/"registration.json"),
                              code=sha(Path(__file__)),work=sha(panel/"service_pairs.json")))


def evaluate(out):
    dest=out/"misspec_cadence"
    cfg=load(dest/"registration.json")
    parent=load(out/"registration.json")
    source=ROOT/parent["source_panel"]
    main=load(source/"registration.json")
    frozen=load(dest/"seal.json")
    assert frozen==dict(predictions=sha(dest/"predictions.json"),config=sha(dest/"registration.json"),
                        code=sha(Path(__file__)),work=sha(source/"service_pairs.json"))
    archive=load(out/"independent_archive_score.json")
    rows=[]
    for r in load(dest/"predictions.json"):
        truth=cfg["reference_family"][r["history"]]
        costs={a:v["burden"] for a,v in archive[r["history"]].items()}
        action=r["action"] or main["controls"][0]
        delta=costs[action]-costs[main["controls"][0]]
        rows.append(dict(**r,truth_in_library=truth in cfg["source_sets"][r["library"]],
                         true_family_retained=truth in r["accepted"],other_families_retained=sum(s!=truth for s in r["accepted"]),
                         direct=r["action"] is not None,delta_service=delta,service_regret=costs[action]-min(costs.values())))
    dump(dest/"scores.json",rows)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("phase",choices=["freeze","evaluate"])
    p.add_argument("output",type=Path)
    a=p.parse_args()
    (freeze if a.phase=="freeze" else evaluate)(a.output.resolve())
