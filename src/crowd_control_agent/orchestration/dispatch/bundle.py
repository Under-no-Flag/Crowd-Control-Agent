"""Content-addressed native jobs with explicit path relocation and input hashes."""

from pathlib import Path, PurePosixPath
import re
import zipfile

from ...provenance import digest, read, sha
from .config import fields, number


def relative(value):
    p = PurePosixPath(value)
    if not value or p.is_absolute() or ".." in p.parts or "\\" in value or ":" in value:
        raise ValueError("Expected a safe bundle-relative path: " + value)
    return p.as_posix()


def pointer(data, path, value=None, *, replace=False):
    if not path.startswith("/"):
        raise ValueError("Job paths use JSON Pointer syntax")
    keys = [part.replace("~1", "/").replace("~0", "~") for part in path[1:].split("/")]
    obj = data
    for key in keys[:-1]:
        obj = obj[int(key)] if isinstance(obj, list) else obj[key]
    key = int(keys[-1]) if isinstance(obj, list) else keys[-1]
    old = obj[key]
    if replace:
        obj[key] = value
    return old


def prepare(task_path, directory):
    task_path = Path(task_path).resolve()
    spec = read(task_path)
    fields(spec, {"version", "label", "cohort", "runtime_group", "resources", "job_file", "worker",
                  "files", "input_paths", "output_paths", "thread_pointer", "environment_key",
                  "bootstrap_project", "engine_sha256", "required_outputs", "receipt"},
           {"version", "label", "cohort", "runtime_group", "resources", "job_file", "worker", "files",
            "input_paths", "output_paths", "thread_pointer", "environment_key", "bootstrap_project",
            "engine_sha256", "required_outputs", "receipt"}, "task")
    if spec["version"] != 1 or not all(isinstance(spec[k], str) and spec[k] for k in ("label", "cohort", "runtime_group")):
        raise ValueError("A task needs a label, cohort and runtime_group")
    if not re.fullmatch(r"[A-Z][A-Z0-9_]+", spec["environment_key"]):
        raise ValueError("Invalid native job environment key")
    if not re.fullmatch(r"[0-9a-f]{64}", spec["engine_sha256"]):
        raise ValueError("Pin the MassMotionConsole SHA-256")
    resources = spec["resources"]
    fields(resources, {"threads", "min_cpu_cores", "memory_mb", "disk_mb", "timeout_s"},
           {"threads", "min_cpu_cores", "memory_mb", "disk_mb", "timeout_s"}, "resources")
    for key, value in resources.items():
        number(value, key, 1)
    if type(resources["threads"]) is not int or type(resources["timeout_s"]) is not int:
        raise ValueError("threads and timeout_s must be integers")
    local = lambda value: (task_path.parent / Path(value).expanduser()).absolute()
    job = read(local(spec["job_file"]))
    if pointer(job, spec["thread_pointer"]) != resources["threads"]:
        raise ValueError("Task resources must preserve the native job's registered thread count")
    files = {}
    def include(source, target):
        target = relative(target)
        if source.is_symlink() or not source.is_file() or any(p.is_symlink() for p in source.parents):
            raise ValueError("Bundle sources must be regular files")
        if target in files and sha(files[target]) != sha(source):
            raise ValueError("Conflicting bundle path: " + target)
        files[target] = source
    worker = local(spec["worker"])
    include(worker, "code/" + worker.name)
    for entry in spec["files"]:
        fields(entry, {"source", "target"}, {"source", "target"}, "file")
        source, target = local(entry["source"]), relative(entry["target"])
        if source.is_symlink():
            raise ValueError("Symlink sources are not supported")
        if source.is_dir():
            for child in source.rglob("*"):
                if child.is_symlink():
                    raise ValueError("Symlinks are not supported")
                if child.is_file() and "__pycache__" not in child.parts:
                    include(child, target + "/" + child.relative_to(source).as_posix())
        else:
            include(source, target)
    for paths in (spec["input_paths"], spec["output_paths"]):
        if not isinstance(paths, dict):
            raise ValueError("Path bindings must be dictionaries")
        for key, value in paths.items():
            pointer(job, key)
            relative(value)
    if set(spec["input_paths"]) & set(spec["output_paths"]):
        raise ValueError("Input/output bindings overlap")
    for value in spec["input_paths"].values():
        if value not in files and not any(name.startswith(value.rstrip("/") + "/") for name in files):
            raise ValueError("Input binding is absent from bundle: " + value)
    if relative(spec["bootstrap_project"]) not in files:
        raise ValueError("Bootstrap project is absent from bundle")
    if not spec["required_outputs"] or len(set(spec["required_outputs"])) != len(spec["required_outputs"]):
        raise ValueError("List distinct required outputs")
    for value in spec["required_outputs"]:
        relative(value)
    fields(spec["receipt"], {"path", "success_pointer", "expected"}, {"path", "success_pointer", "expected"}, "receipt")
    relative(spec["receipt"]["path"])
    if spec["receipt"]["path"] not in spec["required_outputs"]:
        raise ValueError("Native receipt must be a required output")
    payload = {key: spec[key] for key in ("version", "label", "cohort", "runtime_group", "resources",
               "input_paths", "output_paths", "thread_pointer", "environment_key", "bootstrap_project",
               "engine_sha256", "required_outputs", "receipt")}
    payload.update(job=job, worker="code/" + worker.name,
                   files={name: {"sha256": sha(path), "bytes": path.stat().st_size} for name, path in sorted(files.items())})
    task_id = digest(payload)
    directory.mkdir(parents=True, exist_ok=True)
    archive = directory / (task_id + ".zip")
    if not archive.exists():
        import json
        temporary = archive.with_suffix(".part")
        with zipfile.ZipFile(temporary, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("task.json", json.dumps(payload, ensure_ascii=False, sort_keys=True))
            for name, path in files.items():
                z.write(path, "input/" + name)
        temporary.replace(archive)
    else:
        import json
        import hashlib
        with zipfile.ZipFile(archive) as z:
            if digest(json.loads(z.read("task.json"))) != task_id or set(z.namelist()) != {"task.json", *("input/" + x for x in files)}:
                raise ValueError("Existing input bundle was modified")
            for name, metadata in payload["files"].items():
                with z.open("input/" + name) as f:
                    if hashlib.file_digest(f, "sha256").hexdigest() != metadata["sha256"]:
                        raise ValueError("Existing bundled input was modified")
    return task_id, payload, archive
