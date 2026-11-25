"""Freeze B5 forecasts, run new paired native branches and test the two counting sections."""
import argparse
import ast
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
import hashlib
import json
import msvcrt
from pathlib import Path
import subprocess

import numpy as np

from constrain_paper_b_b5_region_flows import recover_flows
from paper_b_b5_network import region_step
from predict_paper_b_b5_network import simulate
from run_paper_b_b5_network import (CONSOLE, GATES, HELPER, LEGACY, PRESET, ROOT, Experiment,
                                     cells, execute, key, load, locations, prepare, sha)


DEFAULT = ROOT / "config/paper_b_b5_conservation_retest.json"
SOURCE = Path(__file__).resolve().parent


def freeze(path, value):
    """Publish deterministic JSON only after all bytes have been written."""
    encoded = json.dumps(value, ensure_ascii=False, allow_nan=False, separators=(",", ":"), sort_keys=True).encode("utf8")
    digest = hashlib.sha256(encoded).hexdigest()
    if path.exists():
        if sha(path) != digest:
            raise ValueError(f"Registered file has different contents: {path}")
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        partial = path.with_suffix(".partial")
        partial.write_bytes(encoded)
        partial.replace(path)
    return digest


@contextmanager
def exclusive(output):
    output.mkdir(parents=True, exist_ok=True)
    with (output / "experiment.lock").open("a+b") as lock:
        lock.seek(0)
        msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        yield


def sources():
    files = [Path(__file__), GATES, HELPER, CONSOLE, ROOT/"artifacts/bund_behavior/bund_behavior.mm",
             ROOT/"artifacts/bund_behavior/build_report.json"]
    files.extend(SOURCE/name for name in ("paper_b_b5_network.py", "run_paper_b_b5_network.py",
                 "predict_paper_b_b5_network.py", "constrain_paper_b_b5_region_flows.py",
                 "paper_b_b5_adapters.py", "run_paper_b_bund_direction.py", "run_paper_b_service_allocation.py"))
    return {str(p): sha(p) for p in files}


def register(experiment, preset):
    spec = experiment.spec
    if (ROOT/spec["calibration_preset"]).resolve() != PRESET or experiment.output.resolve() == LEGACY.output.resolve() or experiment.native == LEGACY.native:
        raise ValueError("Expected the pinned calibration preset and separate evaluation directories")
    tasks = list(cells("evaluation", experiment))
    if len(tasks) != len(set(tasks)):
        raise ValueError("Duplicate native branch")
    previous_orders = {c[2] for role in ("development", "evaluation") for c in cells(role)}
    if previous_orders & {c[2] for c in tasks}:
        raise ValueError("Evaluation must use new orders")
    folders = {}
    for cell in tasks:
        folder, _ = locations(cell, experiment)
        if str(folder) in folders:
            continue
        cfg = prepare(cell, experiment)
        if cell[0] == "bund" and not 0 < cfg["control_s"] < spec["bund"]["horizon_s"] <= cfg["horizon_s"]:
            raise ValueError("Control and recovery must fit the native recording")
        inputs = [p for p in folder.iterdir() if p.is_file()]
        for name in ("geometry", "source_snapshot"):
            if (folder/name).is_dir():
                inputs.extend((folder/name).iterdir())
        folders[str(folder)] = {p.relative_to(folder).as_posix(): sha(p) for p in inputs}
    formula = "doc/framework/论文B核心问题与数学方案.md"
    git = lambda *args: subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()
    reg = dict(preset=sha(preset), effective=spec, commit=git("rev-parse", "HEAD"),
               definition=git("rev-parse", spec["definition_commit"] + "^{commit}"),
               framework_blob=git("rev-parse", spec["definition_commit"] + ":" + formula),
               inputs=folders, sources=sources(), massmotion="11.0.12.0", tasks=tasks)
    if reg["framework_blob"] != git("hash-object", "--path", formula, formula):
        raise ValueError("The working formula differs from the experiment definition")
    return freeze(experiment.output/"registration.json", reg)


def calibration():
    base = LEGACY.output
    seal = load(base/"development_seal.json")
    if seal["registration"] != sha(base/"registration.json"):
        raise ValueError("Development manifest mismatch")
    for cell in cells("development"):
        receipt = base/"receipts/development"/(key(cell)+".json")
        folder, branch = locations(cell)
        meta = load(receipt)
        if sha(receipt) != seal["files"][key(cell)] or sha(folder/"effective_config.json") != meta["config"]:
            raise ValueError("Changed development receipt")
        for name in ("b5_events.csv", "b5_crossings.csv") if cell[0] == "bund" else ("b5_events.csv",):
            if sha(branch/name) != meta["outputs"][name]:
                raise ValueError("Changed calibration input")
    init = load(base/"calibration.json")
    params = load(base/"regional_forecast/development.json")
    frozen = load(base/"prediction_seal.json")
    if (sha(base/"calibration.json") != frozen["calibration"] or sha(base/"development_seal.json") != frozen["development"]
            or params["development_seal"] != frozen["development"]):
        raise ValueError("Calibration changed after development")
    curves = {ast.literal_eval(k): {int(t): p for t,p in v.items()} for k,v in init["delay_mass"].items()}
    routing = [{ast.literal_eval(k): v for k,v in group.items()} for group in init["routing"]]
    return curves, routing, params["regions"], recover_flows(params)


