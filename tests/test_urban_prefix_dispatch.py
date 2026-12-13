"""Prefix calibration uses only mocked dispatch nodes and synthetic native evidence."""

from argparse import Namespace
from collections import Counter
import csv
import gzip
from pathlib import Path
import shutil
import sqlite3
from tempfile import TemporaryDirectory

import pytest

from crowd_control_agent import cli
from crowd_control_agent.experiments import urban_prefix_calibration as prefix
from crowd_control_agent.orchestration.dispatch.center import Center
from crowd_control_agent.orchestration.dispatch.transport import Transport
from crowd_control_agent.provenance import digest, read, sha, write
from crowd_control_agent.simulation import resident_placement, urban_gate1
from crowd_control_agent.simulation.urban_control_geometry import compile_layout


ROOT = Path(__file__).resolve().parents[1]
PRESET = "paper_b_itaewon_v2_1_prefix_cal"
PRESETS = ROOT/"config/experiments/presets"
BENCHMARK = "paper_b_urban_prefix_calibration"


@pytest.fixture(autouse=True)
def no_native_or_transport(monkeypatch):
    def forbidden(*args, **kwargs):
        pytest.fail("Test must not launch MassMotion or contact a dispatch node")

    monkeypatch.setattr(urban_gate1, "run_trial", forbidden)
    monkeypatch.setattr(resident_placement, "run_prepared", forbidden)
    monkeypatch.setattr(Transport, "rpc", forbidden)
    monkeypatch.setattr(Transport, "upload", forbidden)
    monkeypatch.setattr(Transport, "download", forbidden)


@pytest.mark.parametrize("stage", ["collect", "plan", "evaluate", "verify", "run", "register"])
def test_cli_prefix_dispatch_stage(stage, monkeypatch, capsys):
    called = []
    path = ROOT/"mock-center.json"
    monkeypatch.setattr(prefix, "command", lambda args, preset: called.append((args.dispatch_config, preset["benchmark"])))
    argv = [stage, "--workspace", str(ROOT), "--preset", PRESET, "--dispatch-config", str(path)]
    if stage in ("evaluate", "verify"):
        argv += ["--reference", "release.json"]
    if stage == "collect":
        cli.main(argv)
        assert called == [(path, BENCHMARK)]
    else:
        with pytest.raises(SystemExit) as error:
            cli.main(argv)
        assert error.value.code == 2 and "--dispatch-config" in capsys.readouterr().err
        assert not called


@pytest.mark.parametrize(("stage", "benchmark", "allowed"), [
    ("run", "paper_b_native_dual_track_bank_v2", True),
    ("run", "paper_b_track_b_regime_probe", True),
    ("collect", "paper_b_native_dual_track_bank_v2", False),
    ("collect", "paper_b_track_b_regime_probe", False),
    ("run", "unsupported", False),
    ("collect", "unsupported", False),
])
def test_other_cli_dispatch_routes(stage, benchmark, allowed, monkeypatch, tmp_path, capsys):
    from crowd_control_agent.experiments import native_dual_track_bank, track_b_regime_probe

    write(tmp_path/"config/experiments/presets/test.json", {"benchmark": benchmark})
    called = []
    for module in (native_dual_track_bank, track_b_regime_probe):
        monkeypatch.setattr(module, "command", lambda args, preset: called.append(preset["benchmark"]))
    argv = [stage, "--workspace", str(tmp_path), "--preset", "test", "--dispatch-config", "center.json"]
    if allowed:
        cli.main(argv)
        assert called == [benchmark]
    else:
        with pytest.raises(SystemExit) as error:
            cli.main(argv)
        assert error.value.code == 2 and "--dispatch-config" in capsys.readouterr().err
        assert not called


