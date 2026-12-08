"""Distribution failures must preserve identities, inputs and uncollected output."""
from contextlib import nullcontext
import json
import os
from pathlib import Path
import shutil
import sqlite3
import sys
import subprocess
import time
import zipfile

import pytest

from crowd_control_agent.orchestration.dispatch import agent
from crowd_control_agent.orchestration.dispatch.bundle import prepare
from crowd_control_agent.orchestration.dispatch.center import Center
from crowd_control_agent.orchestration.dispatch.config import load_config
from crowd_control_agent.orchestration.dispatch.transport import Transport
from crowd_control_agent.provenance import read, sha, write


EXAMPLE = Path(__file__).resolve().parents[1] / "config/dispatch/center.example.json"


@pytest.mark.parametrize("failures", [3, 20])
def test_agent_write_retries_permission_error(tmp_path, monkeypatch, failures):
    path = tmp_path / "record.json"
    agent.write(path, {"heartbeat": 1})
    real_replace = Path.replace
    attempts, sleeps = [], []

    def replace(source, target):
        attempts.append(source)
        assert target == path
        assert agent.read(path) == {"heartbeat": 1}
        if len(attempts) <= failures:
            raise PermissionError("Access is denied")
        return real_replace(source, target)

    monkeypatch.setattr(Path, "replace", replace)
    monkeypatch.setattr(agent.time, "sleep", sleeps.append)
    if failures == 20:
        with pytest.raises(PermissionError, match="Access is denied"):
            agent.write(path, {"heartbeat": 2})
        assert agent.read(path) == {"heartbeat": 1}
        assert len(attempts) == 20
        assert sleeps == [0.05] * 19
    else:
        agent.write(path, {"heartbeat": 2})
        assert agent.read(path) == {"heartbeat": 2}
        assert len(attempts) == failures + 1
        assert sleeps == [0.05] * failures
    assert len(set(attempts)) == 1
    assert list(tmp_path.iterdir()) == [path]


@pytest.mark.parametrize("failures", [3, 10])
def test_agent_read_retries_permission_error(tmp_path, monkeypatch, failures):
    path = tmp_path / "record.json"
    value = {"heartbeat": 1}
    agent.write(path, value)
    real_read_bytes = Path.read_bytes
    attempts, sleeps = [], []

    def read_bytes(source):
        attempts.append(source)
        if len(attempts) <= failures:
            raise PermissionError("Access is denied")
        return real_read_bytes(source)

    monkeypatch.setattr(Path, "read_bytes", read_bytes)
    monkeypatch.setattr(agent.time, "sleep", sleeps.append)
    if failures == 10:
        with pytest.raises(PermissionError, match="Access is denied"):
            agent.read(path)
        assert attempts == [path] * 10
        assert sleeps == [0.02] * 9
    else:
        assert agent.read(path) == value
        assert attempts == [path] * (failures + 1)
        assert sleeps == [0.02] * failures


@pytest.fixture
def config(tmp_path):
    cfg = read(EXAMPLE)
    cfg.update(state_dir=str(tmp_path / "center"))
    n = cfg["nodes"][0]
    n.update(python=sys.executable, work_root=str(tmp_path / "node梨泰院"), engine=sys.executable)
    n["cleanup"].update(min_age_hours=0, keep_last=0)
    cfg["nodes"] = [n]
    return cfg


@pytest.fixture
def task_path(tmp_path):
    spec = read(EXAMPLE.parent / "tasks/runtime-probe.example.json")
    write(tmp_path / "job.json", {"threads": 8, "seed": 42, "model": "old", "database": "old", "receipt": "old"})
    (tmp_path / "worker.py").write_text("# worker\n")
    (tmp_path / "model.mm").write_text("model")
    spec.update(job_file="job.json", worker="worker.py", files=[{"source": "model.mm", "target": "model/Journey_Simple.mm"}],
                engine_sha256=sha(sys.executable))
    write(tmp_path / "task.json", spec)
    return tmp_path / "task.json"


def measured(**updates):
    value = {"cores": 20, "cpu_busy_fraction": 0.1, "memory_available_mb": 8000, "disk_free_mb": 50000, "native_processes": 0}
    value.update(updates)
    return value


def request(config, **updates):
    return {"center_id": config["center_id"], "node": config["nodes"][0], **updates}


