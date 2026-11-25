"""Recount the archived B5 release, outstanding transfers and post-service queues."""
import csv
from collections import Counter
from pathlib import Path

from crowd_control_agent.provenance import read, sha


def legacy_scores(workspace):
    spec = read(workspace/"config/paper_b_b5_conservation_retest.json")
    receipts = workspace/spec["output"]/"receipts/evaluation/bund"
    native = Path(spec["native_root"])/"bund"
    scores = []
    for receipt in sorted(receipts.glob("*/*/*/*.json")):
        history, order, world, _ = receipt.relative_to(receipts).parts
        folder = native/history/order/world/"reference"/receipt.stem
        cfg = read(folder.parents[1]/"effective_config.json")
        cut, end = cfg["cutoff_s"], cfg["cutoff_s"]+spec["bund"]["horizon_s"]
        hashes = read(receipt)["outputs"]
        if any(sha(folder/k) != hashes[k] for k in ("b5_events.csv","b5_gates.csv","frames.csv")):
            raise ValueError("Changed legacy evidence in "+str(folder))
        requests, starts = {}, {}
        with (folder/"b5_events.csv").open(newline="") as stream:
            for r in csv.DictReader(stream):
                if r["kind"] in ("request", "start"):
                    (requests if r["kind"] == "request" else starts)[r["agent"]] = int(r["second"])
        deferred = [min(end, starts.get(a, end))-max(cut, t) for a,t in requests.items()
                    if cut <= t < end and starts.get(a, end) > t]
        with (folder/"b5_gates.csv").open(newline="") as stream:
            q = sum(int(r["queue"]) for r in csv.DictReader(stream) if cut <= int(r["second"]) < end)
        with (folder/"frames.csv").open(newline="") as stream:
            outstanding = sum(int(r["unfinished_first_trips"]) for r in csv.DictReader(stream)
                              if cut < int(r["second"]) <= end)
        scores.append(dict(history=history, order=order, world=world, control=receipt.stem,
                           peak_starts=max(Counter(t for t in starts.values() if cut <= t < end).values()),
                           deferred=len(deferred), pre_start_person_s=sum(deferred),
                           outstanding_person_s=outstanding, logged_queue_person_s=q))
    if len(scores) != 20:
        raise ValueError("Missing legacy evaluation branches")
    return scores
