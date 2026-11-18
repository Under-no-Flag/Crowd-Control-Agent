"""Verify common history, actual one-way execution, population and paired aggregate outcomes."""
import argparse
import csv
import json
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import xml.etree.ElementTree as ET

from paper_b_pilot import CONSOLE, ROOT, dump
from run_paper_b_bund_direction import load, sha
from verify_paper_b_observation_contract import verify


def command(args, log, env=None):
    with log.open("wb") as stream:
        proc = subprocess.run([str(x) for x in args], env=env, stdout=stream, stderr=subprocess.STDOUT,
                              creationflags=subprocess.CREATE_NO_WINDOW)
    if proc.returncode:
        raise RuntimeError(f"{log.name} exit code {proc.returncode}")


def restore_camera_rounding(exp, branches, cfg):
    """Restore only camera fields affected by native XML save-time rounding."""
    cameras = load(ROOT/cfg["camera_config"])["cameras"]
    original = ET.parse(ROOT/cfg["source_project"]).getroot().find("Objects")
    changes = []
    for branch in branches:
        path = branch/"bund_behavior_replay.mm"
        tree = ET.parse(path)
        objects = tree.getroot().find("Objects")
        fixed = []
        for camera in cameras:
            selector = "RW_camera_"+camera["name"]+"/Attributes/AttrBookmarkViewpoint/Data"
            stored, source = objects.find(selector), original.find(selector)
            expected = camera["native_viewpoint"]
            assert {e.tag:e.get("v") for e in source} == expected
            assert {e.tag for e in stored} == set(expected)
            for field in stored:
                before, after = field.get("v"), expected[field.tag]
                if before == after:
                    continue
                x, y = json.loads(before), json.loads(after)
                assert isinstance(x,list) and len(x)==len(y) and max(abs(a-b) for a,b in zip(x,y)) <= 2e-6
                field.set("v", after)
                fixed.append([camera["name"],field.tag,before,after])
        if fixed:
            temp = path.with_suffix(".tmp.mm")
            tree.write(temp,encoding="UTF-8",xml_declaration=True)
            raw = branch/"raw_sdk_replay.mm"
            if raw.exists():
                raise RuntimeError("Existing raw SDK replay conflict")
            shutil.copyfile(path,raw)
            os.replace(temp,path)
            changes.append(dict(branch=str(branch.relative_to(exp)),fields=fixed,raw_sha256=sha(raw),replay_sha256=sha(path)))
    if changes:
        dump(exp/"replay_camera_rounding.json",changes)


def export_floor_changes(branch):
    # The project's external SQLite supports the RTree virtual table; the embedded SDK SQLite does not.
    db = branch/"behavior.mmdb"
    with sqlite3.connect(db.as_uri()+"?mode=ro", uri=True) as conn:
        assert conn.execute("PRAGMA quick_check").fetchone() == ("ok",)
        rows = conn.execute("SELECT AgentID,FirstFrame,CurrentFloor FROM CurrentFloorStatesRTree ORDER BY FirstFrame")
        dump(branch/"archived_floor_changes.json",[[int(a),int(t),int(f)] for a,t,f in rows])


def plot_effects(exp):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    font_manager.fontManager.addfont("C:/Windows/Fonts/msyh.ttc")
    plt.rcParams.update({"font.family":"Microsoft YaHei","axes.unicode_minus":False})
    cfg = load(exp/"effective_config.json")
    fig, axes = plt.subplots(1,2,figsize=(10,4),layout="constrained",sharex=True,sharey=True)
    def arrivals(world,control):
        with (exp/world/control/"frames.csv").open() as stream:
            return [int(r["up_arrivals"])+int(r["down_arrivals"]) for r in csv.DictReader(stream)]
    for ax, (world,title) in zip(axes,[("up_first","上行请求先增多"),("down_first","下行请求先增多")]):
        base = arrivals(world,"two_way")
        ax.axhline(0,color="#68747b",lw=.9)
        ax.axvspan(0,cfg["control_s"],color="#e7eef0")
        for control,label,color in [("up_only","只上不下","#1c6986"),("down_only","只下不上","#ae5f26")]:
            line = [v-r for v,r in zip(arrivals(world,control),base)]
            ax.plot(range(len(line)),line,label=label,color=color,lw=1.9)
        ax.set_title(title)
        ax.grid(axis="y",alpha=.18)
        ax.set_xlabel("干预后时间（秒）")
        ax.spines[["top","right"]].set_visible(False)
        ax.set_xlim(0,cfg["horizon_s"])
    axes[0].set_ylabel("累计首次跨层人数相对双向基准的差（人）")
    fig.legend(*axes[0].get_legend_handles_labels(),loc="outside lower center",ncol=2,frameon=False)
    fig.savefig(exp/"paired_service_effects.png",dpi=160)
    plt.close(fig)