def install(config, task_path):
    root = agent.owned_root(request(config))
    tid, payload, archive = prepare(task_path, task_path.parent / "bundles")
    shutil.copyfile(archive, root / "incoming" / (tid + ".zip"))
    req = request(config, task_id=tid, archive_sha256=sha(archive))
    return root, tid, payload, req


def test_example_parses_linux_paths_on_windows():
    cfg = load_config(EXAMPLE)
    assert cfg["nodes"][0]["transport"] == "local"
    assert cfg["nodes"][1]["python"] == "/usr/bin/python3"


def test_unknown_settings_rejected(tmp_path):
    cfg = read(EXAMPLE)
    cfg["nodes"][0]["memory_mbb"] = 200
    write(tmp_path / "bad.json", cfg)
    with pytest.raises(ValueError, match="Unknown"):
        load_config(tmp_path / "bad.json")


def test_password_node_and_host_port_normalization(tmp_path):
    cfg = read(EXAMPLE)
    n = cfg["nodes"][2]
    n.update(identity_file="", password_env="DISPATCH_TEST_PASSWORD", host="server.example:64313")
    write(tmp_path / "config.json", cfg)
    result = load_config(tmp_path / "config.json")["nodes"][2]
    assert result["host"] == "server.example" and result["port"] == 64313
    n["password"] = "another-source"
    write(tmp_path / "config.json", cfg)
    with pytest.raises(ValueError, match="one string password source"):
        load_config(tmp_path / "config.json")


def test_password_never_enters_remote_request_or_command(config, monkeypatch):
    node = dict(config["nodes"][0], transport="ssh", host="example", user="u", port=22,
                password="synthetic-secret-do-not-persist", identity_file="private-key-file")
    t = Transport(config, node)
    def remote(command, data, **kwargs):
        envelope = json.loads(data)
        assert "synthetic-secret-do-not-persist" not in data.decode() + command
        assert not {"password", "password_file", "password_env", "identity_file", "known_hosts_file"} & set(envelope["request"]["node"])
        return subprocess.CompletedProcess([], 0, b'{"ok":true,"value":{"test":true}}', b"")
    monkeypatch.setattr(t, "run_remote", remote)
    assert t.rpc("probe") == {"test": True}


def test_password_sources_are_resolved_only_when_connecting(config, tmp_path, monkeypatch):
    node = dict(config["nodes"][0], password_env="DISPATCH_TEST_PASSWORD")
    t = Transport(config, node)
    with pytest.raises(ValueError, match="unavailable"):
        t.password()
    monkeypatch.setenv("DISPATCH_TEST_PASSWORD", "keep whitespace ")
    assert t.password() == "keep whitespace "
    file = tmp_path / "password.txt"
    file.write_text("file secret \n", encoding="utf8")
    node.pop("password_env")
    node["password_file"] = str(file)
    assert t.password() == "file secret "


def test_password_file_transfer_uses_sftp(config, tmp_path, monkeypatch):
    from contextlib import contextmanager
    node = dict(config["nodes"][0], transport="ssh", password="synthetic")
    t = Transport(config, node)
    calls = []
    class Sftp:
        def __enter__(self): return self
        def __exit__(self, *args): pass
        def get_channel(self): return self
        def settimeout(self, value): assert value == 900
        def put(self, source, target): calls.append(("put", source, target))
        def get(self, source, target): calls.append(("get", source, target))
    class Client:
        def open_sftp(self): return Sftp()
    @contextmanager
    def client(): yield Client()
    monkeypatch.setattr(t, "password_client", client)
    monkeypatch.setattr(t, "rpc", lambda action, **kw: {"installed": action == "install"})
    t.upload(tmp_path / "bundle.zip", "a" * 64, "b" * 64)
    t.download("a" * 64, tmp_path / "result.zip")
    assert [c[0] for c in calls] == ["put", "get"]
    assert calls[0][2].endswith(".zip.part")


def test_explicit_key_auth_overrides_saved_password(config):
    node = dict(config["nodes"][0], auth_method="key", identity_file="some-key", password="saved-password")
    assert not Transport(config, node).uses_password()


