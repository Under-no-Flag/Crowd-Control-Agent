"""Share the parent design registration with native holdout jobs that start concurrently."""
from time import monotonic, sleep

from crowd_control_agent.experiments.bund_window import command as run_window
from crowd_control_agent.provenance import read


def command(args,preset):
    base = (args.out or args.workspace/"artifacts/unified").resolve()
    revision = read(args.workspace/preset["parent_revision"])
    design = base/revision["id"]
    conflicts = {f"An experiment already holds the lock at {design/name}" for name in
                 ("design","revision","curator")}
    deadline = monotonic()+60
    while True:
        try:
            return run_window(args,preset)
        except RuntimeError as exc:
            if str(exc) not in conflicts or monotonic()>=deadline:
                raise
            sleep(0.5)
