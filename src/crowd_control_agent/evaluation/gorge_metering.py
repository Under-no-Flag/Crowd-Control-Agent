"""Publish the independent metering comparison without releasing solutions indexed by test history."""
from copy import copy
from pathlib import Path

from crowd_control_agent.experiments import gorge_early_meter
from crowd_control_agent.provenance import freeze, read, sha, write


def aggregate(split):
    histories = list(split["cases"].values())
    orders = [order for case in histories for order in case["orders"].values()]
    summary = {k: v for k, v in split.items() if k != "cases"}
    thresholds = {}
    for action in orders[0]:
        rows = [order[action] for order in orders]
        def values(field):
            return [v for row in rows for v in row[field]]

        closures = values("closures")
        peaks = values("plaza_peak")
        def extent(series):
            return [min(series), max(series)]

        thresholds[action] = dict(
            world_orders=len(closures), triggered=sum(v > 0 for v in closures),
            common_history_orders=sum(row["common"] for row in rows),
            strict_world_orders=sum(row["strict"] for row in rows),
            fully_cleared_pairs=sum(row["clear"] for row in rows),
            stable_histories=sum(action in case["stable"] for case in histories),
            stable_all_clear_histories=sum(action in case["stable_all_clear"] for case in histories),
            exits_change_people=extent(values("extra_exits")),
            bridge_relief_s=extent(values("bridge_relief_s")),
            entrance_peak_change_people=extent([trial-base for base, trial in peaks]),
            entrance_occupancy_change_person_s=extent(values("plaza_person_s_change")),
        )
    return dict(**summary, thresholds=thresholds)


def benefit_sources(directory, split, criteria):
    paired = {}
    for file in sorted((directory/split).glob("h*/r*/w*/pairs.json")):
        for action, row in read(file)["pairs"].items():
            earlier, later = row["baseline"], row["controlled"]
            reduction = earlier["peak"] - later["peak"]
            table = paired.setdefault(action, dict(peak_reductions=[], more_exits=0, shorter_bridge_exposure=0,
                lower_bridge_peak=0, lower_service=0, spatial_failures=0))
            table["peak_reductions"].append(reduction)
            if row["strict"]:
                table["more_exits"] += row["completed_change"] > 0
                table["shorter_bridge_exposure"] += earlier["seconds"]-later["seconds"] >= criteria["reduction_s"]
                table["lower_bridge_peak"] += reduction >= criteria["peak_reduction_people"]
            table["lower_service"] += row["completed_change"] < 0
            table["spatial_failures"] += row["max_streak_s"] >= 10
    for table in paired.values():
        peaks = table.pop("peak_reductions")
        table["bridge_peak_reduction_people"] = [min(peaks), max(peaks)]
    return paired


def command(args, spec):
    # The native experiment keeps its frozen scoring definition and full curator receipts.
    request = copy(args)
    request.stage = "report"
    detail = gorge_early_meter.command(request, spec)
    from crowd_control_agent.experiments.publication_benchmark import PublicationBenchmark
    source = read(args.workspace/spec["source"])
    bank = PublicationBenchmark(args.workspace, args.out, source)
    directory = bank.store.parent/spec["id"]
    freeze(directory/"release.json", detail)
    result = dict(design=detail["design"], receipt=sha(directory/"release.json"),
                  release_code=sha(Path(__file__)), development=aggregate(detail["development"]),
                  test=aggregate(detail["test"]), development_example=detail["development"]["cases"]["h01"])
    for split in ("development", "test"):
        details = benefit_sources(directory, split, source["gorge"]["spatial"])
        for action, items in details.items():
            result[split]["thresholds"][action].update(items)
    if args.stage == "strata-report":
        freeze(directory/"public.json", result)
        write(bank.root/spec["record"], result)
    return result
