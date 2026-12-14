"""Pinned Wine execution wrapper for Lan Kwai Fong v3 (24x1 default, 48x1 opt-in)."""

from __future__ import annotations

import os
from pathlib import Path
import subprocess
from tempfile import mkdtemp
from time import time_ns

from ..provenance import digest, exclusive, read, sha, write
from .fuzimiao_wine import (
    DEFAULT_WINE_WORKERS,
    MAX_WINE_WORKERS,
    _live,
    run_native,
    run_pool,
    wine_executor,
)
from .wine_throughput import wait_console, win

__all__ = ["DEFAULT_WINE_WORKERS", "MAX_WINE_WORKERS", "run_pool", "wine_executor", "run_native", "run_build"]


def run_build(folder: Path, job: dict, products, worker: Path, key: str) -> dict:
    """Run LKF's one-time mode='build' geometry authoring job on a pinned Wine CPU."""
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "build_job.json"
    seal = folder / "build_files.json"
    receipt_path = folder / "build_receipt.json"
    process_path = folder / "build_process.json"
    files = [*products, receipt_path.name]
    if seal.exists():
        if digest(read(path)) != digest(job) or read(seal) != {k: sha(folder / k) for k in files}:
            raise ValueError(f"Changed Wine build evidence: {folder}")
        return read(receipt_path)

    cores = sorted(os.sched_getaffinity(0))
    if len(cores) != 64:
        raise ValueError("Expected 64 available CPUs for Wine build")
    cpu = cores[-1]

    with exclusive(Path.home() / ".crowd-control-fzm-wine"):
        live = _live()
        if live:
            raise RuntimeError("Other MassMotion consoles are already active")
        prior = [p for p in folder.iterdir() if p.is_file()]
        if prior:
            archived = Path(mkdtemp(prefix="interrupted_build_", dir=folder))
            for p in prior:
                p.replace(archived / p.name)
        write(path, job)
        cmd = [
            "taskset", "-c", str(cpu), "timeout", "-k", "10s", "1800",
            os.environ["MM_WINE"], os.environ["MM_CONSOLE"],
            "--project", job["model"], "--scriptfile", win(worker), "--threads", "1",
        ]
        with (folder / "build.log").open("wb") as log:
            start = time_ns()
            process = subprocess.Popen(
                cmd, cwd=folder, env={**os.environ, key: win(path)},
                stdout=log, stderr=subprocess.STDOUT,
            )
            code, affinity = wait_console(process, cpu)
            end = time_ns()
        record = dict(
            started_unix_ns=start, finished_unix_ns=end, threads=1, host_slot_limit=1,
            exit_code=code, pid=process.pid, other_console_pids_at_start=live, affinity=affinity,
        )
        write(process_path, record)
        result = read(receipt_path) if receipt_path.exists() else {}
        if (
            code
            or not result.get("success")
            or affinity.get("last_mask") != [cpu]
            or any(not (folder / p).is_file() for p in products)
            or result.get("model_sha256") != sha(folder / products[0])
        ):
            raise RuntimeError(f"Wine LKF build failure in {folder} ({code}): {result.get('traceback')}")
        write(seal, {k: sha(folder / k) for k in files})
        return result