def closeout(exp):
    manifest = load(exp/"manifest.json")
    cfg = load(exp/"effective_config.json")
    assert load(exp/"native_closeout.json")["success"]
    assert all(sha(ROOT/name) == value for name,value in manifest["input_hashes"].items())
    paths = [Path(p).parent for p in manifest["branches"]]
    native = [load(p/"run_report.json") for p in paths]
    assert all(r["success"] and not r["issues"] and not r["observed_gate_violations"] for r in native)
    assert all(load(p/"process_report.json")["exit_code"] == 0 for p in paths)
    assert len({r["history_sha256"] for r in native}) == 1
    hashes = {sha(p/"trajectories.csv") for p in paths}
    assert len(hashes) == 1, "Unequal raw camera inputs; cannot reuse a projection"
    common = exp/"common_history"
    common.mkdir(exist_ok=True)
    reference = paths[0]/"observation_bundle.json"
    if not (common/"visibility/report.json").is_file():
        dump(common/"manifest.json", {"branches":manifest["branches"][:1]})
        command(["G:/Blender/blender.exe","--background","--python-exit-code","1","--python",
                 ROOT/"scripts/paper_b_visibility_blender.py","--","--experiment",common],common/"visibility.log")
    vis = load(common/"visibility/report.json")
    assert vis["status"] == "complete" and vis["camera_sha256"] == sha(ROOT/cfg["camera_config"])
    assert vis["scene_sha256"] == sha(Path(vis["scene"]))
    observations = verify(reference)
    assert observations["passed"] and observations["records"] > 0
    digest = sha(reference)
    assert len(vis["branches"]) == 1 and vis["branches"][0]["observation_sha256"] == digest
    env = dict(os.environ, BUND_REPO=str(ROOT), PAPER_B_EXPERIMENT=str(exp), BUND_EXPERIMENT=str(exp))
    restore_camera_rounding(exp,paths,cfg)
    args = [CONSOLE,"--project",ROOT/cfg["source_project"],"--scriptfile"]
    command(args+[ROOT/"scripts/verify_paper_b_replays_sdk.py"],exp/"replay_check.log",env)
    replay = load(exp/"replay_sdk_verification.json")
    if not replay["success"]:
        raise ValueError(replay.get("error","Native replay camera audit failed"))
    for path in paths:
        export_floor_changes(path)
    command(args+[ROOT/"scripts/audit_paper_b_bund_direction_sdk.py"],exp/"db_check.log",env)
    audit = load(exp/"database_audit.json")
    if not audit["success"]:
        raise ValueError(audit.get("error","Database audit failed"))
    rows = []
    paired = {}
    for p,r in zip(paths,native):
        world, control = p.parent.name, p.name
        evidence = audit["branches"][world+"/"+control]
        with (p/"frames.csv").open() as stream:
            frames = [{k:int(v) for k,v in record.items()} for record in csv.DictReader(stream)]
        assert [v["second"] for v in frames] == list(range(cfg["cutoff_s"],cfg["cutoff_s"]+cfg["horizon_s"]+1))
        signature = [(v["up_requests"],v["down_requests"]) for v in frames]
        assert paired.setdefault(world,signature) == signature
        assert all(v["up_requests"]+v["down_requests"] == v["up_arrivals"]+v["down_arrivals"]+
                   v["unfinished_first_trips"] for v in frames)
        assert all(v["exited"]+v["active"] == 2*cfg["initial_per_level"] for v in frames)
        assert evidence["valid_frames"] == cfg["horizon_s"]
        nmin = min(v["active"] for v in frames)
        assert nmin == r["minimum_active"] and nmin > cfg["minimum_active_exclusive"]
        selected = {side:n for phase,ch,side,n in r["physical_entries"]
                    if phase == "control" and ch == cfg["study_channel"]}
        for direction in ("up","down"):
            if control in (direction+"_only","two_way"):
                assert selected.get(direction,0) > 0, "No observed allowed-direction traffic"
            else:
                assert selected.get(direction,0) == 0, "Unexpected prohibited-direction entry"
        stats = dict(world=world, control=control, minimum_active=nmin, final_active=frames[-1]["active"],
                     exits=r["exits"], up_arrivals=r["first_level_arrivals"][0],
                     down_arrivals=r["first_level_arrivals"][1], arrivals_total=sum(r["first_level_arrivals"]),
                     rerouted=sum(r["rerouted"]), unfinished=frames[-1]["unfinished_first_trips"],
                     unfinished_person_s=sum(v["unfinished_first_trips"] for v in frames[1:]),
                     complete_native_transits=sum(i[-1] for i in r["complete_sampled_passages"]),
                     peak_cell=evidence["peak_cell_people"], exposure_person_s=evidence["occupied_cell_exposure_person_s"])
        rows.append(stats)
    ref = {row["world"]:row for row in rows if row["control"] == "two_way"}
    for row in rows:
        for metric in ("arrivals_total","up_arrivals","down_arrivals","exposure_person_s"):
            row["delta_"+metric] = row[metric]-ref[row["world"]][metric]
    with (exp/"checked_comparison.csv").open("w",newline="",encoding="utf-8-sig") as stream:
        writer = csv.DictWriter(stream,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    dump(exp/"verification.json",dict(success=True, development=True, native_runs=len(rows), minimum_active=min(r["minimum_active"] for r in rows),
         all_worlds_common_raw_history_sha256=hashes.pop(), observation_sha256=digest,
         published_records=observations["records"], cameras=observations["cameras"],
         cameras_with_visible_people=sum(v>0 for v in observations["camera_counts"].values()),
         actual_one_way_checks=True, replay_cameras_verified=len(replay["projects"]),
         common_demand_and_endpoints_within_world=True, common_observation=str(reference), results=rows))
    for name in ["summarize_paper_b_bund_direction.py","audit_paper_b_bund_direction_sdk.py"]:
        shutil.copyfile(ROOT/"scripts"/name, exp/"source_snapshot"/name)
    plot_effects(exp)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("experiment",type=Path)
    closeout(parser.parse_args().experiment.resolve())
