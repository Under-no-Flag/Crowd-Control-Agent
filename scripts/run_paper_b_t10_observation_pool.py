"""Calibrate on disjoint T10 histories, then seal the online S0 pools before testing them."""
import argparse
import csv
import gzip
import hashlib
import json
import os
from pathlib import Path
import subprocess

import numpy as np
from scipy.optimize import linprog

from paper_b_observation_pool import ConsistencySet, HallHistory, total_covariance
from paper_b_pilot import ROOT
from run_paper_b_bund_direction import load
from run_paper_b_residual_validation import public_pool


PRESET = ROOT / "config/paper_b_t10_online_pool.json"
FIELDS = ["mean_visible", "cross_a", "cross_b", "last_visible"]


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def write(path, obj):
    if path.is_file():
        if load(path) != obj:
            raise ValueError(f"Frozen artifact differs: {path}")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    with tmp.open("w", encoding="utf8") as stream:
        json.dump(obj, stream, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(tmp, path)


def read_camera(path, cutoff):
    # At 1 Hz the signed native exporter publishes frame k at second k+1 on both clocks.
    with gzip.open(path, "rt", encoding="utf8") as stream:
        if stream.readline().strip() != "available_second,track,x_m,z_m":
            raise ValueError("Unexpected camera columns")
        data = np.loadtxt(stream, delimiter=",", dtype=[("t","<i4"),("track","<u4"),("x","<f8"),("z","<f8")])
    t = data["t"]
    if (not len(t) or t.min() != 1 or t.max() != cutoff or np.any(np.diff(t)<0)
            or not np.all(np.isfinite(data["x"])) or not np.all(np.isfinite(data["z"]))):
        raise ValueError("Incomplete, late, or invalid camera history")
    counts = np.bincount(t, minlength=cutoff+1)[1:]
    if min(counts) <= 0:
        raise ValueError("Missing historical frame")
    order = np.lexsort((t, data["track"]))
    tracks, times, z = data["track"][order], t[order], data["z"][order]
    same = (tracks[1:] == tracks[:-1]) & (np.diff(times) == 1)
    up = int(np.sum(same & (z[:-1] < 0) & (z[1:] >= 0)))
    down = int(np.sum(same & (z[:-1] >= 0) & (z[1:] < 0)))
    return counts, [float(counts.mean()), up, down, int(counts[-1])], hashlib.sha256(data.tobytes()).hexdigest()


def camera_packet(panel, raw, split, name, seal):
    path = panel / "public" / split / (name+".json")
    if sha(path) != seal[name+".json"]:
        raise ValueError("Changed signed public packet")
    p = load(path)
    counts, values, history = read_camera(raw/split/name/"public_positions.csv.gz", p["issue"])
    if p["features"] != values[:3] or p["history"] != history or p["available_at"] != p["issue"]:
        raise ValueError(f"Camera history differs from the signed T10 observations: {name}")
    return counts, dict(values=values, history=history, origin=p["issue"], issue=p["issue"],
                        observed_at=p["issue"], available_at=p["available_at"], total=p["total"], booked=p["booked"])


def group_names(indices):
    return [f"C{i:02d}" for i in range(indices[0], indices[1]+1)]


def calibration(spec, panel, raw, bank, out):
    hall = HallHistory(bank["physical_config"], spec)
    public = load(panel/"calibration_seal.json")["packets"]
    fit_names, error_names = (group_names(spec[key]) for key in ("fit_events", "discrepancy_events"))
    if set(fit_names) & set(error_names) or {n+".json" for n in fit_names+error_names} != set(public):
        raise ValueError("Calibration events must be disjoint and exhaustive")
    records = {}
    sources = {}
    for n in fit_names+error_names:
        counts, p = camera_packet(panel, raw, "calibration", n, public)
        cfgfile = raw/"calibration"/n/"effective_config.json"
        sources[str(cfgfile)] = sha(cfgfile)
        records[n] = (load(cfgfile)["history_rates_per_side"], counts, p["values"])
    beta = hall.fit([records[n] for n in fit_names])
    hall.set_operator(beta)
    residual = [np.asarray(records[n][2])-hall.observation(records[n][0]) for n in error_names]
    repeats = {}
    for r in load(ROOT/spec["legacy_calibration"])["calibration"]:
        folder = ROOT/spec["repeat_panel"]/f"r{r['rate']}_s{r['seed']}"
        cfg = load(folder/"effective_config.json")
        for key in ("layout","service_location","grid_columns","grid_rows","grid_spacing_m","cutoff_s"):
            if cfg[key] != bank["physical_config"][key]:
                raise ValueError("Incompatible repeat geometry")
        _, values, digest = read_camera(folder/"public_positions.csv.gz", hall.cut)
        if values[:3] != r["features"] or cfg["history_requests_per_side_s"] != r["rate"]:
            raise ValueError("Changed independent native repetition")
        repeats.setdefault(r["rate"], []).append(values)
        sources[str(folder/"public_positions.csv.gz")] = sha(folder/"public_positions.csv.gz")
    cov = total_covariance(list(repeats.values()), residual, spec["covariance_diagonal_shrinkage"], spec["variance_floor_people2"])
    artifact = dict(beta=beta, covariance=cov, fit_events=fit_names, error_events=error_names,
                    repeat_counts={str(k):len(v) for k,v in repeats.items()}, source_sha256=sources)
    write(out/"calibration.json", artifact)
    return hall, artifact


def controls(model):
    # A support plane makes the distance to the physical set known analytically.
    h = model.hall
    support = linprog(-(h.H[0]@h.expand), A_ub=model.G, b_ub=h.bounds, bounds=model.range, method="highs")
    if not support.success:
        raise ArithmeticError("Unresolved physical support plane")
    origin = h.observation(h.expand@support.x)
    cov = model.chol@model.chol.T
    direction = cov[:,0]/np.sqrt(cov[0,0])
    results = {}
    for name, k in (("nominal",0.), ("relaxed",(1+model.spec["lambda_max"])/2),
                    ("severe_mismatch",model.spec["lambda_max"]+0.5)):
        y = origin.copy()
        y[:model.dim] += k*model.tau*direction
        gate = model.project(y)[2]
        if gate["status"] != name or abs(gate["lambda_star"]-max(1., k)) > 1e-5:
            raise ValueError("NROY control does not match the known distance")
        results[name] = gate
    return results


def generate(spec, out):
    panel = ROOT/spec["panel"]
    raw = Path(load(panel/"seal.json")["root"])
    bank_path = ROOT/spec["work_bank"]/"design.json"
    bank = load(bank_path)
    old_cal = ROOT/spec["legacy_calibration"]
    widths = load(old_cal)["widths"]
    if spec["primary_features"] != FIELDS[:3] or spec["additional_features"] != FIELDS:
        raise ValueError("Incompatible observation preset")
    hall, cal = calibration(spec, panel, raw, bank, out)
    models = {str(m):ConsistencySet(hall, cal["covariance"]["total"], m, spec) for m in (3,4)}
    for filename, value in [("controls.json", {m:controls(model) for m, model in models.items()})]:
        write(out/filename, value)
    sources = [PRESET, Path(__file__), ROOT/"scripts/paper_b_observation_pool.py",
               ROOT/"scripts/score_paper_b_t10_observation_pool.py", ROOT/"scripts/run_paper_b_t10_pool_native.py",
               ROOT/"scripts/run_paper_b_residual_validation.py", bank_path, old_cal, panel/"evaluation_seal.json",
               panel/"calibration_seal.json", out/"calibration.json", out/"controls.json"]
    for f,h in bank["native_sources"].items():
        src = ROOT/"scripts"/f
        if sha(src) != h:
            raise ValueError("Changed native adapter: "+f)
        sources.append(src)
    reg = dict(preset=spec, definition_commit=spec["definition_commit"], input_sha256={str(p):sha(p) for p in sources},
               framework_blob=subprocess.check_output(["git","rev-parse",spec["definition_commit"]+":doc/framework/论文B核心问题与数学方案.md"],
                                                       cwd=ROOT,text=True).strip())
    write(out/"registration.json", reg)
    seal = load(panel/"evaluation_seal.json")["packets"]
    if set(seal) != {f"E{i:02d}.json" for i in range(1,37)}:
        raise ValueError("Unexpected T10 evaluation panel")
    files = {}
    for i, filename in enumerate(sorted(seal)):
        n = Path(filename).stem
        _, p = camera_packet(panel, raw, "evaluation", n, seal)
        y = np.asarray(p["values"])
        legacy = dict(features=p["values"][:3], issue=p["issue"], available_at=p["available_at"], total=p["total"], booked=p["booked"])
        pool, distance = public_pool(legacy, bank, widths)
        feasible = [w for w,v in bank["worlds"].items() if sum(v["rates"]) == p["total"]
                    and all(a>=b for a,b in zip(v["rates"],p["booked"],strict=True))]
        fixed = max(1., models["3"].distance(bank["public_features"], y)/models["3"].tau)
        arms = {m:model.sample(p, spec["sobol_seed"]+i) for m,model in models.items()}
        path = out/"pools"/filename
        write(path, dict(event=n, public=p, legacy_box=dict(worlds=pool,distance=distance),
                         fixed_template_nroy=dict(lambda_star=fixed,worlds=feasible if fixed<=spec["lambda_max"] else []),
                         online=arms))
        files[filename] = sha(path)
    write(out/"pool_seal.json", dict(registration=sha(out/"registration.json"), files=files))
    print("Sealed all 36 tasks, both public-information arms",flush=True)


def verify_pools(out):
    seal = load(out/"pool_seal.json")
    if sha(out/"registration.json") != seal["registration"]:
        raise ValueError("Changed registration")
    for p,h in load(out/"registration.json")["input_sha256"].items():
        if sha(Path(p)) != h:
            raise ValueError("Changed registered source: "+p)
    events = {}
    for filename,h in seal["files"].items():
        path = out/"pools"/filename
        if sha(path) != h:
            raise ValueError("Changed sealed pool")
        events[path.stem] = load(path)
    return events


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=["generate","native","score","all"])
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    spec = load(PRESET)
    out = ROOT/spec["output"]
    if args.phase in ("generate","all"):
        if (out/"pool_seal.json").exists():
            verify_pools(out)
        else:
            generate(spec, out)
    if args.phase in ("native","all"):
        from run_paper_b_t10_pool_native import replay
        replay(spec, out, args.workers)
    if args.phase in ("score","all"):
        from score_paper_b_t10_observation_pool import score
        score(spec, out)