def regional_series(cfg, permits, names, flux_kernel, horizon):
    """Use the same admissions for both projections, including pre-control releases."""
    end = cfg["cutoff_s"] + horizon
    stock = {n: cfg["initial_per_level"] if n in ("lower", "upper") else 0. for n in names if n != "outside"}
    direct = stock.copy()
    edges = [tuple(e) for e in permits["edges"]]
    rates = np.asarray(permits["permits_from_start"])
    # Index physical crossings by their end frame; permits use the begin time.
    gross = np.zeros((end + 1, len(names), len(names)))
    for j, edge in enumerate(edges):
        kernel = flux_kernel[edge]
        for i,k in zip(*np.nonzero(kernel.sum(axis=0)), strict=True):
            gross[:,i,k] += np.convolve(rates[:,j], kernel[:,i,k])[:end+1]
    rows, direct_rows, held = [], [], 0.
    for t in range(1, end + 1):
        step = gross[t]
        actual = {}
        for i in np.flatnonzero(step.sum(axis=1)):
            origin = names[i]
            factor = min(1., stock[origin]/step[i].sum()) if origin != "outside" else 1.
            held += (1.-factor)*step[i].sum()
            for j in np.flatnonzero(step[i]):
                actual[origin, names[j]] = step[i,j]*factor
        stock = region_step(stock, actual)
        by_side = [sum(rates[t-1,j] for j,(_,side) in enumerate(edges) if side == s) for s in (0,1)]
        direct = region_step(direct, {("lower","upper"): by_side[0], ("upper","lower"): by_side[1]})
        if t > cfg["cutoff_s"]:
            rows.append([stock[n] for n in stock])
            direct_rows.append([direct[n] for n in stock])
    return dict(regions=list(stock), physical=rows, permit_as_floor_crossing=direct_rows, withheld=held)


def verify_inputs(experiment, preset):
    reg = load(experiment.output/"registration.json")
    if reg["preset"] != sha(preset) or reg["sources"] != sources():
        raise ValueError("Forecast or simulation source changed after registration")
    for folder, files in reg["inputs"].items():
        if any(sha(Path(folder)/name) != digest for name,digest in files.items()):
            raise ValueError("Native input changed after registration")


def forecast_path(experiment, cell):
    return experiment.output/"forecasts"/(key(cell)+".json")


def predict(experiment, preset):
    registration = register(experiment, preset)
    curves, routing, regions, movements = calibration()
    hashes = {}
    for cell in cells("evaluation", experiment):
        comparison = "free_speed" if cell[0] == "hall" else "adjacent"
        queue = {m: simulate(cell, m, curves, routing, experiment) for m in (comparison, "revised")}
        item = dict(queue=queue)
        if cell[0] == "bund":
            cfg = load(locations(cell, experiment)[0]/"effective_config.json")
            item["region"] = regional_series(cfg, queue["revised"], regions, movements, experiment.spec["bund"]["horizon_s"])
        hashes[key(cell)] = freeze(forecast_path(experiment, cell), item)
    base = LEGACY.output
    freeze(experiment.output/"prediction_seal.json", dict(registration=registration, predictions=hashes,
           development={n:sha(base/n) for n in ("registration.json", "development_seal.json",
                        "calibration.json", "regional_forecast/development.json")}))
    print(f"Sealed {len(hashes)} paired evaluation forecasts", flush=True)


def verify_forecasts(experiment, preset):
    verify_inputs(experiment, preset)
    seal = load(experiment.output/"prediction_seal.json")
    if (seal["registration"] != sha(experiment.output/"registration.json") or
            any(sha(LEGACY.output/n) != h for n,h in seal["development"].items())):
        raise ValueError("Frozen experiment or calibration changed")
    for c in cells("evaluation", experiment):
        if seal["predictions"][key(c)] != sha(forecast_path(experiment,c)):
            raise ValueError("Frozen forecast changed")


def run(experiment, preset, workers):
    verify_forecasts(experiment, preset)
    tasks = list(cells("evaluation", experiment))
    with ThreadPoolExecutor(max_workers=workers) as pool:
        list(pool.map(lambda c: execute(c, "evaluation", experiment), tasks))
    receipts = {}
    prefixes = {}
    for c in tasks:
        path = experiment.output/"receipts/evaluation"/(key(c)+".json")
        if path.stat().st_mtime_ns <= (experiment.output/"prediction_seal.json").stat().st_mtime_ns:
            raise ValueError("Native receipt predates forecast")
        history = load(path)["history"]
        if prefixes.setdefault(c[:3], history) != history:
            raise ValueError("The paired native histories differ")
        receipts[key(c)] = sha(path)
    freeze(experiment.output/"evaluation_seal.json", dict(prediction=sha(experiment.output/"prediction_seal.json"), files=receipts))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("predict", "run", "score", "all"))
    parser.add_argument("--preset", type=Path, default=DEFAULT)
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    experiment = Experiment.from_preset(args.preset)
    with exclusive(experiment.output):
        if args.phase in ("predict", "all"):
            predict(experiment, args.preset)
        if args.phase in ("run", "all"):
            run(experiment, args.preset, args.workers)
        if args.phase in ("score", "all"):
            from score_paper_b_b5_conservation_retest import score
            verify_forecasts(experiment, args.preset)
            score(experiment, args.workers)


if __name__ == "__main__":
    main()
