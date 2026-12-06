"""Run the MassMotion distribution center from the common crowd-control CLI."""
import argparse
import json
from pathlib import Path
import time

from .center import Center
from .config import load_config


def main(argv=None):
    parser = argparse.ArgumentParser(prog="crowd-control dispatch", description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    sub = parser.add_subparsers(dest="action", required=True)
    for action in ("validate", "probe", "status"):
        sub.add_parser(action)
    submit = sub.add_parser("submit")
    submit.add_argument("task", type=Path, nargs="+")
    run = sub.add_parser("run")
    run.add_argument("--once", action="store_true")
    cleanup = sub.add_parser("cleanup")
    cleanup.add_argument("--apply", action="store_true", help="Delete only acknowledged, expired node artifacts")
    cancel = sub.add_parser("cancel", help="Cancel a task that has not been assigned")
    cancel.add_argument("task_id")
    resume = sub.add_parser("resume-start", help="Recover a launcher only if the node still records STARTING")
    resume.add_argument("task_id")
    args = parser.parse_args(argv)
    try:
        config = load_config(args.config)
        center = Center(config)
        emit = lambda value: print(json.dumps(value, ensure_ascii=False, indent=2), flush=True)
        if args.action == "validate":
            emit({"valid": True, "center_id": config["center_id"], "nodes": [n["id"] for n in config["nodes"]]})
        elif args.action == "submit":
            emit([{k: v for k, v in center.submit(p).items() if k != "task"} for p in args.task])
        elif args.action == "cleanup":
            emit(center.cleanup(args.apply))
        elif args.action == "cancel":
            emit(center.cancel(args.task_id))
        elif args.action == "resume-start":
            emit(center.resume_start(args.task_id))
        elif args.action == "run":
            while True:
                emit(center.tick())
                if args.once:
                    break
                time.sleep(config["poll_seconds"])
        else:
            emit(getattr(center, args.action)())
    except KeyboardInterrupt:
        print("Center stopped. Node supervisors continue; restart run to reconcile and collect.")
    except (OSError, ValueError, RuntimeError) as exc:
        parser.exit(2, str(exc) + "\n")
