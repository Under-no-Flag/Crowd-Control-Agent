"""One pinned Wine console per worker on the registered 64-vCPU host."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
import os
from pathlib import Path
import subprocess
import sys
from tempfile import mkdtemp
import threading
from time import time_ns

from ..provenance import digest, exclusive, read, sha, write
from ..simulation import resident_placement, urban_gate1
from .wine_throughput import is_win_drive, posix_from_win, wait_console, win

WINE = sys.platform == "linux"
DEFAULT_WINE_WORKERS = 24
MAX_WINE_WORKERS = 48


def host_path(raw):
    value = str(raw)
    if (WINE or sys.platform == "linux") and is_win_drive(value):
        return posix_from_win(value)
    return Path(raw)


def wine_job(job):
    result = dict(job)
    for key in ("folder", "model", "geometry", "source_dir"):
        if key in job and not is_win_drive(str(job[key])):
            result[key] = win(Path(job[key]))
    return result


def check_paths(paths):
    longest = max((len(win(path / "people.mmdb")) for path in paths), default=0)
    if longest >= 185:
        raise ValueError(f"Wine people.mmdb path must be < 185 characters, got {longest}")
    return longest


_worker = threading.local()
_launch = threading.Lock()


def _live():
    ids = []
    for path in Path("/proc").glob("[0-9]*/comm"):
        try:
            if path.read_text().startswith("MassMotion"):
                ids.append(int(path.parent.name))
        except (FileNotFoundError, ProcessLookupError):
            continue
    return sorted(ids)


@contextmanager
def wine_executor(workers, *, slot_limit=DEFAULT_WINE_WORKERS):
    cores = sorted(os.sched_getaffinity(0))
    if (type(slot_limit) is not int or not 1 <= slot_limit <= MAX_WINE_WORKERS
            or len(cores) != 64 or type(workers) is not int or not 1 <= workers <= slot_limit):
        raise ValueError(f"Expected 64 available CPUs and at most {slot_limit} workers (ceiling {MAX_WINE_WORKERS})")
    cpus = iter(cores[-slot_limit:])
    def start():
        _worker.cpu = next(cpus)
        _worker.slot_limit = slot_limit
    with exclusive(Path.home()/".crowd-control-urban-wine"):
        if _live():
            raise RuntimeError("Other MassMotion consoles are already active")
        with ThreadPoolExecutor(max_workers=workers, initializer=start) as pool:
            yield pool


def run_pool(workers, function, tasks, *, slot_limit=DEFAULT_WINE_WORKERS):
    with wine_executor(workers, slot_limit=slot_limit) as pool:
        for _ in pool.map(function, tasks):
            pass


def run_branch(folder, job, worker):
    job = wine_job(job)
    key = urban_gate1.ENVIRONMENT_KEY
    launch = folder / "gate1_launch.json"
    folder.mkdir(parents=True, exist_ok=True)
    path = folder/"gate1_job.json"
    seal = folder/"gate1_files.json"
    receipt = folder/"gate1_receipt.json"
    process_path = folder/"gate1_process.json"
    if job["simulation_threads"] != 1 or len(win(folder/"people.mmdb")) >= 185:
        raise ValueError("Wrong thread count or long path")
    files = [*urban_gate1.PRODUCTS, receipt.name]
    if launch.exists():
        if digest(read(path)) != digest(job):
            raise ValueError("Changed Wine job")
        return urban_gate1.verify_trial(folder)
    cpu = _worker.cpu
    limit = getattr(_worker, "slot_limit", DEFAULT_WINE_WORKERS)
    prior = [p for p in folder.iterdir() if p.is_file()]
    if prior:
        archived = Path(mkdtemp(prefix="interrupted_", dir=folder))
        for p in prior:
            p.replace(archived/p.name)
    write(path, job)
    cmd = ["taskset", "-c", str(cpu), "timeout", "-k", "10s", "1800",
           os.environ["MM_WINE"], os.environ["MM_CONSOLE"], "--project", job["model"],
           "--scriptfile", win(worker), "--threads", "1"]
    with (folder/"gate1.log").open("wb") as log:
        with _launch:
            live = _live()
            if len(live) >= limit:
                raise RuntimeError("Wine capacity exceeded")
            start = time_ns()
            process = subprocess.Popen(cmd, cwd=folder, env={**os.environ, key: win(path)},
                                       stdout=log, stderr=subprocess.STDOUT)
        code, affinity = wait_console(process, cpu)
        end = time_ns()
    record = dict(started_unix_ns=start, finished_unix_ns=end, threads=1, host_slot_limit=limit,
                  exit_code=code, pid=process.pid, other_console_pids_at_start=live, affinity=affinity)
    write(process_path, record)
    result = read(receipt) if receipt.exists() else {}
    if (code or result.get("success") is not True or result["simulation_threads"] != 1 or
            affinity.get("last_mask") != [cpu] or result["native_database_sha256"] != sha(folder/"people.mmdb")):
        raise RuntimeError(f"Wine native failure in {folder} ({code}): {result.get('traceback')}")
    evidence = [path.name, "gate1.log", seal.name, process_path.name, "UrbanODLog.txt"]
    if "resident_plan" in job:
        write(folder/"resident_start.json", resident_placement.audit(folder, job, result))
        evidence.append("resident_start.json")
    write(seal, {k: sha(folder/k) for k in files})
    write(launch, {k: sha(folder/k) for k in evidence})
    return urban_gate1.verify_trial(folder)
