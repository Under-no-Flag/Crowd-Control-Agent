"""Linux/Wine throughput measurements isolated from native bank scoring and Windows capacity."""
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import posixpath
import shutil
import socket
import subprocess
import sys
import threading
import time

from ..config.experiment import identifier, positive
from ..provenance import digest, exclusive, read, sha, write


def require(condition, message):
    if not condition:
        raise ValueError(message)


def validate(preset):
    keys = {"id", "benchmark", "bank", "registration_digest", "histories", "member", "order", "timeout_s", "trials"}
    require(set(preset) == keys, "Unexpected throughput preset fields")
    histories = [identifier(h) for h in preset["histories"]]
    require(histories and len(set(histories)) == len(histories), "Expected distinct histories")
    positive(preset["timeout_s"], "timeout_s")
    for key in ("member", "order"):
        require(type(preset[key]) is int and preset[key] >= 0, "Invalid " + key)
    require(preset["trials"], "No trials")
    for trial in preset["trials"]:
        require(set(trial) - {"pin_main", "repeats", "retain_native"} == {"groups", "threads", "workers"},
                "Unexpected trial fields")
        for key in ("groups", "threads", "workers"):
            positive(trial[key], key)
        if "repeats" in trial:
            positive(trial["repeats"], "repeats")
        if "retain_native" in trial:
            require(type(trial["retain_native"]) is bool, "retain_native must be boolean")
        require(type(trial.get("pin_main", False)) is bool and
                (not trial.get("pin_main") or trial["threads"] == 1), "CPU pinning needs single-thread trials")
        require(trial["groups"] <= len(histories) and trial["workers"] <= 6 * trial["groups"],
                "Not enough branches for this trial")


def prepare(root, out, preset):
    from ..experiments import native_dual_track_bank as bank
    source = root / preset["bank"]
    reg = read(source / "registration.json")
    require(digest(reg) == preset["registration_digest"], "Changed bank registration")
    rows = {row["id"]: row for row in reg["track_a"]}
    scene = reg["scene"]
    order, member = preset["order"], preset["member"]
    files = {}
    for name in ("urban_gate1_sdk.py", "urban_gate2_native.py", "urban_gate2_diversion.py",
                 "urban_gate2_fifo.py", "resident_placement_sdk.py"):
        path = "simulation/" + name
        files["code/" + name] = root / "src/crowd_control_agent" / path
        require(sha(files["code/" + name]) == reg["sources"][path], "Changed SDK worker: " + name)
    files["model.mm"] = root / scene["model"]
    files["geometry.json"] = root / scene["geometry"]
    actions = [a["id"] for a in scene["actions"]]
    require(len(set(actions)) == len(actions) == 6, "Expected six actions")
    jobs, local = {}, {}
    for history in preset["histories"]:
        row = rows[history]
        require(row["split"] == "calibration", "Only calibration inputs allowed")
        pool = bank._read_pool(source / "pools" / (history + ".json"), row)
        world = pool["worlds"][member]
        binding = bank._binding(digest(reg), row, order, member, world)
        scores = bank._read_score(bank._score_path(source, row, order, member), binding, actions)
        for action in scene["actions"]:
            arm = identifier(action["id"])
            key = history + "-" + arm
            item = scores["receipts"][arm]
            proc, ref = item["process"], item["receipt"]
            require("dispatch_node" not in proc, "Expected a local reference group")
            local[key] = {k: proc[k] for k in ("started_unix_ns", "finished_unix_ns", "threads")}
            job = bank.urban_native_controls.branch_job(root, out, scene, reg["protocol"], row["history"],
                    {"id": f"w{member}", **world["state"]}, binding["seed"], reg["layout"], action)
            job = bank.resident_placement.prepare_job(job, reg["resident_placement"])
            for field in ("roster_sha256", "resident_plan_sha256", "seed", "history_id", "pilot_id", "fps"):
                require(job[field] == ref[field], "Changed " + field + " for " + key)
            for field in ("model", "geometry", "folder", "source_dir"):
                del job[field]
            jobs[key] = job
    inputs = out / "inputs"
    inputs.mkdir(parents=True)
    for name, src in files.items():
        (inputs / name).parent.mkdir(exist_ok=True)
        shutil.copyfile(src, inputs / name)
    write(inputs / "jobs.json", jobs)
    write(out / "local.json", local)
    manifest = {"preset": preset, "engine": reg["preset"]["engine_sha256"], "jobs": list(jobs),
                "files": {k: sha(inputs / k) for k in [*files, "jobs.json"]}}
    write(inputs / "manifest.json", manifest)
    return {"branches": len(jobs), "inputs": str(inputs), "manifest": digest(manifest)}