def _rows(path, header, rows, *, compressed=False):
    opener = gzip.open if compressed else Path.open
    with opener(path, "wt", encoding="utf8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(header.split(","))
        writer.writerows(rows)


def _native_products(out, job, cameras):
    """Supply mutually consistent CSV, SQLite and camera evidence to the real auditors."""
    out.mkdir(parents=True)
    roster = job["roster"]
    end = job["issue_frame"]
    issue = end // job["fps"]
    count_at = Counter(p["arrival_frame"] + 1 for p in roster)
    _rows(out/"events.csv", "event,frame,roster_index,from,agent_id",
          [("initial" if p["initial"] else "enter", p["arrival_frame"]+1, i, p["origin"], i+1)
           for i, p in enumerate(roster)])
    present = 0
    ledger = []
    for frame in range(1, end+1):
        present += count_at[frame]
        ledger.append((frame, present, 0, 0, 0, present, 0, 0, 0))
    _rows(out/"ledger.csv", "frame,desired,removed_error,residual,outside,A,B,C,departed", ledger)
    plan = job.get("resident_plan")
    assigned = [row for rows in plan["assignments"].values() for row in rows] if plan else []
    _rows(out/"trajectories.csv.gz", "frame,roster_index,object,x_m,y_m,z_m,activity",
          [(frame, *row, "voluntary_dwell") for frame in (1, end) for row in assigned], compressed=True)
    with sqlite3.connect(out/"people.mmdb") as db:
        db.execute("CREATE TABLE AgentLifetimes (AgentID, FirstFrame, LastFrame)")
        db.executemany("INSERT INTO AgentLifetimes VALUES (?, ?, ?)",
                       [(i+1, p["arrival_frame"], end-1) for i, p in enumerate(roster)])
    db.close()
    packet = {"issue_time": issue, "observations": [
        {"camera": camera, "observed_at": issue-4, "available_at": issue-2,
         "occupancy_people": 10 + len(assigned)//5 + job["seed"]%5,
         "forward_crossings_people": 3, "reverse_crossings_people": 1} for camera in cameras]}
    write(out/"observations.json", packet)
    write(out/"gate1_receipt.json", {
        "history_id": job["history_id"], "seed": job["seed"], "success": True, "simulation_threads": 8,
        "roster_sha256": job["roster_sha256"], "sqlite_quick_check": "ok", "max_mass_residual": 0,
        "pending_at_initial_frame": 0, "exit_errors": 0, "desired_arrivals": len(roster),
        "born": len(roster), "departed": 0, "resident_plan_sha256": digest(plan),
        "native_preparation_frames": 0, "database_issue_frame_index": end-1,
        "public_observation_sha256": sha(out/"observations.json"), "public_observation_rows": len(cameras),
        "preissue_state_sha256": digest(assigned),
    })
    (out/"UrbanODLog.txt").write_text("Threading initialized with a maximum of 8 threads\n", encoding="utf8")
    (out/"console.log").write_text("mock native console\n", encoding="utf8")


def test_versioned_dispatch_interrupt_retry_resume_evaluate_and_verify(monkeypatch):
    preset = read(PRESETS/(PRESET+".json"))
    scene = read(ROOT/preset["scene_config"])
    cameras = {sensor["id"] for sensor in scene["observations"]["public_sensors"]}
    layout_path = ROOT/"config/experiments/scenes/itaewon_gate2_layout.json"
    layout = compile_layout(read(ROOT/scene["geometry"]), read(layout_path))
    # Keep the branch paths below the production native path-length cap even
    # when pytest's own temporary base lives under a long Windows user path.
    (ROOT/"tmp").mkdir(exist_ok=True)
    with TemporaryDirectory(dir=ROOT/"tmp", prefix="pd") as directory:
        base = Path(directory)
        archive = base/"ctrl"
        model = archive/"model/controls.mm"
        model.parent.mkdir(parents=True)
        shutil.copyfile(ROOT/scene["model"], model)
        write(model.parent/"build_files.json", {model.name: sha(model)})
        write(archive/"release.json", {"layout": layout, "native_threads": 8, "layout_sha256": sha(layout_path)})
        overlay = base/"overlay.json"
        write(overlay, {"native_archive": str(archive)})
        engine = base/"mock-engine"
        engine.write_bytes(b"engine identity only")
        config = base/"dispatch.json"
        cfg = read(ROOT/"config/dispatch/center.example.json")
        cfg["state_dir"] = str(base/"q")
        local, ssh = cfg["nodes"][:2]
        local.update(enabled=True, engine=str(engine), runtime_group=ssh["runtime_group"])
        ssh.update(enabled=True)
        cfg["nodes"] = [local, ssh, dict(ssh, id="second", runtime_group="alternative")]
        write(config, cfg)

        submitted, ticks = [], []
        class MockCenter(Center):
            def __init__(self, config):
                super().__init__(config)
                assert not self.nodes[local["id"]]["enabled"]
                assert self.root.parent == Path(cfg["state_dir"])

            def submit(self, spec_path):
                spec = read(spec_path)
                record = super().submit(spec_path)
                job = read(spec["job_file"])
                assert job["collection_role"] == "calibration_prefix"
                assert job["duration_frames"] == job["issue_frame"] == 180 * job["fps"]
                assert job["resident_plan_sha256"] == digest(job["resident_plan"])
                assert Path(spec["worker"]).name == "resident_placement_sdk.py"
                assert record["task"]["files"]["model/controls.mm"]["sha256"] == job["model_sha256"] == sha(model)
                assert set(spec["required_outputs"]) == {*urban_gate1.PRODUCTS, "gate1_receipt.json", "UrbanODLog.txt"}
                assert spec["engine_sha256"] == sha(engine)
                submitted.append(record)
                return record

            def tick(self):
                ticks.append(len(submitted))
                if len(ticks) == 2:
                    raise KeyboardInterrupt
                queued = [r for r in self.tasks() if r["state"] == "QUEUED"]
                for index, record in enumerate(queued):
                    node = next(n for n in self.nodes.values()
                                if n["enabled"] and n["runtime_group"] == record["task"]["runtime_group"])
                    record.update(node=node["id"], acknowledged=True)
                    if len(ticks) == 1 and index == 1:
                        record.update(state="FAILED", error="CPU busy")
                    else:
                        task = record["task"]
                        result = base/"r"/record["task_id"][:12]
                        _native_products(result, task["job"], cameras)
                        write(result/"runtime.json", {"task_id": record["task_id"], "node_id": node["id"],
                              "runtime_group": node["runtime_group"], "engine_sha256": task["engine_sha256"],
                              "resources_requested": task["resources"], "resources_before": {"native_processes": 0},
                              "started": 10.0})
                        record.update(state="SUCCEEDED", collection={"output": str(result)},
                                      remote={"exit_code": 0, "finished": 11.0})
                    self.save(record)
                    if len(ticks) == 1 and index == 1:
                        break

        monkeypatch.setattr(prefix, "Center", MockCenter)
        monkeypatch.setattr(prefix.time, "sleep", lambda _: None)
        out = base/"o"
        folder = out/preset["id"]
        release = folder/"release.json"

        def run(stage, dispatch=None):
            return prefix.command(Namespace(stage=stage, workspace=ROOT, out=out, config=overlay, workers=None,
                                  bank_dir=None, initializer=None, assessment=None, policy=None, reference=release,
                                  dispatch_config=dispatch), preset)

        assert run("register")["native_prefix_jobs"] == 40
        sealed = sha(release)
        plans = read(release)["plans"]
        with pytest.raises(KeyboardInterrupt):
            run("collect", config)
        assert len(submitted) == 41
        (first_launch,) = folder.glob("native/*/*/*/gate1_launch.json")
        first_hash = sha(first_launch)
        partial = next(folder/key for key in plans if folder/key != first_launch.parent)
        partial.mkdir(parents=True)
        (partial/"people.mmdb").write_bytes(b"incomplete local database")
        (partial/"people.mmdb-wal").write_bytes(b"abandoned SQLite journal")
        assert run("collect", config)["collected"] == 40
        assert sha(first_launch) == first_hash
        assert not (partial/"people.mmdb-wal").exists()
        (abandoned,) = partial.glob("prior-*/people.mmdb-wal")
        assert abandoned.read_bytes() == b"abandoned SQLite journal"
        assert len(submitted) == 41
        assert {r["task"]["runtime_group"] for r in submitted} == {ssh["runtime_group"], "alternative"}
        state = read(folder/"dispatch_state.json")
        assert state["registration_sha256"] == digest(read(release))
        assert set(state["branches"]) == set(plans)
        retries = [a for a in state["branches"].values() if len(a) > 1]
        assert len(retries) == 1 and len(retries[0]) == 2 and retries[0][0]["error"] == "CPU busy"
        for key, job_hash in plans.items():
            branch = folder/key
            assert digest(read(branch/"gate1_job.json")) == job_hash
            assert read(branch/"resident_start.json")["quality_passed"] is True
            process = read(branch/"gate1_process.json")
            assert process["threads"] == 8 and process["exit_code"] == 0
            assert process["dispatch_node"] in (ssh["id"], "second")
            assert state["branches"][key][-1]["launch_sha256"] == sha(branch/"gate1_launch.json")
        hashes = {key: sha(folder/key/"gate1_launch.json") for key in plans}
        assert run("collect", config)["collected"] == 40
        assert len(submitted) == 41 and len(ticks) == 3
        assert run("collect")["collected"] == 40  # Local resume also recognizes remote seals.
        evaluated = run("evaluate")
        assert evaluated["robustness_cases"] == 40 * 3 * (1 + len(cameras))
        assert run("verify") == evaluated
        assert sha(release) == sealed and hashes == {key: sha(folder/key/"gate1_launch.json") for key in plans}

        # Simulate independently re-sealed but invalid evidence; hashes alone
        # must not allow a bad process, resident audit, job, or public packet.
        branch = first_launch.parent
        job = read(branch/"gate1_job.json")
        gate = read(first_launch)
        products = read(branch/"gate1_files.json")
        local_process = {"threads": 8, "exit_code": 0, "other_console_pids_at_start": [17]}
        remote_process = read(branch/"gate1_process.json")
        write(branch/"gate1_process.json", local_process)
        write(first_launch, {**gate, "gate1_process.json": sha(branch/"gate1_process.json")})
        prefix.verify_prefix(branch, job, 180, cameras)
        packet = read(branch/"observations.json")
        packet["observations"][0]["available_at"] = 181
        for name, broken, error in (
            ("gate1_process.json", {**local_process, "other_console_pids_at_start": [17, 18]}, "resource protocol"),
            ("gate1_process.json", {**remote_process, "runtime": {**remote_process["runtime"],
              "resources_before": {"native_processes": 2}}}, "resource protocol"),
            ("gate1_process.json", {**remote_process, "exit_code": 1}, "resource protocol"),
            ("gate1_process.json", {**local_process, "threads": 6}, "resource protocol"),
            ("resident_start.json", {"quality_passed": False}, "resident placement"),
            ("gate1_job.json", {**job, "seed": job["seed"]+1}, "Changed native prefix job"),
            ("observations.json", packet, "Invalid or duplicate public observation"),
        ):
            path = branch/name
            prior = path.read_bytes()
            write(path, broken)
            if name in products:
                write(branch/"gate1_files.json", {**products, name: sha(path)})
                name = "gate1_files.json"
            with pytest.raises(ValueError, match=error):
                write(first_launch, {**gate, name: sha(branch/name),
                                     "gate1_process.json": sha(branch/"gate1_process.json")})
                prefix.verify_prefix(branch, job, 180, cameras)
            path.write_bytes(prior)
            write(branch/"gate1_files.json", products)


def test_pre_dispatch_release_preserves_driver_and_other_frozen_hashes(tmp_path):
    driver = "src/crowd_control_agent/experiments/urban_prefix_calibration.py"
    legacy = {"base_commit": "previous", "sources": {driver:
              "268cfa7aca05a7fa4c7e1c750bbcc557f700f155f76a7ce747a860b76e703b13", "worker": "same"},
              "plans": {"case": "registered digest"}}
    expected = {**legacy, "base_commit": "current", "sources": {driver: "current driver", "worker": "same"}}
    path = tmp_path/"release.json"
    write(path, legacy)
    before = sha(path)
    assert prefix._registered_contract(path, expected, driver) == legacy
    assert sha(path) == before
    for changed in ({**expected, "plans": {"case": "different"}},
                    {**expected, "sources": {**expected["sources"], "worker": "different"}}):
        with pytest.raises(ValueError, match="Register this version"):
            prefix._registered_contract(path, changed, driver)
