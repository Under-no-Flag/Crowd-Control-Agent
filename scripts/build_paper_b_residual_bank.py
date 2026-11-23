"""Build paired, repeatable MassMotion work and confirmation libraries for the anonymous two-zone model."""
import argparse
import csv
import json
import os
import shutil
import sqlite3
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from check_paper_b_baseline_t07 import sha
from experiment_paper_b_baselines import load
from paper_b_pilot import ROOT, CONSOLE, dump
from probe_paper_b_history_transfer import features
from run_paper_b_advance_commitments import native, sources


SPEC = ROOT / "config/paper_b_residual_bank.json"
DEFAULT_OUT = ROOT / "artifacts/paper_b_baselines/residual_bank_20261123_v1"


def plans(out):
    spec = load(SPEC)
    source = ROOT / spec["template"]
    if sha(source) != load(source.parent.parent/"decisions_seal.json")["work"][source.name]:
        raise RuntimeError("The original work-template fingerprint has changed")
    template = load(source)
    base = load(Path(template["path"]) / "effective_config.json")
    worlds = {w: {"rates": rates, "dwell_s": base["remaining_dwell_s"][w]}
              for w, rates in base["world_requests_per_s"].items()}
    if worlds.keys() & spec["supplement"].keys():
        raise ValueError("Supplement collides with an existing scenario")
    worlds.update(spec["supplement"])
    batch_root = Path(spec["database_root"]) / out.name
    batches = []
    for role in ("search", "confirmation"):
        for index, seed in enumerate(spec[f"{role}_order_seeds"]):
            original = role == "search" and index == 0
            names = list(spec["supplement"] if original else worlds)
            config = dict(base, postcutoff_order_seed=seed,
                          world_requests_per_s={w: worlds[w]["rates"] for w in names},
                          remaining_dwell_s={w: worlds[w]["dwell_s"] for w in names})
            batches.append((role, index, batch_root / f"{role}_{index}", config))
    return spec, template, base, worlds, batches


def seal(out):
    spec, template, base, worlds, batches = plans(out)
    seeds = [c["postcutoff_order_seed"] for _,_,_,c in batches]
    if len(set(seeds)) != len(seeds) or seeds[0] != base["postcutoff_order_seed"]:
        raise ValueError("Search and confirmation orders must be distinct")
    assert list(base["admission_capacity_per_s"]) == spec["actions"]
    original = Path(template["path"])
    common = dict(base, world_requests_per_s={w: v["rates"] for w,v in worlds.items()},
                  remaining_dwell_s={w: v["dwell_s"] for w,v in worlds.items()})
    record = dict(worlds=worlds, actions=spec["actions"], physical_config=common,
                  predecision_history_sha256=template["public"], source_config=str(original/"effective_config.json"),
                  public_features=features(original/"public_positions.csv.gz"), issue_s=base["cutoff_s"],
                  available_at_s=base["cutoff_s"], search_seeds=spec["search_order_seeds"],
                  confirmation_seeds=spec["confirmation_order_seeds"], native_sources=sources(),
                  registration_sha256=sha(SPEC), template_sha256=sha(ROOT/spec["template"]),
                  original_sha256=sha(original/"effective_config.json"))
    assert record["public_features"] == template["features"]
    if (out/"design.json").exists():
        public = load(out/"public.json")
        if (load(out/"design.json") != record or load(out/"registration.json") != spec or
                sha(out/public["file"]) != public["sha256"] or public["history_sha256"] != template["public"]):
            raise RuntimeError("Frozen registration or simulation inputs have changed")
        return
    out.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(original/"public_positions.csv.gz", out/"public_positions.csv.gz")
    dump(out/"registration.json", spec)
    dump(out/"public.json", {"issue_s": base["cutoff_s"], "available_at_s": base["cutoff_s"],
                            "features": template["features"], "history_sha256": template["public"],
                            "file": "public_positions.csv.gz", "sha256": sha(out/"public_positions.csv.gz")})
    dump(out/"design.json", record)


def publish(path, data):
    """Install a complete JSON seal and refuse to replace different prior evidence."""
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf8", prefix=path.name, suffix=".partial",
                                     dir=path.parent, delete=False) as output:
        json.dump(data,output,ensure_ascii=False,indent=2)
        temp = Path(output.name)
    try:
        try:
            os.link(temp,path)
        except FileExistsError:
            if load(path) != data:
                raise RuntimeError(f"Sealed output changed at {path}")
    finally:
        temp.unlink(missing_ok=True)