def command(args, preset):
    if args.config:
        overlay = read(args.config)
        require(set(overlay) == {"trials"}, "Only trials may be overridden for a throughput run")
        preset = {**preset, **overlay}
    validate(preset)
    require(args.preset == preset["id"] and not any((args.workers is not None,
            args.initializer, args.policy, args.assessment, args.dispatch_config, args.reference,
            args.bank_dir, args.frozen_workspace)), "Only a trials overlay is supported")
    if args.stage == "plan":
        return preset
    require(args.out is not None, "Supply --out for the throughput archive")
    out = args.out.resolve()
    if args.stage == "register":
        return prepare(args.workspace.resolve(), out, preset)
    if args.stage == "run":
        return run(out, preset)
    if args.stage == "evaluate":
        return evaluate(out, preset)
    raise ValueError("Expected plan, register, run or evaluate")


def is_win_drive(value: str) -> bool:
    return (len(value) >= 3 and value[0].isascii() and value[0].isalpha()
            and value[1] == ":" and value[2] in ("\\", "/"))


def _posix_path(path) -> str:
    if sys.platform != "win32" and os.name == "posix":
        return str(Path(path).resolve())
    # Keep Linux mount paths independent of the current Windows drive.
    return posixpath.normpath(Path(path).as_posix())


def _wine_drives() -> list[tuple[str, str]]:
    drives = {}
    for entry in os.environ.get("CROWD_CONTROL_WINE_DRIVES", "").split(";"):
        if not entry.strip():
            continue
        name, _, root = entry.partition("=")
        letter = name.strip().removesuffix(":").strip()
        root = root.strip()
        require(len(letter) == 1 and letter.isascii() and "A" <= letter.upper() <= "Y"
                and root.startswith("/"), f"Invalid CROWD_CONTROL_WINE_DRIVES entry: {entry}")
        letter = letter.upper()
        require(letter not in drives, f"Duplicate Wine drive: {letter}")
        drives[letter] = _posix_path(root)
    return sorted(drives.items(), key=lambda item: len(item[1]), reverse=True)


def win(path) -> str:
    drives = _wine_drives()
    if drives:
        resolved = _posix_path(path)
        for letter, root in drives:
            if resolved == root:
                return f"{letter}:\\"
            prefix = root.rstrip("/") + "/"
            if resolved.startswith(prefix):
                return f"{letter}:\\" + resolved[len(prefix):].replace("/", "\\")
    return "Z:" + str(Path(path).resolve()).replace("/", "\\")


def posix_from_win(value: str) -> Path:
    if is_win_drive(value):
        letter = value[0].upper()
        tail = value[2:].replace("\\", "/")
        if letter == "Z":
            return Path(tail)
        for drive, root in _wine_drives():
            if drive == letter:
                return Path(root) / tail.lstrip("/")
    return Path(value)


def wait_console(process, cpu):
    """Check only our timeout child's main thread. The engine can change its mask at startup."""
    if cpu is None:
        return process.wait(), {}
    children = Path(f"/proc/{process.pid}/task/{process.pid}/children")
    stats = dict(cpu=cpu, samples=0, corrections=0)
    while process.poll() is None:
        try:
            for child in children.read_text().split():
                if not (Path("/proc") / child / "comm").read_text().startswith("MassMotion"):
                    continue
                pid = int(child)
                mask = os.sched_getaffinity(pid)
                stats["samples"] += 1
                if mask != {cpu}:
                    stats.setdefault("previous_mask", sorted(mask))
                    os.sched_setaffinity(pid, {cpu})
                    stats["corrections"] += 1
                stats["last_mask"] = sorted(os.sched_getaffinity(pid))
        except (FileNotFoundError, ProcessLookupError):
            pass  # Child already exited.
        try:
            process.wait(timeout=0.5)
        except subprocess.TimeoutExpired:
            continue
    return process.returncode, stats


