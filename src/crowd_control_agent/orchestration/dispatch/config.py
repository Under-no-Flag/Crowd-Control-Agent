"""Strict node configuration; authentication secrets stay on the coordinator."""

import math
from pathlib import Path, PureWindowsPath, PurePosixPath
import re

from ...provenance import read


def fields(value, allowed, required, name):
    if not isinstance(value, dict) or set(value) - set(allowed) or set(required) - set(value):
        raise ValueError("Unknown or missing fields in " + name)


def number(value, name, minimum=0, maximum=float("inf")):
    if type(value) not in (int, float) or not math.isfinite(value) or not minimum <= value <= maximum:
        raise ValueError("Invalid numeric setting: " + name)


def load_config(path):
    path = Path(path).resolve()
    cfg = read(path)
    fields(cfg, {"version", "center_id", "state_dir", "poll_seconds", "nodes", "min_free_disk_mb"},
           {"version", "center_id", "state_dir", "poll_seconds", "nodes"}, "center")
    if cfg["version"] != 1 or not re.fullmatch(r"[a-zA-Z0-9_-]{1,64}", cfg["center_id"]):
        raise ValueError("Unsupported configuration version or center_id")
    number(cfg["poll_seconds"], "poll_seconds", 2, 3600)
    cfg.setdefault("min_free_disk_mb", 2048)
    number(cfg["min_free_disk_mb"], "central min_free_disk_mb", 1)
    cfg["state_dir"] = str((path.parent / Path(cfg["state_dir"]).expanduser()).resolve())
    if not isinstance(cfg["nodes"], list):
        raise ValueError("nodes must be a list")
    names = set()
    for node in cfg["nodes"]:
        fields(node, {"id", "enabled", "transport", "host", "user", "port", "identity_file", "known_hosts_file",
                      "password", "password_env", "password_file", "auth_method",
                      "platform", "python", "work_root", "runtime_group", "engine", "wine", "wineprefix",
                      "min_free_memory_mb", "min_free_disk_mb", "max_cpu_busy_fraction",
                      "max_threads_per_core", "cleanup"},
               {"id", "enabled", "transport", "platform", "python", "work_root",
                "runtime_group", "engine", "min_free_memory_mb", "min_free_disk_mb", "max_cpu_busy_fraction",
                "max_threads_per_core", "cleanup"}, "node")
        if not re.fullmatch(r"[a-zA-Z0-9_-]{1,64}", node["id"]) or node["id"] in names:
            raise ValueError("Invalid or duplicate node id")
        names.add(node["id"])
        if type(node["enabled"]) is not bool or node["platform"] not in ("linux_wine", "windows"):
            raise ValueError("Invalid enabled/platform setting")
        if node["transport"] not in ("local", "ssh") or not node["runtime_group"]:
            raise ValueError("Invalid transport/runtime_group")
        if node["transport"] == "ssh":
            host = node.get("host", "")
            if host.count(":") == 1 and host.rsplit(":", 1)[1].isdigit():
                host, supplied_port = host.rsplit(":", 1)
                if node.get("port", 22) not in (22, int(supplied_port)):
                    raise ValueError("Conflicting SSH ports")
                node.update(host=host, port=int(supplied_port))
            if not re.fullmatch(r"[a-zA-Z0-9_.:-]+", node.get("host", "")) or not re.fullmatch(r"[a-zA-Z0-9_.-]+", node.get("user", "")):
                raise ValueError("Invalid SSH host/user")
            number(node.get("port"), "port", 1, 65535)
            passwords = [k for k in ("password", "password_env", "password_file") if node.get(k)]
            if len(passwords) > 1 or any(not isinstance(node[k], str) for k in passwords):
                raise ValueError("Use only one string password source")
            if type(node["port"]) is not int or not (node.get("identity_file") or passwords):
                raise ValueError("SSH requires a key or password source and an integer port")
            method = node.get("auth_method", "password" if passwords else "key")
            if method not in ("key", "password") or (method == "key" and not node.get("identity_file")) or (method == "password" and not passwords):
                raise ValueError("SSH auth_method requires its corresponding credential source")
        for key in ("identity_file", "known_hosts_file", "password_file"):
            if node.get(key):
                node[key] = str((path.parent / Path(node[key]).expanduser()).resolve())
        for key in ("python", "work_root", "engine"):
            p = PureWindowsPath(node[key]) if node["platform"] == "windows" else PurePosixPath(node[key])
            if not p.is_absolute() or ".." in p.parts:
                raise ValueError("Remote paths must be absolute: " + key)
        root = PureWindowsPath(node["work_root"]) if node["platform"] == "windows" else PurePosixPath(node["work_root"])
        if len(root.parts) < 3:
            raise ValueError("work_root must be a dedicated nested directory")
        if node["platform"] == "linux_wine":
            for key in ("wine", "wineprefix"):
                if not node.get(key) or not PurePosixPath(node[key]).is_absolute():
                    raise ValueError("Linux Wine requires absolute wine/wineprefix paths")
        for key in ("min_free_memory_mb", "min_free_disk_mb"):
            number(node[key], key, 1)
        number(node["max_cpu_busy_fraction"], "max_cpu_busy_fraction", 0, 1)
        number(node["max_threads_per_core"], "max_threads_per_core", 0.1, 8)
        cleanup = node["cleanup"]
        fields(cleanup, {"enabled", "min_age_hours", "keep_last", "max_workdir_mb"},
               {"enabled", "min_age_hours", "keep_last", "max_workdir_mb"}, "cleanup")
        if type(cleanup["enabled"]) is not bool or type(cleanup["keep_last"]) is not int:
            raise ValueError("Invalid cleanup flags")
        for key in ("min_age_hours", "keep_last"):
            number(cleanup[key], key, 0)
        number(cleanup["max_workdir_mb"], "max_workdir_mb", 1)
    return cfg