@pytest.mark.parametrize("metrics,reason", [
    ({"native_processes": 2}, "capacity"), ({"cores": 2}, "CPU"),
    ({"memory_available_mb": 2050}, "RAM"), ({"disk_free_mb": 4200}, "disk"),
    ({"cpu_busy_fraction": 0.99}, "CPU busy"),
])
def test_resources_gate_without_changing_threads(config, task_path, metrics, reason):
    _, task, _ = prepare(task_path, task_path.parent / "bundles")
    assert reason in agent.rejection(config["nodes"][0], task, measured(**metrics))
    assert task["job"]["threads"] == task["resources"]["threads"] == 8


def test_local_native_count_one_is_allowed(config, task_path):
    _, task, _ = prepare(task_path, task_path.parent / "bundles")
    assert agent.rejection(config["nodes"][0], task, measured(native_processes=1)) is None
    remote = dict(config["nodes"][0], transport="ssh")
    assert "capacity" in agent.rejection(remote, task, measured(native_processes=1))


def test_identity_preserves_inputs_and_detects_changes(config, task_path):
    center = Center(config)
    a = center.submit(task_path)
    assert center.submit(task_path)["task_id"] == a["task_id"]
    original = read(task_path.parent / "job.json")
    original["seed"] = 43
    write(task_path.parent / "job.json", original)
    assert center.submit(task_path)["task_id"] != a["task_id"]
    original["threads"] = 4
    write(task_path.parent / "job.json", original)
    with pytest.raises(ValueError, match="thread count"):
        center.submit(task_path)


def test_cohort_disallows_thread_or_runtime_change(config, task_path):
    center = Center(config)
    center.submit(task_path)
    spec = read(task_path)
    spec["runtime_group"] = "wine-other"
    write(task_path, spec)
    with pytest.raises(ValueError, match="Registered content changed"):
        center.submit(task_path)


def test_node_cannot_be_redirected_after_binding(config):
    center = Center(config)
    center.bind(config["nodes"][0])
    changed = dict(config["nodes"][0], work_root="C:/somewhere/else")
    with pytest.raises(ValueError, match="Registered content changed"):
        center.bind(changed)


def test_zip_traversal_and_case_collision_rejected(tmp_path):
    for names in (("../outside",), ("same", "SAME")):
        archive = tmp_path / "bad.zip"
        with zipfile.ZipFile(archive, "w") as z:
            for name in names:
                z.writestr(name, "payload")
        target = tmp_path / str(len(names))
        target.mkdir()
        with pytest.raises(ValueError):
            agent.unpack(archive, target, 10)
    assert not (tmp_path / "outside").exists()


def test_start_is_idempotent_and_checks_hash(config, task_path, monkeypatch):
    root, tid, payload, req = install(config, task_path)
    monkeypatch.setattr(agent, "resources", lambda _: measured())
    starts = []
    monkeypatch.setattr(agent.subprocess, "Popen", lambda *a, **kw: starts.append(a))
    with pytest.raises(ValueError, match="SHA-256"):
        agent.start(dict(req, archive_sha256="0" * 64), root)
    assert agent.start(req, root)["state"] == "STARTING"
    assert agent.start(req, root)["state"] == "STARTING"
    assert len(starts) == 1


@pytest.mark.skipif(os.name != "nt", reason="Windows scheduled task launcher")
def test_remote_windows_launcher_uses_passwordless_scheduled_task(config, task_path, monkeypatch):
    root, tid, payload, req = install(config, task_path)
    monkeypatch.setattr(agent, "resources", lambda _: measured())
    monkeypatch.setattr(agent.subprocess, "Popen", lambda *args, **kw: None)
    record = agent.start(req, root)
    req["node"]["transport"] = "ssh"
    scripts = []
    monkeypatch.setattr(agent, "powershell", lambda script: scripts.append(script))
    agent.launch_supervisor(req, root / "jobs" / tid, record)
    assert record["launcher"] == "scheduled_task"
    assert "-LogonType S4U" in scripts[0] and "Start-ScheduledTask" in scripts[0]
    assert "Set-ScheduledTask" in scripts[0] and "-Password" not in scripts[0]
    assert read(agent.record_path(root, tid))["scheduled_task"].startswith("CCDispatch-")