TRANSIENT_PRODUCTS = ("people.mmdb", "trajectories.csv.gz", "events.csv", "ledger.csv")


def _host_memory_snapshot():
    """Read Linux /proc/meminfo availability in MiB for multi-wave soak diagnostics."""
    path = Path("/proc/meminfo")
    if not path.is_file():
        return {}
    wanted = {"MemTotal": "mem_total_mb", "MemAvailable": "mem_available_mb", "SwapFree": "swap_free_mb"}
    snapshot = {}
    try:
        for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
            parts = line.split()
            if len(parts) >= 2:
                key = parts[0].rstrip(":")
                if key in wanted:
                    snapshot[wanted[key]] = round(int(parts[1]) / 1024.0, 1)
    except OSError:
        return {}
    return snapshot


def run_branch(inputs, folder, job, threads, timeout, cpu=None, *, retain_native=True, record_key=None):
    folder.mkdir(parents=True)
    path = folder / "gate1_job.json"
    require(len(win(folder / "people.mmdb")) < 185, "Database path too long")
    effective = dict(job, model=win(inputs / "model.mm"), geometry=win(inputs / "geometry.json"),
                     folder=win(folder), source_dir=win(inputs / "code"), simulation_threads=threads)
    write(path, effective)
    cmd = ["timeout", "-k", "10s", str(timeout), os.environ["MM_WINE"], os.environ["MM_CONSOLE"],
           "--project", effective["model"], "--scriptfile", win(inputs / "code/resident_placement_sdk.py"),
           "--threads", str(threads)]
    env = dict(os.environ, CROWD_CONTROL_URBAN_GATE1=win(path))
    if cpu is not None:
        cmd = ["taskset", "-c", str(cpu), *cmd]
    with (folder / "console.log").open("wb") as log:
        start = time.time_ns()
        process = subprocess.Popen(cmd, env=env, stdout=log, stderr=subprocess.STDOUT, cwd=folder)
        code, affinity = wait_console(process, cpu)
        finish = time.time_ns()
    label = folder.name if record_key is None else record_key
    record = dict(key=label, started_unix_ns=start, finished_unix_ns=finish,
                  threads=threads, exit_code=code, pid=process.pid, job_sha256=sha(path), affinity=affinity)
    write(folder / "process.json", record)
    require(code == 0, f"{label}: console exited {code}")
    require(cpu is None or affinity.get("last_mask") == [cpu], "Unverified affinity for " + label)
    receipt = read(folder / "gate1_receipt.json")
    require(receipt.get("success") is True and receipt["sqlite_quick_check"] == "ok" and
            receipt["simulation_threads"] == threads and receipt["max_mass_residual"] == receipt["exit_errors"] == 0
            and receipt["desired_arrivals"] == receipt["born"] == len(job["roster"])
            and receipt["actuation"]["action"] == job["action"]["id"] and
            all(receipt[k] == job[k] for k in ("seed", "history_id", "pilot_id", "roster_sha256", "resident_plan_sha256"))
            and receipt["native_database_sha256"] == sha(folder / "people.mmdb"), "Invalid result: " + label)
    record.update({k: receipt[k] for k in ("born", "departed", "preissue_state_sha256", "public_observation_sha256",
                  "native_database_sha256", "roster_sha256", "seed", "max_mass_residual", "exit_errors")})
    record["receipt_sha256"] = sha(folder / "gate1_receipt.json")
    write(folder / "checked.json", record)
    if not retain_native:
        for artifact in TRANSIENT_PRODUCTS:
            target = folder / artifact
            if target.is_file():
                target.unlink()
    print(label, "ok", round((finish-start)/1e9, 2), flush=True)
    return record


