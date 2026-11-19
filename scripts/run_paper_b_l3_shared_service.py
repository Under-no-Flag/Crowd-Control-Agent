"""Run the two predeclared service timings on the same new L3 histories."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from paper_b_pilot import ROOT, dump
from run_paper_b_bund_direction import load, prepare, run_one, sha
from summarize_paper_b_bund_direction import command


CONFIG = ROOT / "config/paper_b_l3_shared_service.json"


def paths():
    cfg = load(CONFIG)
    return cfg, ROOT / cfg["panel"], ROOT / cfg["native"]


def unchanged(path, data):
    if path.exists():
        if load(path) != data:
            raise ValueError(f"Changed registered artifact {path}")
    else:
        dump(path, data)


def register():
    cfg, out, native = paths()
    if not native.is_dir():
        raise FileNotFoundError("Create the registered native archive directory first")
    unchanged(out / "registration.json", cfg)
    files = [CONFIG, Path(__file__), ROOT / cfg["observation_gate"],
             ROOT / cfg["work"] / "paired_scores.json", ROOT / cfg["work_public"] / "audit.json",
             ROOT / "scripts/paper_b_bund_direction_sdk.py", ROOT / "scripts/run_paper_b_bund_direction.py"]
    for h in cfg["histories"]:
        files.append(ROOT / cfg["template"] / h["template"] / "effective_config.json")
    unchanged(out / "native_registration.json", {str(f.relative_to(ROOT)): sha(f) for f in files})


def native_runs(stage):
    cfg, out, native = paths()
    register()
    if stage == "original":
        from score_paper_b_l3_shared_service import verify_fixed
        verify_fixed()
    if stage == "early":
        from score_paper_b_l3_shared_service import verify_decisions
        verify_decisions()
    jobs = []
    for h in cfg["histories"]:
        model = load(ROOT / cfg["template"] / h["template"] / "effective_config.json")
        model["seed"] = h["seed"]
        if stage == "early":
            model["control_s"] = cfg["offset_s"] + cfg["publication_s"] + cfg["execution_s"]
        folder = native / stage / h["id"]
        preset = out / "presets" / stage / (h["id"] + ".json")
        unchanged(preset, model)
        if not (folder / "manifest.json").exists():
            prepare(folder, preset)
        manifest = load(folder / "manifest.json")
        assert all(sha(ROOT / p) == v for p, v in manifest["input_hashes"].items())
        branches = [Path(p) for p in manifest["branches"]]
        selected = branches[:1] if stage == "public" else branches[1:]
        for p in selected:
            report = p.parent / "process_report.json"
            if report.exists():
                assert load(report)["exit_code"] == 0 and load(p.parent / "run_report.json")["success"]
            else:
                jobs.append((folder, p))
    with ThreadPoolExecutor(max_workers=4) as pool:
        futures = [pool.submit(run_one, folder, p) for folder, p in jobs]
        for f in futures:
            f.result()


def project_history():
    cfg, out, native = paths()
    project = native / "history_projection"
    paths_to_render = [load(native / "public" / h["id"] / "manifest.json")["branches"][0] for h in cfg["histories"]]
    unchanged(project / "manifest.json", {"branches": paths_to_render})
    command(["G:/Blender/blender.exe", "--background", "--threads", "4", "--python-exit-code", "1",
             "--python", ROOT / "scripts/paper_b_visibility_blender.py", "--", "--experiment", project],
            project / "render.log")
    from verify_paper_b_observation_contract import verify
    render = load(project / "visibility/report.json")
    assert render["status"] == "complete" and len(render["branches"]) == len(paths_to_render)
    assert render["scene_sha256"] == sha(Path(render["scene"]))
    assert render["camera_sha256"] == sha(ROOT / "config/bund_reference.json")
    for p, row in zip(paths_to_render, render["branches"], strict=True):
        bundle = Path(p).parent / "observation_bundle.json"
        assert row["observation_sha256"] == sha(bundle) and verify(bundle)["passed"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=["register", "public", "project", "original", "early"])
    stage = parser.parse_args().stage
    if stage == "register":
        register()
    elif stage == "project":
        project_history()
    else:
        native_runs(stage)