def test_resume_start_releases_worker_lock_and_rejects_running(config, task_path, monkeypatch):
    root, tid, payload, req = install(config, task_path)
    monkeypatch.setattr(agent, "resources", lambda _: measured())
    monkeypatch.setattr(agent.subprocess, "Popen", lambda *args, **kw: None)
    agent.start(req, root)
    calls = []
    def launch(*args):
        with agent.lock(root / "locks/worker.lock"):
            calls.append(True)
    monkeypatch.setattr(agent, "launch_supervisor", launch)
    assert agent.rpc(dict(req, action="resume-start"))["state"] == "STARTING"
    record = read(agent.record_path(root, tid))
    record["state"] = "RUNNING"
    write(agent.record_path(root, tid), record)
    with pytest.raises(ValueError, match="not entered RUNNING"):
        agent.rpc(dict(req, action="resume-start"))
    assert calls == [True]


def test_uncertain_start_stays_assigned_to_same_node(config, task_path, monkeypatch):
    center = Center(config)
    center.submit(task_path)
    events = []
    class Fake:
        def rpc(self, action, **kwargs):
            events.append(action)
            if action == "probe":
                return {"records": [], "resources": measured(), "workdir_mb": 0}
            if action == "start":
                raise TimeoutError("SSH response lost after remote start")
            if action == "status":
                return {"state": "RUNNING", "heartbeat": time.time()}
        def upload(self, *args):
            events.append("upload")
    monkeypatch.setattr(center, "transport", lambda _: Fake())
    center.tick()
    saved = center.tasks()[0]
    assert saved["state"] == "ASSIGNED" and saved["node"] == "local-windows"
    center.tick()
    assert center.tasks()[0]["state"] == "RUNNING"
    assert events.count("start") == events.count("upload") == 1


def test_stale_heartbeat_blocks_reassignment(config, task_path, monkeypatch):
    center = Center(config)
    r = center.submit(task_path)
    r.update(node="local-windows", state="RUNNING")
    center.save(r)
    class Fake:
        def rpc(self, action, **kwargs):
            assert action == "status"
            return {"state": "RUNNING", "heartbeat": time.time() - 600}
    monkeypatch.setattr(center, "transport", lambda _: Fake())
    center.tick()
    assert center.tasks()[0]["state"] == "UNKNOWN"


def test_cancel_only_unassigned_tasks(config, task_path):
    center = Center(config)
    r = center.submit(task_path)
    assert center.cancel(r["task_id"])["state"] == "CANCELLED"
    r.update(state="ASSIGNED", node="local-windows")
    center.save(r)
    with pytest.raises(ValueError, match="unassigned"):
        center.cancel(r["task_id"])


def test_distinct_cohorts_fill_distinct_nodes(config, task_path, monkeypatch):
    second = dict(config["nodes"][0], id="node-2", work_root=str(task_path.parent / "second"))
    config["nodes"].append(second)
    center = Center(config)
    first = center.submit(task_path)
    spec = read(task_path)
    spec.update(label="another-task", cohort="another-cohort")
    write(task_path, spec)
    center.submit(task_path)
    class Fake:
        def rpc(self, action, **kwargs):
            if action == "probe":
                return {"records": [], "resources": measured(), "workdir_mb": 0}
            assert action == "start"
            return {"state": "STARTING"}
        def upload(self, *args):
            pass
    monkeypatch.setattr(center, "transport", lambda _: Fake())
    center.tick()
    assert {r["node"] for r in center.tasks()} == {"local-windows", "node-2"}


def test_submission_during_network_call_is_not_locked_out(config, task_path, monkeypatch):
    center = Center(config)
    center.submit(task_path)
    spec = read(task_path)
    spec.update(label="submitted-while-dispatching", cohort="new-cohort")
    write(task_path, spec)
    class Fake:
        def rpc(self, action, **kwargs):
            if action == "probe":
                return {"records": [], "resources": measured(), "workdir_mb": 0}
            return {"state": "STARTING"}
        def upload(self, *args):
            center.submit(task_path)
    monkeypatch.setattr(center, "transport", lambda _: Fake())
    center.tick()
    assert {r["state"] for r in center.tasks()} == {"STARTING", "QUEUED"}


