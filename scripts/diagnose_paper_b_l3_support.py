"""Decompose O3 library exclusions without refitting a tolerance or naming sensor locations."""
from collections import Counter
from pathlib import Path

from experiment_paper_b_bund_o3_transfer import gate,summarize
from run_paper_b_bund_direction import load,sha
from run_paper_b_l3_shared_service import paths,unchanged
from score_paper_b_l3_shared_service import verify_fixed,work_inputs


def components(a,b,gates):
    joint = Counter()
    for cam in a:
        for i,floor in enumerate(gates["minimum_width"]):
            old = [v[i] for v in a[cam]]
            val = b[cam][-1][i]
            typ = ("count","speed")[i]
            if all(v is None for v in old) and val is None:
                joint["unobserved_"+typ] += 1
            elif any(v is None for v in old) or val is None:
                joint["mismatch_"+typ] += 1
            else:
                width = max(floor,*(abs(x-y) for x,y in zip(old,old[1:])))
                outside = abs(val-old[-1]) > width
                joint[("outside_" if outside else "inside_")+typ] += 1
    result = gate(a,b,gates)
    assert sum(joint["outside_"+t] for t in ("count","speed")) == result["outside_width"]
    assert sum(joint["mismatch_"+t] for t in ("count","speed")) == result["mask_mismatch"]
    return dict(cells=dict(joint),**result)


if __name__ == "__main__":
    cfg,out,native = paths()
    verify_fixed()
    train,_,gates = work_inputs(cfg)
    entries = []
    for item in cfg["histories"]:
        h = item["id"]
        packet = native/"public"/h/"reference/two_way/observation_bundle.json"
        features = summarize(load(packet),gates["block_s"],gates["blocks"])
        for w,source in train.items():
            entries.append(dict(history=h,template=item["template"],work=w,**components(source,features,gates)))
    fixed = load(out/"fixed.json")
    for row in fixed:
        assert row["eligible"] == sorted(r["work"] for r in entries if r["history"]==row["history"] and r["accepted"])
    unchanged(out/"support_diagnosis.json",dict(rows=entries,code=sha(Path(__file__)),fixed=sha(out/"fixed.json")))
