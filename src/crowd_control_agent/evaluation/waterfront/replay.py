"""Post-run qualification for Bund v2.041. Never exports a formal benchmark label."""
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
import csv
import os
from pathlib import Path
from ...provenance import freeze, digest, sha
from .audit import verify, roll, require

CHANNELS = ("4","5","6","7","8","9","N","S")


def evaluate(out, jobs, plan):
    from ...experiments.waterfront.runner import PRODUCTS
    phase = plan["preset"]["stage"]

    def inspect(key):
        path, job = out/key, jobs[key]
        summary, passages, raw = verify(path,job,PRODUCTS)
        summary["clean"] = not (summary["failed"] or summary["outside"] or summary["alive"]
                                or any(summary["anomalies"].values()))
        summary["flows"] = {ch:roll(passages,5,job["duration"],ch) for ch in CHANNELS}
        if phase == "corners":
            from .measures import measure
            summary.update(measure(path, job, passages, raw))
        if key == "checks/open":
            require(len(passages)==len(job["rows"]) and all(job["rows"][i]["group"]=="check"+ch
                    and d==i%2 for i,ch,d,_,_ in passages), "Low-load traversal failed")
        return summary, passages

    with ThreadPoolExecutor(max_workers=4 if os.name!="nt" else 2) as pool:
        outputs = dict(zip(jobs,pool.map(inspect,jobs)))
    results = {k:s for k,(s,p) in outputs.items()}
    report = dict(plan_sha256=digest(plan), branches=results, track=plan["summary"]["track"],
                  formal_benchmark_allowed=False,included_in_main_denominator=False)
    status = dict(clean=sum(r["clean"] for r in results.values()),count=len(jobs))
    if phase == "service":
        # Independently obtained maximum completed 60 s discharge per link.
        # Reject a censored or failed trial before pooling opposite directions.
        caps = {}
        for ch in CHANNELS:
            trials = [results[f"ref{ch}{side}/open"] for side in "ab"]
            values = [v["flows"][ch]["peak"] for v in trials if v["clean"]]
            caps[ch] = max(values,default=None)
        status.update(reference_60s=caps, excluded={k:v["anomalies"] for k,v in results.items() if not v["clean"]})
    elif phase == "validation":
        prefixes = {v["prefix_sha256"] for k,v in results.items() if k.startswith("w")}
        status.update(common_prefix=len(prefixes)==1, traversals=len(outputs["checks/open"][1]))
        require(status["common_prefix"] and status["clean"]==status["count"],"Low-load validation")
    elif phase == "corners":
        from .measures import compare
        panel = compare(out, jobs, outputs, plan)
        report.update(panel)
        status.update(panel["summary"])
    report["status"] = status
    freeze(out/"results.json",report)
    return {**status,"result_sha256":sha(out/"results.json")}
