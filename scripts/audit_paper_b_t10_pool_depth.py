"""Resolve the actual native pool size on the first legacy miss and hit, without choosing by outcomes."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
from datetime import datetime, timezone
import msvcrt
from pathlib import Path
import sqlite3

import numpy as np

from paper_b_observation_pool import ConsistencySet, HallHistory
from run_paper_b_advance_commitments import native
from run_paper_b_t10_observation_pool import PRESET, ROOT, load, read_camera, sha, verify_pools, write
from score_paper_b_t10_observation_pool import heldout


def audit(phase, workers):
    spec = load(PRESET)
    out = ROOT/spec["output"]
    events = verify_pools(out)
    selected = [next(n for n in sorted(events) if bool(events[n]["legacy_box"]["worlds"])==hit) for hit in (False,True)]
    folder = out/"depth"
    raw = Path(spec["native_output"])/"depth"
    bank = load(ROOT/spec["work_bank"]/"design.json")
    protocol = dict(pool_seal=sha(out/"pool_seal.json"), source=sha(Path(__file__)), selected=selected, arm=3,
        size=spec["pool_size"], ordinals="all in the frozen order", reuse_primary=spec["native_ordinals"],
        selection="First event by public ID in each legacy-box membership stratum, before opening the depth outcomes.",
        conditions="Use the same incumbent, actual integer schedules and seed formula as the 36-event primary audit. Test the native camera residual both in the frozen effective NROY ellipsoid and original per-feature widths. Count unique identities and binned terminal states among accepted executions.")
    registration = folder/"registration.json"
    if registration.is_file():
        registered_source = load(registration)["source"]
        if registered_source != protocol["source"]:
            # An existing audit may authorize an exact scorer revision against its archived source and signed results.
            revision = load(folder/"scorer_revision.json")
            if (revision["original_source"] != registered_source or revision["current_source"] != protocol["source"]
                    or sha(folder/"registered_runner.py") != registered_source
                    or sha(folder/"scores.json") != revision["original_scores"]):
                raise ValueError("Unregistered change to the native depth audit")
            protocol["source"] = registered_source
    write(registration, protocol)
    base = bank["physical_config"]
    def run(job):
        n,i = job
        w = events[n]["online"]["3"]["worlds"][i]
        seed = spec["native_seed_start"]+100*int(n[1:])+i
        cfg = dict(base, seed=seed, postcutoff_order_seed=seed+100000, history_requests_per_side_s=0,
                   history_rates_per_side=w["history_rates"],world_requests_per_s={"sample":w["intent_rates"]},
                   remaining_dwell_s={"sample":w["dwell_s"]},admission_capacity_per_s={"baseline":base["admission_capacity_per_s"]["baseline"]})
        dest = raw/n/str(i)
        receipt = folder/"receipts"/n/f"{i}.json"
        if dest.exists() and not (dest/"summary.json").exists():
            relative = dest.resolve().relative_to(raw.resolve())
            if receipt.exists() or relative.parts != (n,str(i)):
                raise ValueError("Incomplete signed or unexpected depth branch")
            backup = raw/"interrupted"/datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")/relative
            backup.parent.mkdir(parents=True)
            dest.rename(backup)
        history = native(dest,cfg)
        _,y,digest = read_camera(dest/"public_positions.csv.gz",base["cutoff_s"])
        db = dest/"sample/baseline/result.mmdb"
        summary = load(dest/"summary.json")[0]
        with sqlite3.connect(db.resolve().as_uri()+"?mode=ro",uri=True) as conn:
            minimum,count = conn.execute("select min(PopulationCount),count(*) from Population").fetchone()
        if (history!=digest or not summary["success"] or min(summary["min_active"],minimum)<=5000
                or count!=base["cutoff_s"]+base["evaluation_s"] or db.stat().st_mtime_ns<=(folder/"registration.json").stat().st_mtime_ns):
            raise ValueError("Invalid native depth run")
        write(receipt, dict(native_config=sha(dest/"effective_config.json"),history_digest=w["history_digest"],
                            camera_sha256=history,public=y,database=str(db),database_sha256=sha(db),minimum_population=minimum))
        print("Verified depth",n,i,flush=True)
    jobs = [(n,i) for n in selected for i in range(len(events[n]["online"]["3"]["worlds"])) if i not in spec["native_ordinals"]]
    with (folder/"depth.lock").open("a+b") as lock:
        lock.seek(0)
        msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        if phase=="run":
            with ThreadPoolExecutor(max_workers=workers) as pool:
                list(pool.map(run,jobs))
            return
        primary = load(out/"native_seal.json")
        if primary["pool_seal"]!=protocol["pool_seal"]:
            raise ValueError("Mismatched primary native registration")
        cal = load(out/"calibration.json")
        hall = HallHistory(base,spec)
        hall.set_operator(cal["beta"])
        model = ConsistencySet(hall,cal["covariance"]["total"],3,spec)
        widths = np.asarray(load(ROOT/spec["legacy_calibration"])["widths"])
        public_raw = Path(load(ROOT/spec["panel"]/"seal.json")["root"])
        report = {}
        details = {}
        for n in selected:
            e = events[n]
            packet = e["public"]
            arm = e["online"]["3"]
            truth = heldout(public_raw,n,packet,bank)
            rows = []
            for i,w in enumerate(arm["worlds"]):
                path = folder/"receipts"/n/f"{i}.json"
                if i in spec["native_ordinals"]:
                    path = out/"native_receipts"/n/f"{i}.json"
                    if primary["files"][path.relative_to(out).as_posix()]!=sha(path):
                        raise ValueError("Primary receipt changed")
                r = load(path)
                db = Path(r["database"])
                if sha(db)!=r["database_sha256"] or r["history_digest"]!=w["history_digest"]:
                    raise ValueError("Depth sample or native database changed")
                with (db.parent/"frames.csv").open(newline="") as stream:
                    at = {k:int(v) for k,v in next(csv.DictReader(stream)).items()}
                if at["second"]!=packet["origin"] or at["requests_a"]!=sum(w["history_rates"]):
                    raise ValueError("Native predecision state differs from sampled schedule")
                blind = at["active"]-r["public"][3]
                d = model.distance(r["public"],packet["values"])
                box = float(np.max(np.abs(np.array(r["public"][:3])-packet["values"][:3])/widths))
                rows.append(dict(ordinal=i,receipt=sha(path),history=r["camera_sha256"],database=r["database_sha256"],
                    nroy=d<=arm["lambda_effective"]*model.tau+1e-8, box=box<=1, distance=d, box_distance=box,
                    terminal_bin=[round(at["requests_a"]/10),round(at["approaching"]/10),round(blind/10),at["q_a"],at["q_b"]],
                    blind=blind,minimum=r["minimum_population"]))
            admitted = [v for v in rows if v["nroy"]]
            report[n]=dict(legacy=len(e["legacy_box"]["worlds"]),total=len(rows),passed=len(admitted),old_box=sum(v["box"] for v in rows),
                passed_both=sum(v["box"] for v in admitted),unique_histories=len({v["history"] for v in admitted}),
                unique_terminal_bins=len({tuple(v["terminal_bin"]) for v in admitted}),
                native_blind_range=[min(v["blind"] for v in admitted),max(v["blind"] for v in admitted)] if admitted else None,
                reference_blind=truth["blind"],minimum_population=min(v["minimum"] for v in rows))
            details[n]=rows
        write(folder/"scores.json",dict(registration=sha(folder/"registration.json"),primary_native_seal=sha(out/"native_seal.json"),
              summary=report,details=details))
        print(report,flush=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase",choices=["run","score"])
    parser.add_argument("--workers",type=int,default=4)
    args=parser.parse_args()
    audit(args.phase,args.workers)