def summary(rows):
    first = min(r["started_unix_ns"] for r in rows)
    last = max(r["finished_unix_ns"] for r in rows)
    seconds = (last-first)/1e9
    durations = [(r["finished_unix_ns"]-r["started_unix_ns"])/1e9 for r in rows]
    require(min(durations) > 0, "Nonpositive elapsed time")
    return dict(branches=len(rows), span_s=seconds, branches_per_hour=3600*len(rows)/seconds,
                mean_branch_s=sum(durations)/len(rows), mean_concurrency=sum(durations)/seconds)


def run(out, preset):
    require(sys.platform == "linux" and os.environ.get("DISPLAY"), "Use Linux with xvfb-run")
    inputs = out / "inputs"
    manifest = read(inputs / "manifest.json")
    require(manifest["preset"] == preset and sha(Path(os.environ["MM_CONSOLE"])) == manifest["engine"],
            "Mismatched preset or engine")
    for name, h in manifest["files"].items():
        require(sha(inputs / name) == h, "Changed input " + name)
    jobs = read(inputs / "jobs.json")
    require(list(jobs) == manifest["jobs"], "Changed branch sequence")
    cpus = sorted(os.sched_getaffinity(0))
    capacity = len(cpus)
    for t in preset["trials"]:
        require(t["workers"] * t["threads"] <= capacity, "Insufficient CPU affinity")
    result = out / "results"
    with exclusive(Path(os.environ["WINEPREFIX"]) / ".throughput"):
        for comm in Path("/proc").glob("[0-9]*/comm"):
            try:
                require(not comm.read_text(errors="replace").lower().startswith("massmotion"),
                        "Another MassMotion process is active")
            except (FileNotFoundError, ProcessLookupError):
                continue
        result.mkdir()
        write(result / "execution.json", dict(manifest=digest(manifest), preset=preset, host=socket.gethostname(),
              capacity=capacity, code=sha(Path(__file__)), python=sys.version, engine=manifest["engine"],
              wine=subprocess.check_output([os.environ["MM_WINE"], "--version"], text=True).strip(),
              prefix=os.environ["WINEPREFIX"], out=str(out), vdi_job=os.getenv("VDI_JOB_ID")))
        for i, trial in enumerate(preset["trials"]):
            folder = result / f"t{i}"
            folder.mkdir()
            keys = manifest["jobs"][:6 * trial["groups"]]
            repeats = trial.get("repeats", 1)
            retain_native = trial.get("retain_native", repeats == 1)
            print("trial", i, trial, flush=True)
            slots = iter(cpus[-trial["workers"]:])
            worker = threading.local()

            def initialize():
                worker.cpu = next(slots) if trial.get("pin_main") else None

            def measure(item):
                rep, key = item
                target = folder / key if repeats == 1 else folder / f"r{rep}" / key
                label = None if repeats == 1 else f"r{rep}/{key}"
                return run_branch(inputs, target, jobs[key], trial["threads"],
                                  preset["timeout_s"], worker.cpu,
                                  retain_native=retain_native, record_key=label)

            start = time.monotonic()
            records = []
            wave_stats = []
            with ThreadPoolExecutor(max_workers=trial["workers"], initializer=initialize) as pool:
                for rep in range(repeats):
                    wave_start = time.monotonic()
                    wave_records = list(pool.map(measure, [(rep, k) for k in keys]))
                    wave_wall = time.monotonic() - wave_start
                    records.extend(wave_records)
                    if repeats > 1:
                        ws = dict(wave=rep, wall_s=wave_wall, **summary(wave_records),
                                  checked_per_hour=len(wave_records)*3600/wave_wall,
                                  memory=_host_memory_snapshot())
                        wave_stats.append(ws)
                        print(f"wave {rep+1}/{repeats}", "bph", round(ws["branches_per_hour"], 1),
                              "mem_avail_mb", ws["memory"].get("mem_available_mb"), flush=True)
            elapsed = time.monotonic() - start
            report = dict(trial=trial, records=records, **summary(records), wall_s=elapsed,
                          checked_per_hour=len(records)*3600/elapsed)
            if repeats > 1:
                report["wave_stats"] = wave_stats
            write(folder / "trial.json", report)
            print("checked/h", report["checked_per_hour"], flush=True)
    return evaluate(out, preset)


