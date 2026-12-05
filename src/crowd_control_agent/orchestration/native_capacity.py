"""Limit local MassMotion processes across CLI invocations and experiment batches."""

from contextlib import ExitStack, contextmanager
from pathlib import Path
from tempfile import gettempdir
from threading import BoundedSemaphore
from time import sleep, time_ns
import csv
import os
import subprocess

from crowd_control_agent.provenance import exclusive


THREADS = 8
MAX_WORKERS = 2
REFERENCE_THREADS = THREADS
REFERENCE_WORKERS = MAX_WORKERS
BUSY = "Another benchmark run is using the requested MassMotion capacity"


def capacity_directory():
    return Path(gettempdir()) / "crowd-control-agent-massmotion-capacity"


@contextmanager
def _slots(count, directory, prefix):
    with ExitStack() as held:
        selected = []
        for index in range(MAX_WORKERS):
            try:
                held.enter_context(exclusive(directory / f"{prefix}-{index}"))
            except RuntimeError:
                continue
            selected.append(index)
            if len(selected) == count:
                break
        if len(selected) != count:
            raise RuntimeError(BUSY)
        yield selected


@contextmanager
def _await_lock(lock):
    with ExitStack() as held:
        while True:
            try:
                acquired = held.enter_context(lock())
                break
            except RuntimeError:
                sleep(0.25)
        yield acquired


@contextmanager
def reserve_workers(workers, threads_per_job, directory=None):
    if type(workers) is not int or not 1 <= workers <= MAX_WORKERS or threads_per_job != THREADS:
        raise ValueError(f"Register one or two local MassMotion workers with {THREADS} threads each")
    directory = Path(directory) if directory is not None else capacity_directory()
    with _slots(workers, directory, "job"):
        yield


def running_console_ids():
    if os.name != "nt":
        return []
    raw = subprocess.check_output(["tasklist", "/FI", "IMAGENAME eq MassMotionConsole.exe", "/FO", "CSV", "/NH"],
                                  creationflags=subprocess.CREATE_NO_WINDOW)
    return [int(row[1]) for row in csv.reader(raw.decode("ascii", errors="replace").splitlines())
            if len(row) >= 2 and row[0].casefold() == "massmotionconsole.exe" and row[1].isdigit()]


@contextmanager
def single_console():
    """Acquire one of the two host console slots."""
    with _await_lock(lambda: _slots(1, capacity_directory(), "native-console")) as selected:
        yield selected[0]


def launch_console(args, *, before_launch=None, on_exit=None, **options):
    """Serialize the capacity check and process start, then release the start lock."""
    with single_console() as slot:
        while True:
            # The old single-console launcher also uses this lock. This lets a
            # frozen launcher and current CLI jobs share the same Windows host.
            with _await_lock(lambda: exclusive(capacity_directory() / "console")):
                live = running_console_ids()
                if len(live) < MAX_WORKERS:
                    if before_launch is not None:
                        before_launch()
                    process = subprocess.Popen(args, **options)
                    started = time_ns()
                    break
            sleep(0.25)
        try:
            code = process.wait()
        finally:
            if process.poll() is None:
                process.terminate()
                process.wait()
        if on_exit is not None:
            on_exit({"pid": process.pid, "slot": slot, "other_console_pids_at_start": live,
                     "started_unix_ns": started, "finished_unix_ns": time_ns(), "exit_code": code})
        return code


def native_thread_count():
    return THREADS


@contextmanager
def reference_scoring_capacity():
    """Limit one campaign's submissions while the host slots govern native launches."""
    slots = BoundedSemaphore(REFERENCE_WORKERS)

    @contextmanager
    def worker():
        with slots:
            yield

    yield worker


@contextmanager
def queued_worker(threads_per_job):
    """Wait for one host reservation when independent histories share the machine."""
    if threads_per_job != THREADS:
        raise ValueError(f"A new local MassMotion branch requires {THREADS} registered threads")
    with _await_lock(lambda: reserve_workers(1, threads_per_job)):
        yield
