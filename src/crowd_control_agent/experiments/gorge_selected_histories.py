"""Complete the published uncertainty envelope on the original selected development examples."""
from copy import deepcopy
from itertools import product
from pathlib import Path

from crowd_control_agent.analysis.benchmark_supplement import pedestrian_prefix
from crowd_control_agent.experiments.benchmark_revision import RevisedBenchmark
from crowd_control_agent.experiments.benchmark_sites import materialize
from crowd_control_agent.experiments.gorge_arrivals import useful_pair
from crowd_control_agent.experiments.serial_benchmark import frozen_source
from crowd_control_agent.orchestration.native_capacity import THREADS, queued_worker
from crowd_control_agent.provenance import digest, exclusive, freeze, read, sha, write


def command(args, preset):
    if args.stage not in ("run", "report") or args.workers not in (None, 1) or any(
            (args.config, args.policy, args.assessment, args.initializer, args.bank_dir)):
        raise ValueError("Use the two development histories from the sealed timetable selection")
    root = args.workspace.resolve()
    protocol = read(root / preset["publication"])
    profile = protocol["gorge"]
    screen = read(root / "config/experiments/presets" / (profile["screen"] + ".json"))
    source = RevisedBenchmark(root, args.out, read(root / screen["revision"]))
    storage = source.store.parent
    directory = storage / preset["id"]
    release = directory / "release.json"
    if args.stage == "report":
        return read(release)
    frozen_source(source)
    original = storage / screen["id"]
    ranking = original / "registration/development_ranking.json"
    selected = read(ranking)["selected"]
    if (sha(ranking) != profile["selection_receipt"] or
            read(original / "registration/design.json")["spec"] != screen):
        raise ValueError("Development examples differ from the enrolled selection")
    axes = profile["axes"]
    states = [dict(zip(axes, values, strict=True)) for values in product(*axes.values())]
    load = selected["load"]
    timetable = profile["timetable"]
    if (selected["profile"] != dict(starts=timetable["convoy_starts_s_after_cutoff"],
            duration=timetable["convoy_duration_s"], post=states[0]["post_arrivals"]) or
            states[0]["existing_residual_s"] != load["existing"] or states[0]["new_dwell_s"] != screen["new_dwell_s"]
            or load["viewers"] != profile["viewers"]):
        raise ValueError("The published four-world condition differs from the selected development pair")
    cases = {}
    with exclusive(directory):
        freeze(directory / "registration.json", dict(selection=sha(ranking), protocol=sha(root / preset["publication"]),
               development=screen["development"], states=states, action="meter", code=sha(Path(__file__)), threads=THREADS))
        for i, (seed, order) in enumerate(screen["development"], 1):
            spec = deepcopy(source.base)
            spec["sites"]["gorge"].update(first_history_seed=seed, first_order=order, levels=[load["viewers"]])
            pairs = []
            original_pair = original / f"c{selected['id']:02}/h{i:02}"
            if read(original_pair / "seal.json") != dict(pair=sha(original_pair / "pair.json"),
                    registration=sha(original / "registration/design.json")):
                raise ValueError("The original development comparison changed")
            for w, state in enumerate(states):
                options = dict(**timetable, control_at_s=source.templates["gorge"]["cut"], warm_arrivals=load["warm"],
                               post_arrivals=state["post_arrivals"], simulation_threads=THREADS)
                path = original_pair if w == 0 else directory / f"development/h{i:02}" / digest(state)
                rows = []
                with queued_worker(THREADS):
                    for action in ("two_way", "meter"):
                        folder = path / action
                        if w == 0 and not all((folder / (stage+"_files.json")).is_file() for stage in ("run", "audit")):
                            raise ValueError("The screened original needs a signed run and archive audit")
                        value = materialize(root, storage, spec, source.templates, ("gorge", 0, w, action),
                                            state=state, overrides=options, folder=folder)
                        rows.append((value, folder))
                (base, ref), (trial, active) = rows
                pair = useful_pair(base, ref, trial, active, profile["spatial"])
                if w == 0 and pair != read(original_pair / "pair.json"):
                    raise ValueError("Replaying the signed selection did not reproduce its scores")
                past = pedestrian_prefix(ref, "gorge", options["control_at_s"])
                if (past != pedestrian_prefix(active, "gorge", options["control_at_s"]) or
                        pairs and past != pairs[0]["prefix"] or base["demand"] != trial["demand"] or
                        base["arrived"] != trial["arrived"]):
                    raise ValueError("Development measures did not share their physical history and assigned visitors")
                cleared = base["final"] == trial["final"] == trial["arrived"]
                pairs.append(dict(**pair, prefix=past, cleared=cleared, demand=trial["arrived"],
                                  strict=bool(pair["useful"] and pair["actual_closures"] and cleared)))
            passing = all(p["passes"] for p in pairs)
            useful = sum(p["strict"] for p in pairs)
            cases[f"h{i:02}"] = dict(common=passing, useful_worlds=useful,
                stable=passing and 2 * useful >= len(pairs), pairs=pairs)
        if len({v["pairs"][0]["prefix"] for v in cases.values()}) != len(cases):
            raise ValueError("The selected development histories share a physical prefix")
        result = dict(registration=sha(directory / "registration.json"), selection=sha(ranking), development=cases,
                      histories=len(cases), stable_histories=sum(v["stable"] for v in cases.values()))
        freeze(release, result)
        write(root / preset["record"], result)
    return result