def compare_trial(data, trial, keys, local=None):
    """Recompute rates from successful native process intervals, keeping local group boundaries."""
    rows = data["records"]
    repeats = trial.get("repeats", 1)
    expected_keys = keys if repeats == 1 else [f"r{rep}/{k}" for rep in range(repeats) for k in keys]
    require(data["trial"] == trial and len(rows) == 6*trial["groups"]*repeats
            and [r["key"] for r in rows] == expected_keys and len(set(expected_keys)) == len(expected_keys),
            "Incomplete, duplicated or reordered trial")
    require(all(r["threads"] == trial["threads"] and r["exit_code"] == r["exit_errors"]
                == r["max_mass_residual"] == 0 for r in rows), "Invalid native receipt")
    if trial.get("pin_main"):
        masks = [row["affinity"] for row in rows]
        require(all(a["samples"] > 0 and a["last_mask"] == [a["cpu"]] for a in masks),
                "Unverified CPU assignment")
        for i, row in enumerate(rows):
            for prev in rows[:i]:
                if row["affinity"]["cpu"] == prev["affinity"]["cpu"]:
                    require(row["started_unix_ns"] >= prev["finished_unix_ns"]
                            or prev["started_unix_ns"] >= row["finished_unix_ns"], "Overlapping CPU assignment")
    stats = summary(rows)
    require(data["wall_s"] > 0 and all(data[k] == v for k, v in stats.items()),
            "Inconsistent native timing")
    groups = [rows[i:i+6] for i in range(0, len(rows), 6)]
    paired = sum(len({(r["seed"], r["roster_sha256"], r["preissue_state_sha256"],
                      r["public_observation_sha256"]) for r in group}) == 1 for group in groups)
    stats.update(trial=trial, paired_prefix_groups=paired, wall_s=data["wall_s"],
                 checked_per_hour=len(rows)*3600/data["wall_s"])
    if repeats > 1 and "wave_stats" in data:
        ws = data["wave_stats"]
        require(len(ws) == repeats, "Incomplete soak wave statistics")
        bphs = [w["branches_per_hour"] for w in ws]
        mems = [w["memory"]["mem_available_mb"] for w in ws if "mem_available_mb" in w.get("memory", {})]
        stats["soak_stability"] = {
            "waves": repeats,
            "first_wave_bph": bphs[0],
            "last_wave_bph": bphs[-1],
            "min_wave_bph": min(bphs),
            "max_wave_bph": max(bphs),
            "tail_to_head_ratio": bphs[-1] / bphs[0] if bphs[0] > 0 else 0.0,
            "min_mem_available_mb": min(mems) if mems else None,
        }
    if local is not None:
        base_key = (lambda k: k.split("/", 1)[-1]) if repeats > 1 else (lambda k: k)
        require(all(local[k]["threads"] == 8 for k in keys), "Unexpected reference thread count")
        total = sum(summary([local[base_key(row["key"])] for row in group])["span_s"] for group in groups)
        stats.update(local_group_seconds=total, local_group_rate=3600*len(rows)/total,
                     rate_ratio=total/stats["span_s"])
    return stats


def evaluate(out, preset):
    result = out / "results"
    execution = read(result / "execution.json")
    manifest = read(out / "inputs/manifest.json")
    require(execution["preset"] == preset == manifest["preset"] and execution["manifest"] == digest(manifest),
            "Changed preset or manifest")
    local = read(out / "local.json") if (out / "local.json").is_file() else None
    reports = []
    for i, trial in enumerate(preset["trials"]):
        data = read(result / f"t{i}/trial.json")
        keys = manifest["jobs"][:6*trial["groups"]]
        reports.append(compare_trial(data, trial, keys, local))
    write(result / "comparison.json", reports)
    return reports