def test_engine_hash_mismatch_produces_failed_receipt(config, task_path, monkeypatch):
    root, tid, payload, req = install(config, task_path)
    monkeypatch.setattr(agent, "resources", lambda _: measured())
    monkeypatch.setattr(agent.subprocess, "Popen", lambda *a, **kw: None)
    agent.start(req, root)
    changed = Path(config["nodes"][0]["work_root"]) / "changed-engine.exe"
    changed.write_bytes(b"changed installation")
    req["node"]["engine"] = str(changed)
    monkeypatch.setattr(agent, "host_capacity", lambda _: nullcontext())
    agent.execute(req)
    remote = read(agent.record_path(root, tid))
    assert remote["state"] == "FAILED" and "engine SHA-256" in remote["error"]
    assert Path(remote["result_path"]).exists()


def test_cleanup_never_deletes_unacknowledged_or_outside(config, tmp_path):
    root = agent.owned_root(request(config))
    outside = tmp_path / "keep-me.txt"
    outside.write_text("original model")
    tid = "a" * 64
    folder = root / "jobs" / tid
    folder.mkdir()
    (folder / "data").write_text("output")
    rec = {"task_id": tid, "state": "SUCCEEDED", "finished": time.time() - 100, "acknowledged": False}
    write(agent.record_path(root, tid), rec)
    assert not agent.cleanup(request(config, apply=True), root)["candidates"]
    rec["acknowledged"] = True
    write(agent.record_path(root, tid), rec)
    assert agent.cleanup(request(config), root)["candidates"] and folder.exists()
    agent.cleanup(request(config, apply=True), root)
    assert not folder.exists() and outside.read_text() == "original model"
    assert read(agent.record_path(root, tid))["cleaned"]


def test_unmarked_directory_is_not_adopted(config):
    root = Path(config["nodes"][0]["work_root"])
    root.mkdir()
    (root / "existing.mm").write_text("original")
    with pytest.raises(ValueError, match="unmarked"):
        agent.owned_root(request(config))


def test_local_rpc_uses_real_subprocess(config):
    result = Transport(config, config["nodes"][0]).rpc("probe")
    assert result["resources"]["cores"] > 0
    assert result["engine_exists"]


def test_worker_and_verified_collection(config, task_path, monkeypatch):
    center = Center(config)
    central = center.submit(task_path)
    root, tid, task, req = install(config, task_path)
    monkeypatch.setattr(agent, "resources", lambda _: measured())
    monkeypatch.setattr(agent.subprocess, "Popen", lambda *a, **kw: None)
    agent.start(req, root)
    monkeypatch.setattr(agent, "host_capacity", lambda _: nullcontext())
    class Process:
        pid = 42
        returncode = 0
        def poll(self):
            return 0
    def launch(args, node, **kwargs):
        job = read(kwargs["env"]["MASSMOTION_RUNTIME_PROBE_JOB"])
        assert job["threads"] == 8 and job["seed"] == 42
        with sqlite3.connect(job["database"]) as db:
            db.execute("create table evidence (value integer)")
        write(job["receipt"], {"success": True})
        return Process()
    monkeypatch.setattr(agent, "launch", launch)
    agent.execute(req)
    remote = read(agent.record_path(root, tid))
    assert remote["state"] == "SUCCEEDED"
    central.update(node="local-windows")
    class TransportFake:
        def download(self, task_id, path):
            shutil.copyfile(remote["result_path"], path)
        def rpc(self, action, **values):
            assert action == "ack"
            assert (center.root / "results" / tid / "collection.json").exists()
            return agent.rpc(request(config, action=action, **values))
    center.collect(central, remote, TransportFake())
    assert read(agent.record_path(root, tid))["acknowledged"]
    assert central["acknowledged"]
    assert read(Path(central["collection"]["output"]) / "effective-job.json")["seed"] == 42


def test_corrupt_download_never_acknowledges(config, task_path):
    center = Center(config)
    record = center.submit(task_path)
    class Corrupt:
        def download(self, task_id, destination):
            destination.write_bytes(b"truncated transfer")
        def rpc(self, *args, **kw):
            pytest.fail("Must not acknowledge corrupt output")
    with pytest.raises(ValueError, match="archive hash mismatch"):
        center.collect(record, {"result_sha256": "0" * 64, "result_bytes": 18}, Corrupt())


