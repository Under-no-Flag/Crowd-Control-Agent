"""Reserve host-local capacity for TR-C jobs, including concurrent CLI invocations."""
from contextlib import ExitStack, contextmanager
from contextvars import ContextVar
from pathlib import Path
from tempfile import gettempdir
from time import sleep
import os
import subprocess

from crowd_control_agent.provenance import exclusive

THREADS = 6
REFERENCE_THREADS = 8
REFERENCE_WORKERS = 2
BUSY = "Another benchmark run is using the requested MassMotion capacity"
_reference_worker = ContextVar("reference_worker", default=None)


@contextmanager
def reserve_workers(workers, threads_per_job, directory=None):
    if workers != 1 or threads_per_job != THREADS:
        raise ValueError(f"Use one MassMotion worker with {THREADS} simulation threads")
    directory = directory or Path(gettempdir())/"crowd-control-agent-massmotion-capacity"
    with ExitStack() as held:
        try:
            held.enter_context(exclusive(directory/"job-0"))
        except RuntimeError as exc:
            raise RuntimeError(BUSY) from exc
        yield


@contextmanager
def single_console():
    """Serialize native launches, including callers outside the benchmark scheduler."""
    if _reference_worker.get() is not None:
        yield
        return
    directory = Path(gettempdir())/"crowd-control-agent-massmotion-capacity"/"console"
    with ExitStack() as held:
        while True:
            try:
                held.enter_context(exclusive(directory))
                break
            except RuntimeError:
                sleep(1)
        if os.name=="nt":
            while True:
                rows=subprocess.check_output(["tasklist","/FI","IMAGENAME eq MassMotionConsole.exe","/FO","CSV","/NH"],
                    creationflags=subprocess.CREATE_NO_WINDOW)
                if b'"massmotionconsole.exe"' not in rows.lower():
                    break
                sleep(2)
        yield


def native_thread_count():
    return REFERENCE_THREADS if _reference_worker.get() is not None else THREADS


@contextmanager
def reference_scoring_capacity():
    """Hold the host console lock while the reference jobs run in two private slots."""
    from threading import BoundedSemaphore

    slots = BoundedSemaphore(REFERENCE_WORKERS)

    @contextmanager
    def worker():
        with slots:
            token = _reference_worker.set(slots)
            try:
                yield
            finally:
                _reference_worker.reset(token)

    with single_console():
        yield worker


@contextmanager
def queued_worker(threads_per_job):
    """Wait for one host slot when independent single-history evaluations share the machine."""
    with ExitStack() as held:
        while True:
            try:
                held.enter_context(reserve_workers(1, threads_per_job))
                break
            except RuntimeError as exc:
                if str(exc) != "Another benchmark run is using the requested MassMotion capacity":
                    raise
                sleep(0.5)
        yield