def simulate(out):
    import msvcrt  # MassMotionConsole runs on Windows; the OS releases this lock after interruption.

    spec, template, _, _, batches = plans(out)
    def calculate(batch):
        role, index, folder, config = batch
        folder.parent.mkdir(parents=True, exist_ok=True)
        if folder.exists() and not (folder/"summary.json").exists():
            # Only retry an interrupted batch from its frozen, verified input. Retain prior evidence.
            if load(folder/"effective_config.json") != config:
                raise RuntimeError(f"Configuration conflict at {folder}")
            from datetime import datetime, timezone
            suffix = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%f")
            root = (Path(spec["database_root"]) / out.name).resolve()
            preserved = folder.with_name(f"{folder.name}.incomplete.{suffix}").resolve()
            if folder.resolve().parent != root or preserved.parent != root:
                raise ValueError(f"Refusing to move a native batch outside {root}")
            folder.rename(preserved)
        print(f"start {role} replicate {index}", flush=True)
        if native(folder, config) != template["public"]:
            raise ValueError(f"Observed history changed: {folder}")
        print(f"verified {role} replicate {index}", flush=True)
    with (out/"simulation.lock").open("a+b") as lockfile:
        lockfile.seek(0)
        try:
            msvcrt.locking(lockfile.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError as error:
            raise RuntimeError("A native simulation batch already holds this library lock") from error
        with ThreadPoolExecutor(max_workers=spec["parallel_batches"]) as workers:
            list(workers.map(calculate, batches))


def measure(folder, config, role, index, template, archived):
    config_path = folder / "effective_config.json"
    if load(config_path) != config:
        raise ValueError(f"Configuration mismatch at {config_path}")
    reopened = load(folder / "replay_verification.json")
    summary = load(folder / "summary.json")
    assert reopened["success"] and len(summary) == len(reopened["branches"])
    replay_index = {r["replay"]: r for r in reopened["branches"]}
    manifest = load(folder / "manifest.json")
    if manifest["version_output"] != "11.0.12.0":
        raise ValueError("Unexpected MassMotion version")
    for name, digest in manifest["frozen_sha256"].items():
        assert sha(folder / name) == digest
    output = []
    for row in summary:
        world, action = row["world"], row["measure"]
        directory = folder / world / action
        replay = replay_index[row["replay"]]
        assert replay["connected"] and replay["public_archive_sha256"] == template["public"]
        assert row["success"] and row["min_active"] > 5000
        assert load(directory / "native.json")["full_history_sha256"] == row["full_history_sha256"]
        with (directory / "frames.csv").open(newline="") as stream:
            frames = [{k:int(v) for k,v in f.items()} for f in csv.DictReader(stream)]
        cutoff, end = config["cutoff_s"], config["cutoff_s"] + config["evaluation_s"]
        assert [f["second"] for f in frames] == list(range(cutoff, end + 1))
        assert min(f["active"] for f in frames) > 5000
        post = frames[1:]
        peaks = [max(f[f"q_{side}"] for f in post) for side in ("a","b")]
        allowed = config["admission_capacity_per_s"][action]
        assert all([f["service_limit_a"], f["service_limit_b"]] == allowed for f in post)
        pending_series = [f["requests_a"] + f["requests_b"] - f["completed_a"] - f["completed_b"] for f in post]
        assert all(value == sum(f[k] for k in ("q_a","q_b","approaching","walking"))
                   for value,f in zip(pending_series,post))
        assert max(peaks) == row["peak_queue"]
        db_path = directory / "result.mmdb"
        # The native branch runner already performs SQLite quick_check. Independently inspect
        # all archived population frames, including the predecision history, on reopen.
        with sqlite3.connect(db_path.resolve().as_uri()+"?mode=ro",uri=True) as db:
            n, first, last, db_minimum = db.execute(
                "SELECT count(*), min(FrameNumber), max(FrameNumber), min(PopulationCount) FROM Population"
            ).fetchone()
        assert (n, first, last) == (end, 0, end-1) and db_minimum > 5000
        branch_digest = sha(directory/"frames.csv")
        if archived and branch_digest != template["cells"][world][action]:
            raise ValueError(f"Archived frame hash changed at {directory}")
        proc = load(directory/"process.json")
        assert proc["exit_code"] == 0
        output.append(dict(world=world, world_key=world, action=action, role=role, replicate=index,
                           order_seed=config["postcutoff_order_seed"], history_seed=config["seed"],
                           J=sum(pending_series), peaks=peaks,
                           g=[p-config["queue_limit_per_direction_people"] for p in peaks],
                           minimum_population=min(row["min_active"], db_minimum), db_minimum=db_minimum,
                           history_sha256=replay["public_archive_sha256"], full_history_sha256=row["full_history_sha256"],
                           pending_at_end=pending_series[-1], terminal_queue=[post[-1]["q_a"],post[-1]["q_b"]],
                           peak_cell=max(f["reception_cell_peak"] for f in post),
                           config_path=str(config_path), frames=str(directory/"frames.csv"),
                           frames_sha256=branch_digest, database=str(db_path), database_sha256=sha(db_path),
                           elapsed_s=proc["elapsed_s"], reused=archived))
    return output


def batch_inputs(out, role):
    _, template, base, _, batches = plans(out)
    if role == "search":
        yield Path(template["path"]), base, role, 0, template, True
    for batch_role, index, path, config in batches:
        if role == batch_role:
            yield path, config, role, index, template, False


def audited_rows(out, batch):
    folder, cfg, role, index, _, archived = batch
    tag = "archived" if archived else f"{role}_{index}"
    cached = out/"checks"/(tag+".json")
    cached.parent.mkdir(exist_ok=True)
    fingerprint = {n:sha(folder/n) for n in ("manifest.json","summary.json","replay_verification.json","effective_config.json")}
    for world in cfg["world_requests_per_s"]:
        for action in cfg["admission_capacity_per_s"]:
            branch = folder / world / action
            db = (branch/"result.mmdb").stat()
            fingerprint[f"{world}/{action}"] = [db.st_size,db.st_mtime_ns,sha(branch/"frames.csv"),
                                              sha(branch/"process.json"),sha(branch/"native.json")]
    if cached.exists():
        saved = load(cached)
        if saved["fingerprint"] != fingerprint:
            raise RuntimeError(f"Archived native batch has changed: {folder}")
        return saved["rows"]
    rows = measure(*batch)
    if archived:
        original = ROOT / "artifacts/paper_b_baselines/t10_coverage_20261119_v1"
        inventory = original/"inventory.json"
        assert sha(inventory) == load(original/"audit.json")["outputs"]["inventory"]
        known = {r["database"]:r["sha256"] for r in load(inventory) if r["series"] == "existing_work"}
        assert all(known[r["database"]] == r["database_sha256"] for r in rows)
    publish(cached,{"fingerprint":fingerprint,"rows":rows})
    print(f"Verified {tag}: {len(rows)} native databases",flush=True)
    return rows


def collect(out, role):
    spec, _, _, worlds, _ = plans(out)
    rows = []
    for batch in batch_inputs(out,role):
        rows.extend(audited_rows(out,batch))
    expected = {(w,a,i) for w in worlds for a in spec["actions"]
                for i in range(len(spec[f"{role}_order_seeds"]))}
    assert len(rows) == len(expected) and {(r["world"],r["action"],r["replicate"]) for r in rows} == expected
    assert len({r["full_history_sha256"] for r in rows}) == 1
    data = dict(design_sha256=sha(out/"design.json"), role=role, actions=spec["actions"],
                rows=sorted(rows, key=lambda r:(r["replicate"],r["world"],r["action"])))
    output = out / f"{role}.json"
    publish(output,data)
    print(f"Sealed {role}: {len(rows)} paired-action cells", flush=True)


def finish(out):
    for role in ("search", "confirmation"):
        collect(out,role)
    search, confirm = (load(out/f"{role}.json")["rows"] for role in ("search","confirmation"))
    rows = search + confirm
    assert not ({r["order_seed"] for r in search} & {r["order_seed"] for r in confirm})
    assert len({r["full_history_sha256"] for r in rows}) == 1
    audit = dict(hashes={name:sha(out/name) for name in ("design.json","public.json","search.json","confirmation.json")},
                 builder_sha256=sha(Path(__file__)), library=sum(r["reused"] for r in rows),
                 new_native=sum(not r["reused"] for r in rows), minimum_population=min(r["minimum_population"] for r in rows),
                 duration_s=load(out/"design.json")["physical_config"]["evaluation_s"],
                 independent_histories=1, source_metadata="MassMotion 11.0.12.0; frames plus replay and database readback")
    payload = {"rows":rows,"audit":audit}
    publish(out/"bank.json",payload)
    publish(out/"audit.json",audit)
    print(audit,flush=True)


def watch(out):
    for role in ("search","confirmation"):
        waiting = list(batch_inputs(out,role))
        while waiting:
            completed = [b for b in waiting if (b[0]/"replay_verification.json").is_file()]
            for b in completed:
                audited_rows(out,b)
                waiting.remove(b)
            if waiting:
                time.sleep(10)
        collect(out,role)
    finish(out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=["prepare", "simulate", "search", "confirmation", "collect", "watch"])
    parser.add_argument("out", type=Path, default=DEFAULT_OUT, nargs="?")
    args = parser.parse_args()
    seal(args.out.resolve())
    if args.phase == "simulate":
        simulate(args.out.resolve())
    elif args.phase == "collect":
        finish(args.out.resolve())
    elif args.phase == "watch":
        watch(args.out.resolve())
    elif args.phase in ("search","confirmation"):
        collect(args.out.resolve(),args.phase)