def test_shared_local_slots_honor_existing_orchestrator_locks(config, tmp_path, monkeypatch):
    from crowd_control_agent.provenance import exclusive
    monkeypatch.setattr(agent.tempfile, "gettempdir", lambda: str(tmp_path))
    base = tmp_path / "crowd-control-agent-massmotion-capacity"
    with exclusive(base / "native-console-0"):
        with agent.host_capacity(config["nodes"][0]):
            pass
        with exclusive(base / "native-console-1"):
            with pytest.raises(RuntimeError, match="slots occupied"):
                with agent.host_capacity(config["nodes"][0]):
                    pytest.fail("Third local simulation must not start")


@pytest.mark.skipif(os.name != "nt", reason="PowerShell native invocation on Windows")
def test_windows_ssh_command_encoding_and_stdin(config, monkeypatch):
    node = dict(config["nodes"][0], transport="ssh", host="unused", user="unused", port=22, identity_file="unused")
    real_run = subprocess.run
    def run(command, **kwargs):
        assert command[0] == "ssh" and "StrictHostKeyChecking=yes" in command
        return real_run(command[-1], **kwargs)
    monkeypatch.setattr(subprocess, "run", run)
    assert Transport(config, node).rpc("probe")["engine_exists"]


def test_tampered_existing_bundle_is_not_reused(task_path):
    tid, payload, archive = prepare(task_path, task_path.parent / "bundles")
    with zipfile.ZipFile(archive, "w") as z:
        z.writestr("task.json", json.dumps(payload))
    with pytest.raises(ValueError, match="modified"):
        prepare(task_path, archive.parent)


def test_cleanup_rejects_link_to_external_files(config, tmp_path):
    root = agent.owned_root(request(config))
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "model.mm").write_text("protected")
    tid = "b" * 64
    folder = root / "jobs" / tid
    folder.mkdir()
    try:
        (folder / "escape").symlink_to(outside, target_is_directory=True)
    except OSError:
        pytest.skip("Symlink privilege unavailable")
    write(agent.record_path(root, tid), {"task_id": tid, "state": "SUCCEEDED", "finished": 1, "acknowledged": True})
    with pytest.raises(ValueError, match="Links"):
        agent.cleanup(request(config, apply=True), root)
    assert (outside / "model.mm").read_text() == "protected"


def test_tick_starts_next_task_before_downloading_succeeded_result(config, task_path, tmp_path, monkeypatch):
    center = Center(config)
    first = center.submit(task_path)
    spec = read(task_path)
    spec.update(label="next-in-cohort")
    write(task_path, spec)
    second = center.submit(task_path)
    first.update(state="RUNNING", node="local-windows")
    center.save(first)

    # Build a valid result archive for `first`.
    out_dir = tmp_path / "fake_out"
    out_dir.mkdir()
    write(out_dir / "dispatch-receipt.json", {"task_id": first["task_id"], "state": "SUCCEEDED"})
    manifest = agent.files_in(out_dir)
    archive = tmp_path / "first-result.zip"
    with zipfile.ZipFile(archive, "w") as z:
        z.writestr("manifest.json", json.dumps(manifest, sort_keys=True))
        for name in manifest:
            z.write(out_dir / name, "output/" + name)
    result_sha, result_bytes = sha(archive), archive.stat().st_size

    events = []
    class Fake:
        def rpc(self, action, **kwargs):
            events.append((action, kwargs.get("task_id")))
            if action == "status":
                return {"state": "SUCCEEDED", "result_sha256": result_sha, "result_bytes": result_bytes}
            if action == "probe":
                return {"records": [{"task_id": first["task_id"], "state": "SUCCEEDED", "acknowledged": False}],
                        "resources": measured(), "workdir_mb": 100}
            if action == "start":
                return {"state": "STARTING"}
            if action == "ack":
                return {"acknowledged": True}
            raise AssertionError(action)
        def upload(self, source, task_id, archive_sha256):
            events.append(("upload", task_id))
        def download(self, task_id, destination):
            events.append(("download", task_id))
            shutil.copyfile(archive, destination)

    monkeypatch.setattr(center, "transport", lambda _: Fake())
    center.tick()
    actions = [a for a, _ in events]
    assert actions == ["status", "probe", "upload", "start", "download", "ack"]
    by_id = {r["task_id"]: r for r in center.tasks()}
    assert by_id[first["task_id"]]["state"] == "SUCCEEDED" and by_id[first["task_id"]]["acknowledged"] is True
    assert by_id[second["task_id"]]["state"] == "STARTING" and by_id[second["task_id"]]["node"] == "local-windows"
