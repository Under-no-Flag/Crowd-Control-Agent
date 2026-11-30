"""Reserve host-local capacity for TR-C jobs, including concurrent CLI invocations."""
from contextlib import ExitStack, contextmanager
from pathlib import Path
from tempfile import gettempdir
from time import sleep

from crowd_control_agent.provenance import exclusive


@contextmanager
def reserve_workers(workers, threads_per_job, directory=None):
    if not 1 <= workers <= 2 or threads_per_job < 1 or workers * threads_per_job > 8:
        raise ValueError("MassMotion permits at most two parallel simulations and eight configured threads in total")
    directory = directory or Path(gettempdir())/"crowd-control-agent-massmotion-capacity"
    with ExitStack() as held:
        # Acquire slots in one common order. Failed partial reservations unwind.
        for kind, capacity, requested in (("job", 2, workers), ("thread", 8, workers * threads_per_job)):
            allocated = 0
            for index in range(capacity):
                try:
                    held.enter_context(exclusive(directory/f"{kind}-{index}"))
                except RuntimeError:
                    continue
                allocated += 1
                if allocated == requested:
                    break
            if allocated != requested:
                raise RuntimeError("Another benchmark run is using the requested MassMotion capacity")
        yield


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
