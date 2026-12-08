"""Standalone Python 3.11+ node agent; copied unchanged to SSH nodes.

Only this file is needed on a node. RPC runs as the configured account, never as
a service administrator. All simulation paths belong to one marked work root.
"""
from contextlib import contextmanager, ExitStack
import base64
import copy
import csv
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import signal
import sqlite3
import subprocess
import sys
import tempfile
import time
import zipfile


MAGIC = "crowd-control-dispatch-v1"
TERMINAL = {"SUCCEEDED", "FAILED"}


def read(path):
    path = Path(path)
    for attempt in range(10):
        try:
            data = path.read_bytes()
            break
        except PermissionError:
            if attempt == 9:
                raise
            time.sleep(0.02)
    return json.loads(data)


def write(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        temp = Path(f.name)
        f.write(json.dumps(value, ensure_ascii=False, sort_keys=True, allow_nan=False).encode("utf8"))
        f.flush()
        os.fsync(f.fileno())
    try:
        # Windows readers or antivirus may briefly deny atomic replacement.
        for attempt in range(20):
            try:
                temp.replace(path)
                break
            except PermissionError:
                if attempt == 19:
                    raise
                time.sleep(0.05)
    finally:
        temp.unlink(missing_ok=True)


def sha(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def digest(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True,
                                    separators=(",", ":"), allow_nan=False).encode("utf8")).hexdigest()


def relative(value):
    p = PurePosixPath(value)
    if not value or p.is_absolute() or ".." in p.parts or "\\" in value or ":" in value:
        raise ValueError("Unsafe relative path")
    return p


def safe(root, value):
    root = Path(root).resolve()
    path = root.joinpath(*relative(value).parts)
    # Reject junctions/reparse points as well as symlinks on Windows.
    for part in (path, *path.parents):
        if part == root:
            break
        if part.is_symlink() or (part.exists() and getattr(part.lstat(), "st_file_attributes", 0) & 0x400):
            raise ValueError("Links/reparse points are not allowed in owned paths")
    if not path.resolve().is_relative_to(root):
        raise ValueError("Path escaped the owned directory")
    return path


def owned_root(request):
    raw = Path(request["node"]["work_root"])
    if not raw.is_absolute() or len(raw.parts) < 3:
        raise ValueError("Use an absolute dedicated work directory")
    for part in (raw, *raw.parents):
        if part.is_symlink() or (part.exists() and getattr(part.lstat(), "st_file_attributes", 0) & 0x400):
            raise ValueError("Work root cannot traverse a link")
    root = raw.resolve()
    if root == Path.home().resolve():
        raise ValueError("Home cannot be a work root")
    expected = {"format": MAGIC, "center": request["center_id"], "node": request["node"]["id"]}
    marker = root / ".hub-root.json"
    root.mkdir(parents=True, exist_ok=True)
    if not marker.exists():
        if any(root.iterdir()):
            raise ValueError("Refusing an unmarked nonempty work root")
        write(marker, expected)
    if read(marker) != expected:
        raise ValueError("Work root belongs to another center/node")
    for name in ("jobs", "records", "incoming", "agents", "locks"):
        safe(root, name).mkdir(exist_ok=True)
    return root


@contextmanager
def lock(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a+b") as f:
        f.seek(0)
        try:
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            raise RuntimeError("Node capacity is locked") from exc
        yield


def record_path(root, task_id):
    if not re.fullmatch("[0-9a-f]{64}", task_id):
        raise ValueError("Invalid task id")
    return safe(root, "records/" + task_id + ".json")


def records(root):
    return [read(safe(root, "records/" + p.name)) for p in (root / "records").glob("*.json")]


def cpu_sample():
    if os.name == "nt":
        import ctypes
        idle, kernel, user = (ctypes.c_ulonglong() for _ in range(3))
        if not ctypes.windll.kernel32.GetSystemTimes(ctypes.byref(idle), ctypes.byref(kernel), ctypes.byref(user)):
            raise OSError("GetSystemTimes failed")
        return idle.value, kernel.value + user.value
    parts = [int(x) for x in Path("/proc/stat").read_text().splitlines()[0].split()[1:9]]
    return parts[3] + parts[4], sum(parts)


def resources(root):
    if os.name == "nt":
        import ctypes
        class Memory(ctypes.Structure):
            _fields_ = [("length", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [
                (name, ctypes.c_ulonglong) for name in ("total", "avail", "page", "avail_page", "virtual", "avail_virtual", "extended")]
        mem = Memory()
        mem.length = ctypes.sizeof(mem)
        if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(mem)):
            raise OSError("GlobalMemoryStatusEx failed")
        total, available = mem.total, mem.avail
        cores = os.cpu_count() or 1
    else:
        info = dict(line.split(":", 1) for line in Path("/proc/meminfo").read_text().splitlines())
        total, available = (int(info[k].split()[0]) * 1024 for k in ("MemTotal", "MemAvailable"))
        cores = len(os.sched_getaffinity(0))
        # Respect the common cgroup v2 CPU quota and memory limit.
        cgroup = next((x.split("::", 1)[1] for x in Path("/proc/self/cgroup").read_text().splitlines() if "::" in x), "")
        cg = Path("/sys/fs/cgroup") / cgroup.lstrip("/")
        if (cg / "cpu.max").exists():
            quota, period = (cg / "cpu.max").read_text().split()
            if quota != "max":
                cores = min(cores, int(quota) / int(period))
        if (cg / "memory.max").exists() and (cg / "memory.max").read_text().strip() != "max":
            limit = int((cg / "memory.max").read_text())
            total = min(total, limit)
            available = min(available, max(0, limit - int((cg / "memory.current").read_text())))
    a = cpu_sample()
    time.sleep(0.15)
    b = cpu_sample()
    return {"cores": cores, "memory_total_mb": total / 1048576, "memory_available_mb": available / 1048576,
            "disk_free_mb": shutil.disk_usage(root).free / 1048576,
            "cpu_busy_fraction": 1 - (b[0] - a[0]) / max(1, b[1] - a[1]), "native_processes": len(console_pids())}


def rejection(node, task, measured):
    r = task["resources"]
    if measured.get("native_processes", 0) >= (2 if node["transport"] == "local" else 1):
        return "Host MassMotion processes occupy capacity"
    if node["runtime_group"] != task["runtime_group"]:
        return "runtime_group differs"
    if node["transport"] == "local" and r["threads"] != 8:
        return "local MassMotion requires 8 registered threads"
    if measured["cores"] < r["min_cpu_cores"] or r["threads"] > measured["cores"] * node["max_threads_per_core"]:
        return "CPU core/thread budget insufficient"
    if measured["cpu_busy_fraction"] > node["max_cpu_busy_fraction"]:
        return "CPU busy"
    if measured["memory_available_mb"] < r["memory_mb"] + node["min_free_memory_mb"]:
        return "available RAM insufficient"
    if measured["disk_free_mb"] < 2 * r["disk_mb"] + node["min_free_disk_mb"]:
        return "free disk insufficient"
    return None


def unpack(archive, destination, limit_mb):
    with zipfile.ZipFile(archive) as z:
        if sum(x.file_size for x in z.infolist()) > limit_mb * 1048576:
            raise ValueError("Expanded archive exceeds task disk budget")
        names = set()
        for info in z.infolist():
            path = safe(destination, info.filename)
            if info.filename.casefold() in names or (info.external_attr >> 16) & 0o170000 == 0o120000:
                raise ValueError("Duplicate or linked archive member")
            names.add(info.filename.casefold())
            if info.is_dir():
                path.mkdir(parents=True, exist_ok=True)
            else:
                path.parent.mkdir(parents=True, exist_ok=True)
                with z.open(info) as src, path.open("xb") as dst:
                    shutil.copyfileobj(src, dst)


def pointer(obj, path, value=None, replace=False):
    if not path.startswith("/"):
        raise ValueError("Expected JSON pointer")
    keys = [x.replace("~1", "/").replace("~0", "~") for x in path[1:].split("/")]
    for key in keys[:-1]:
        obj = obj[int(key)] if isinstance(obj, list) else obj[key]
    key = int(keys[-1]) if isinstance(obj, list) else keys[-1]
    old = obj[key]
    if replace:
        obj[key] = value
    return old


def native_path(path, node):
    return "Z:" + str(path).replace("/", "\\") if node["platform"] == "linux_wine" else str(path)


def console_pids():
    if os.name != "nt":
        found = []
        for p in Path("/proc").glob("[0-9]*/comm"):
            try:
                if p.read_text().strip().lower().startswith("massmotion"):
                    found.append(int(p.parent.name))
            except (OSError, ValueError):
                continue
        return found
    raw = subprocess.check_output(["tasklist", "/FI", "IMAGENAME eq MassMotionConsole.exe", "/FO", "CSV", "/NH"],
                                  creationflags=subprocess.CREATE_NO_WINDOW)
    return [int(row[1]) for row in csv.reader(raw.decode("ascii", errors="replace").splitlines())
            if len(row) > 1 and row[0].lower() == "massmotionconsole.exe" and row[1].isdigit()]


@contextmanager
def host_capacity(node):
    """Same files and start lock as orchestration.native_capacity on Windows."""
    with ExitStack() as stack:
        directory = Path(tempfile.gettempdir()) / "crowd-control-agent-massmotion-capacity"
        limit = 2 if node["transport"] == "local" else 1
        for index in range(limit):
            try:
                stack.enter_context(lock(directory / ("native-console-" + str(index)) / "experiment.lock"))
                break
            except RuntimeError:
                continue
        else:
            raise RuntimeError("Host MassMotion slots occupied")
        yield


def launch(args, node, **kwargs):
    path = Path(tempfile.gettempdir()) / "crowd-control-agent-massmotion-capacity/console/experiment.lock"
    with lock(path):
        if len(console_pids()) >= (2 if node["transport"] == "local" else 1):
            raise RuntimeError("Host MassMotion process limit reached")
        options = {"creationflags": subprocess.CREATE_NO_WINDOW} if os.name == "nt" else {"start_new_session": True}
        return subprocess.Popen(args, **options, **kwargs)


def stop(process):
    if process.poll() is not None:
        return
    if os.name == "nt":
        subprocess.run(["taskkill", "/PID", str(process.pid), "/T", "/F"], capture_output=True, timeout=20)
    else:
        os.killpg(process.pid, signal.SIGTERM)
        try:
            process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            os.killpg(process.pid, signal.SIGKILL)
    process.wait(timeout=20)


def files_in(directory):
    result = {}
    for p in directory.rglob("*"):
        checked = safe(directory, p.relative_to(directory).as_posix())
        if checked.is_file():
            result[p.relative_to(directory).as_posix()] = {"sha256": sha(p), "bytes": p.stat().st_size}
    return result


def powershell(script):
    encoded = base64.b64encode(("$ErrorActionPreference='Stop'; $ProgressPreference='SilentlyContinue'; " + script).encode("utf-16le")).decode()
    result = subprocess.run(["powershell.exe", "-NoProfile", "-NonInteractive", "-EncodedCommand", encoded],
                            capture_output=True, timeout=60, creationflags=subprocess.CREATE_NO_WINDOW)
    if result.returncode:
        raise RuntimeError("Windows task launcher failed: " + result.stderr.decode("utf8", errors="replace")[-2000:])
    return result.stdout


def launch_supervisor(request, folder, record):
    args = [sys.executable, str(Path(__file__).resolve()), "execute", str(folder / "request.json")]
    if os.name == "nt" and request["node"]["transport"] == "ssh":
        # OpenSSH's Windows job object kills detached children on disconnect.
        # S4U runs as the same user without persisting an account password.
        name = "CCDispatch-" + digest([request["center_id"], request["node"]["id"], request["task_id"]])[:32]
        record.update(launcher="scheduled_task", scheduled_task=name)
        write(record_path(folder.parent.parent, request["task_id"]), record)
        quote = lambda s: "'" + str(s).replace("'", "''") + "'"
        seconds = read(folder / "task.json")["resources"]["timeout_s"] + 600
        script = (
            "$name=" + quote(name) + "; $task=Get-ScheduledTask -TaskName $name -ErrorAction SilentlyContinue; "
            "$action=New-ScheduledTaskAction -Execute " + quote(args[0]) +
            " -Argument " + quote(subprocess.list2cmdline(args[1:])) + " -WorkingDirectory " + quote(folder) + "; "
            "if (-not $task) { "
            "$principal=New-ScheduledTaskPrincipal -UserId ([Security.Principal.WindowsIdentity]::GetCurrent().User.Value) -LogonType S4U -RunLevel Highest; "
            "$settings=New-ScheduledTaskSettingsSet -ExecutionTimeLimit (New-TimeSpan -Seconds " + str(seconds) +
            ") -MultipleInstances IgnoreNew -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries; "
            "Register-ScheduledTask -TaskName $name -Action $action -Principal $principal -Settings $settings | Out-Null; "
            "Start-ScheduledTask -TaskName $name; } else { "
            "if ($task.State -ne 'Running') { Set-ScheduledTask -TaskName $name -Action $action | Out-Null; Start-ScheduledTask -TaskName $name }; }"
        )
        powershell(script)
        return
    with (folder / "supervisor.log").open("ab") as log:
        options = {"start_new_session": True} if os.name != "nt" else {
            "creationflags": subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.CREATE_NO_WINDOW}
        subprocess.Popen(args, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT, close_fds=True, **options)


def execute(request):
    root = owned_root(request)
    task_id, node = request["task_id"], request["node"]
    rp = record_path(root, task_id)
    folder = safe(root, "jobs/" + task_id)
    output = safe(folder, "output")
    process = None
    with lock(root / "locks/worker.lock"):
        record = read(rp)
        if record["state"] != "STARTING":
            return
        record.update(state="RUNNING", supervisor_pid=os.getpid(), heartbeat=time.time())
        write(rp, record)
        output.mkdir(exist_ok=True)
        try:
            with host_capacity(node):
                task = read(folder / "task.json")
                measured = resources(root)
                reason = rejection(node, task, measured)
                if reason:
                    raise RuntimeError(reason)
                if sha(node["engine"]) != task["engine_sha256"]:
                    raise ValueError("Installed engine SHA-256 differs from registered task")
                job = copy.deepcopy(task["job"])
                for key, value in task["input_paths"].items():
                    pointer(job, key, native_path(safe(folder / "input", value), node), True)
                for key, value in task["output_paths"].items():
                    target = safe(output, value)
                    target.parent.mkdir(parents=True, exist_ok=True)
                    pointer(job, key, native_path(target, node), True)
                if pointer(job, task["thread_pointer"]) != task["resources"]["threads"]:
                    raise ValueError("Native thread count changed")
                write(output / "effective-job.json", job)
                env = os.environ.copy()
                env[task["environment_key"]] = native_path(output / "effective-job.json", node)
                args = [str(node["engine"]), "--project", native_path(safe(folder / "input", task["bootstrap_project"]), node),
                        "--scriptfile", native_path(safe(folder / "input", task["worker"]), node),
                        "--threads", str(task["resources"]["threads"])]
                if node["platform"] == "linux_wine":
                    env.update(WINEPREFIX=node["wineprefix"], WINEARCH="win64", WINEDEBUG="-all", WINEDLLOVERRIDES="mscoree,mshtml=")
                    args = ["nice", "-n", "10", "xvfb-run", "-a", node["wine"], *args]
                write(output / "runtime.json", {"task_id": task_id, "node_id": node["id"], "runtime_group": node["runtime_group"],
                      "engine_sha256": sha(node["engine"]), "agent_sha256": sha(__file__), "command": args,
                      "resources_before": measured, "resources_requested": task["resources"], "started": time.time(),
                      "host": __import__("platform").platform(), "cpu": __import__("platform").processor()})
                if node["platform"] == "linux_wine":
                    runtime = read(output / "runtime.json")
                    runtime.update(wine_sha256=sha(node["wine"]), wine_version=subprocess.check_output(
                        [node["wine"], "--version"], env=env, timeout=15).decode("utf8", errors="replace").strip())
                    write(output / "runtime.json", runtime)
                with (output / "console.log").open("wb") as log:
                    process = launch(args, node, cwd=output, env=env, stdout=log, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
                    record.update(pid=process.pid)
                    started = time.monotonic()
                    while process.poll() is None:
                        record["heartbeat"] = time.time()
                        write(rp, record)
                        if time.monotonic() - started > task["resources"]["timeout_s"]:
                            raise RuntimeError("Task timeout exceeded")
                        live = resources(root)
                        if live["disk_free_mb"] < node["min_free_disk_mb"]:
                            raise RuntimeError("Disk reserve breached")
                        if live["memory_available_mb"] < node["min_free_memory_mb"]:
                            raise RuntimeError("RAM reserve breached")
                        if sum(p.stat().st_size for p in folder.rglob("*") if p.is_file()) > task["resources"]["disk_mb"] * 1048576:
                            raise RuntimeError("Task disk budget exceeded")
                        time.sleep(2)
                record["exit_code"] = process.returncode
                if process.returncode:
                    raise RuntimeError("MassMotion exit code " + str(process.returncode))
                for name in task["required_outputs"]:
                    path = safe(output, name)
                    if not path.is_file() or not path.stat().st_size:
                        raise ValueError("Missing or empty required output: " + name)
                    if path.suffix.lower() == ".mmdb":
                        with sqlite3.connect(path.as_uri() + "?mode=ro", uri=True) as db:
                            if db.execute("PRAGMA quick_check").fetchall() != [("ok",)]:
                                raise ValueError("Invalid native database")
                receipt = task["receipt"]
                actual = pointer(read(safe(output, receipt["path"])), receipt["success_pointer"])
                if type(actual) is not type(receipt["expected"]) or actual != receipt["expected"]:
                    raise ValueError("Native receipt did not declare success")
                record.update(state="SUCCEEDED")
        except Exception as exc:
            if process is not None:
                stop(process)
            record.update(state="FAILED", error=str(exc))
        finally:
            record.update(finished=time.time(), heartbeat=time.time())
            write(output / "dispatch-receipt.json", record)
            manifest = files_in(output)
            archive = folder / "result.zip"
            with zipfile.ZipFile(archive.with_suffix(".part"), "w", zipfile.ZIP_DEFLATED) as z:
                z.writestr("manifest.json", json.dumps(manifest, sort_keys=True))
                for name in manifest:
                    z.write(safe(output, name), "output/" + name)
            archive.with_suffix(".part").replace(archive)
            record.update(result_sha256=sha(archive), result_bytes=archive.stat().st_size,
                          result_path=str(archive), acknowledged=False)
            write(rp, record)


def start(request, root):
    task_id = request["task_id"]
    rp = record_path(root, task_id)
    with lock(root / "locks/control.lock"):
        if rp.exists():
            return read(rp)  # Never execute the same identity twice, including failures.
        if any(r["state"] not in TERMINAL for r in records(root)):
            raise RuntimeError("Node has an active or unresolved task")
        archive = safe(root, "incoming/" + task_id + ".zip")
        if sha(archive) != request["archive_sha256"]:
            raise ValueError("Input archive SHA-256 mismatch")
        with zipfile.ZipFile(archive) as z:
            if z.getinfo("task.json").file_size > 16 * 1048576:
                raise ValueError("Task manifest too large")
            task = json.loads(z.read("task.json"))
        if digest(task) != task_id:
            raise ValueError("Task content identity mismatch")
        reason = rejection(request["node"], task, resources(root))
        if reason:
            return {"state": "DEFERRED", "reason": reason}
        used_mb = sum(p.stat().st_size for p in root.rglob("*") if p.is_file()) / 1048576
        if used_mb + task["resources"]["disk_mb"] * 2 > request["node"]["cleanup"]["max_workdir_mb"]:
            return {"state": "DEFERRED", "reason": "Managed work directory budget insufficient"}
        folder = safe(root, "jobs/" + task_id)
        if folder.exists():
            raise RuntimeError("Partial job directory needs inspection; refusing overwrite")
        folder.mkdir()
        unpack(archive, folder, task["resources"]["disk_mb"])
        if files_in(folder / "input") != task["files"]:
            raise ValueError("Bundled input manifests differ")
        request_file = folder / "request.json"
        write(request_file, request)
        record = {"task_id": task_id, "state": "STARTING", "started": time.time(), "heartbeat": time.time(),
                  "archive_sha256": request["archive_sha256"], "acknowledged": False}
        write(rp, record)
        launch_supervisor(request, folder, record)
        archive.unlink()  # Installed input is now immutable in the task directory.
        return record


def cleanup(request, root):
    cfg = request["node"]["cleanup"]
    with lock(root / "locks/control.lock"):
        eligible = sorted((r for r in records(root) if r["state"] in TERMINAL and r.get("acknowledged") and not r.get("cleaned")),
                          key=lambda r: r["finished"], reverse=True)
        candidates = eligible[cfg["keep_last"]:]
        removed = []
        for r in candidates:
            if time.time() - r["finished"] < cfg["min_age_hours"] * 3600:
                continue
            folder = safe(root, "jobs/" + r["task_id"])
            if not folder.is_dir():
                continue
            # Verify every descendant before a recursive removal. Keep records/tombstones.
            files_in(folder)
            removed.append({"task_id": r["task_id"], "path": str(folder),
                            "bytes": sum(p.stat().st_size for p in folder.rglob("*") if p.is_file())})
            if request.get("apply") and cfg["enabled"]:
                if os.name == "nt" and r.get("scheduled_task"):
                    expected = "CCDispatch-" + digest([request["center_id"], request["node"]["id"], r["task_id"]])[:32]
                    if r["scheduled_task"] != expected:
                        raise ValueError("Unexpected scheduled task identity")
                    powershell("$t=Get-ScheduledTask -TaskName '" + expected + "' -ErrorAction SilentlyContinue; "
                               "if ($t) { if ($t.State -eq 'Running') { throw 'Supervisor is still running' }; "
                               "Unregister-ScheduledTask -TaskName '" + expected + "' -Confirm:$false }")
                shutil.rmtree(folder)
                r.update(cleaned=True, cleaned_at=time.time())
                write(record_path(root, r["task_id"]), r)
        return {"applied": bool(request.get("apply") and cfg["enabled"]), "candidates": removed}


def rpc(request):
    root = owned_root(request)
    action = request["action"]
    if action == "probe":
        rs = records(root)
        return {"resources": resources(root), "records": rs, "python": sys.version,
                "engine_exists": Path(request["node"]["engine"]).is_file(),
                "workdir_mb": sum(p.stat().st_size for p in root.rglob("*") if p.is_file()) / 1048576}
    if action == "start":
        return start(request, root)
    if action == "resume-start":
        # Only the pre-execution state can be relaunched. execute() serializes
        # entry with worker.lock and rechecks STARTING before doing any work.
        with lock(root / "locks/control.lock"):
            with lock(root / "locks/worker.lock"):
                p = record_path(root, request["task_id"])
                r = read(p)
                if r["state"] != "STARTING":
                    raise ValueError("Only a task which has not entered RUNNING can resume its launcher")
                folder = safe(root, "jobs/" + request["task_id"])
                original = read(folder / "request.json")
            launch_supervisor(original, folder, r)
            return r
    if action == "install":
        task_id = request["task_id"]
        record_path(root, task_id)
        with lock(root / "locks/control.lock"):
            source = safe(root, "incoming/" + task_id + ".zip.part")
            if sha(source) != request["archive_sha256"]:
                raise ValueError("Uploaded bundle hash mismatch")
            source.replace(safe(root, "incoming/" + task_id + ".zip"))
            return {"installed": True}
    if action == "status":
        p = record_path(root, request["task_id"])
        if p.exists():
            return read(p)
        archive = safe(root, "incoming/" + request["task_id"] + ".zip")
        return {"state": "ABSENT", "input_ready_sha256": sha(archive) if archive.exists() else None}
    if action == "ack":
        with lock(root / "locks/control.lock"):
            p = record_path(root, request["task_id"])
            r = read(p)
            if r["state"] not in TERMINAL or r.get("result_sha256") != request["result_sha256"]:
                raise ValueError("Cannot acknowledge an unverified result")
            r.update(acknowledged=True, acknowledged_at=time.time())
            write(p, r)
            return r
    if action == "cleanup":
        return cleanup(request, root)
    raise ValueError("Unknown RPC action")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")
    if len(sys.argv) > 1 and sys.argv[1] == "execute":
        from contextlib import redirect_stdout, redirect_stderr
        import traceback
        with (Path(sys.argv[2]).parent / "supervisor.log").open("a", encoding="utf8", buffering=1) as log:
            with redirect_stdout(log), redirect_stderr(log):
                try:
                    execute(read(sys.argv[2]))
                except BaseException:
                    traceback.print_exc()
                    raise
    else:
        try:
            print(json.dumps({"ok": True, "value": rpc(json.load(sys.stdin.buffer))}, ensure_ascii=False))
        except Exception as exc:
            print(json.dumps({"ok": False, "error": str(exc)}))
            sys.exit(1)
