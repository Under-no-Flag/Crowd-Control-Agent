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
from .wine_throughput import wait_console, win

_worker = threading.local()
_launch = threading.Lock()
DEFAULT_WINE_WORKERS = 24
MAX_WINE_WORKERS = 48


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
    """Reserve the host and assign one pinned Wine slot to each pool thread."""
    cores = sorted(os.sched_getaffinity(0))
    if (type(slot_limit) is not int or not 1 <= slot_limit <= MAX_WINE_WORKERS
            or len(cores) != 64 or type(workers) is not int or not 1 <= workers <= slot_limit):
        raise ValueError(f"Expected 64 available CPUs and at most {slot_limit} workers (ceiling {MAX_WINE_WORKERS})")
    cpus = iter(cores[-slot_limit:])

    def start():
        _worker.cpu = next(cpus)
        _worker.slot_limit = slot_limit

    with exclusive(Path.home()/".crowd-control-fzm-wine"):
        if _live():
            raise RuntimeError("Other MassMotion consoles are already active")
        with ThreadPoolExecutor(max_workers=workers, initializer=start) as pool:
            yield pool


def run_pool(workers, function, tasks, *, slot_limit=DEFAULT_WINE_WORKERS):
    with wine_executor(workers, slot_limit=slot_limit) as pool:
        for _ in pool.map(function, tasks):
            pass


def run_native(folder, job, products, worker, key):
    folder.mkdir(parents=True, exist_ok=True)
    path = folder/"gate1_job.json"
    seal = folder/"gate1_files.json"
    receipt = folder/"gate1_receipt.json"
    process_path = folder/"gate1_process.json"
    cpu = _worker.cpu
    limit = getattr(_worker, "slot_limit", DEFAULT_WINE_WORKERS)
    if job["simulation_threads"] != 1 or len(win(folder/"people.mmdb")) >= 185:
        raise ValueError("Wrong thread count or long path")
    files = [*products, receipt.name]
    if seal.exists():
        if digest(read(path)) != digest(job) or read(seal) != {k: sha(folder/k) for k in files}:
            raise ValueError("Changed Wine evidence: " + str(folder))
        return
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
    if (code or not result.get("success") or result["simulation_threads"] != 1 or
            affinity.get("last_mask") != [cpu] or result["native_database_sha256"] != sha(folder/"people.mmdb")):
        raise RuntimeError(f"Wine native failure in {folder} ({code}): {result.get('traceback')}")
    write(seal, {k: sha(folder/k) for k in files})
    print(*folder.parts[-3:], "ok", cpu, round((end-start)/1e9, 2), file=sys.stderr, flush=True)
