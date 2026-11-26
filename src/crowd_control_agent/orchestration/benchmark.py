"""Dispatch benchmark development, participant queries and independent qualification."""
from crowd_control_agent.experiments.benchmark_history_extension import collect_extra, extension
from crowd_control_agent.experiments.benchmark_sites import command as acquire
from crowd_control_agent.provenance import read
from .native_capacity import reserve_workers


def command(args):
    if args.stage == "strata-report":
        from crowd_control_agent.evaluation.development_strata_release import publish as publish_strata
        return publish_strata(args)
    if args.stage == "report":
        from crowd_control_agent.evaluation.benchmark_release import publish
        return publish(args)
    if args.stage == "diagnose":
        from crowd_control_agent.evaluation.benchmark_strata import diagnose
        return diagnose(args)
    if args.stage == "register":
        from .benchmark_queries import access
        return access(args)
    spec = read(args.workspace/"config/experiments/protocols/trc_sites.json")
    extra = extension(args.workspace,spec)
    if args.stage == "plan":
        result = acquire(args)
        result["sites"][extra["site"]]["additional_histories"] = len(extra["warm_arrivals"])
        return result
    workers = args.workers if args.workers is not None else (1 if args.stage == "query" else 2)
    # All three installed native adapters explicitly set one simulation thread.
    with reserve_workers(workers, 1):
        if args.stage == "stratify":
            from .development_strata import stratify
            return stratify(args, workers)
        if args.stage == "query":
            from .benchmark_queries import access
            return access(args)
        if args.stage == "evaluate":
            from crowd_control_agent.evaluation.benchmark_holdout import evaluate
            return evaluate(args)
        if args.stage == "run" and args.config:
            cell = read(args.config)
            if cell.get("site") == extra["site"] and type(cell.get("history")) == int and cell["history"] >= extra["first_history"]:
                if set(cell) != {"site","history","world","control"} or any((args.initializer,args.policy,args.assessment)):
                    raise ValueError("Expected an extended benchmark cell")
                return collect_extra(args, cell)
        result = acquire(args)
        if args.stage == "collect":
            result.update(collect_extra(args))
        return result
