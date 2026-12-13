"""Replay the preregistered physical comparisons under independent histories and orders."""
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from pathlib import Path
from shutil import copyfile
import sys

from crowd_control_agent.experiments.benchmark_sites import materialize, worlds
from crowd_control_agent.orchestration.native_identity import native_identity
from crowd_control_agent.provenance import digest, exclusive, freeze, read, sha
from .benchmark import comparison, paired_crossings


def evaluate(args):
    if any(getattr(args, k) is not None for k in ("config", "assessment", "policy", "initializer")):
        raise ValueError("Physical qualification uses the frozen controls")
    root = args.workspace.resolve()
    preset = read(root/"config/experiments/presets"/(args.preset+".json"))
    spec = read(root/"config/experiments/protocols/trc_sites.json")
    storage = (args.out or root/"artifacts/unified").resolve()/spec["id"]
    registration = read(storage/"registration.json")
    pilot = read(storage/"run.json")
    if registration["protocol"] != spec or not pilot:
        raise ValueError("Seal the development comparison before opening qualification histories")
    ref = read(args.reference)
    if (digest(ref) != preset["qualification_reference_digest"] or ref["protocol"] != spec["id"]
            or ref["sites"].keys() != spec["sites"].keys()):
        raise ValueError("Unexpected physical qualification reference")
    templates = {c["scene"]: c for c in read(root/spec["base_protocol"])["tasks"]}
    if registration["native"] != native_identity(root, {"tasks": [templates[n] for n in spec["sites"]]}):
        raise ValueError("Native inputs changed after the pilot")
    package = root/"src/crowd_control_agent/experiments"
    if any(sha(package/name) != h for name,h in registration["sources"].items()):
        raise ValueError("Qualification adapter differs from the development adapter")
    frozen = {s[key]+i for s in spec["sites"].values() for key in ("first_history_seed","first_order")
              for i in range(s["histories"])}
    new = [r[key] for r in ref["sites"].values() for key in ("history_seed","order")]
    if len(set(new)) != len(new) or frozen.intersection(new):
        raise ValueError("Physical qualification requires independent histories and future orders")
    cfg = deepcopy(spec)
    jobs = []
    for site, entry in ref["sites"].items():
        s = cfg["sites"][site]
        s.update(first_history_seed=entry["history_seed"], first_order=entry["order"],
                 levels=[s["levels"][entry["level_index"]]])
        for index in cfg["pilot_world_indices"]:
            w = index % len(worlds(s))
            jobs.extend((site,0,w,a) for a in (s["controls"][0],s["pilot_action"]))
    workers = 2 if args.workers is None else args.workers
    if workers < 1:
        raise ValueError("Positive worker count required")
    folder = storage/"independent"
    sys.path.insert(0, str(root/"scripts"))
    with exclusive(folder):
        freeze(folder/"registration.json", {"pilot": sha(storage/"run.json"), "inputs": sha(storage/"registration.json"),
                "reference": ref, "gate_models": read(storage/"gate_models.json"),
                "scoring": {p.name: sha(p) for p in (Path(__file__), Path(__file__).with_name("benchmark.py"))}})
        for name, h in read(storage/"gate_models.json").items():
            if not (folder/name).exists():
                copyfile(storage/name, folder/name)
            if sha(folder/name) != h:
                raise ValueError("Changed qualification gate model")
        with ThreadPoolExecutor(workers) as pool:
            panel = list(pool.map(lambda j: materialize(root, folder, cfg, templates, j), jobs))
        scores = {}
        for name, site in cfg["sites"].items():
            group = [r for r in panel if r["site"] == name]
            if (len({r["public"] for r in group}) != 1 or not group[0]["nonzero"] or
                    group[0]["public"] in {r["public"] for r in pilot if r["site"] == name}):
                raise ValueError("Held-out history is empty, duplicated or incompatible")
            pairs = []
            for r in group:
                if r["control"] == site["controls"][0]:
                    continue
                b, = [v for v in group if v["world"] == r["world"] and v["control"] == site["controls"][0]]
                paired = comparison(name,r,b)
                if name == "bund_waterfront":
                    path = folder/name/"h01"/f'w{r["world"]:02d}'
                    native = read(path/r["control"]/"run_job.json")["config"]
                    paired["paired_entries"] = paired_crossings(path/b["control"], path/r["control"],
                                                                native["issue_s"], native["control_s"])
                pairs.append({"world": r["world"], "control": r["control"], **paired})
            scores[name] = pairs
        freeze(folder/"scores.json", {"registration": sha(folder/"registration.json"), "rows": panel, "sites": scores})
        return {"verified_cells": len(panel), "scores": scores}
