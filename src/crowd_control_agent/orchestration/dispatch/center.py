"""Durable one-job-per-node queue with cohort pinning and verified collection."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import shutil
import time

from ...provenance import digest, exclusive, freeze, read, sha, write
from .agent import TERMINAL, files_in, rejection, unpack
from .bundle import prepare
from .transport import Transport


class Center:
    def __init__(self, config):
        self.config = config
        self.root = Path(config["state_dir"])
        self.root.mkdir(parents=True, exist_ok=True)
        with exclusive(self.root):
            freeze(self.root / "center.json", {"version": 1, "center_id": config["center_id"]})
        self.nodes = {n["id"]: n for n in config["nodes"]}

    def tasks(self):
        return sorted((read(p) for p in (self.root / "tasks").glob("*.json")), key=lambda r: r["submitted"])

    def save(self, record):
        write(self.root / "tasks" / (record["task_id"] + ".json"), record)

    def transport(self, node):
        return Transport(self.config, node)

    def bind(self, node, *, create=True):
        # Configuration may change resource thresholds, but cannot redirect an assigned node id.
        identity = {k: node.get(k) for k in ("id", "transport", "host", "user", "port", "platform", "python",
                                             "work_root", "runtime_group", "engine", "wine", "wineprefix")}
        path = self.root / "nodes" / (node["id"] + ".json")
        if create or path.exists():
            freeze(path, identity)

    def submit(self, task_path):
        with exclusive(self.root):
            task_id, payload, archive = prepare(task_path, self.root / "bundles")
            path = self.root / "tasks" / (task_id + ".json")
            if path.exists():
                return read(path)
            cohort = {"runtime_group": payload["runtime_group"], "threads": payload["resources"]["threads"],
                      "engine_sha256": payload["engine_sha256"]}
            freeze(self.root / "cohorts" / (digest(payload["cohort"]) + ".json"), cohort)
            record = {"task_id": task_id, "state": "QUEUED", "submitted": time.time(), "task": payload,
                      "archive": str(archive), "archive_sha256": sha(archive)}
            self.save(record)
            return record

    def probe(self):
        result = {}
        for node in self.nodes.values():
            if not node["enabled"]:
                result[node["id"]] = {"state": "DISABLED"}
                continue
            try:
                self.bind(node, create=False)
                result[node["id"]] = self.transport(node).rpc("probe")
            except Exception as exc:
                result[node["id"]] = {"error": str(exc)}
        return result

    def collect(self, record, remote, transport):
        task_id = record["task_id"]
        directory = self.root / "results" / task_id
        seal = directory / "collection.json"
        if not seal.exists():
            needed = remote["result_bytes"] + record["task"]["resources"]["disk_mb"] * 1048576
            if shutil.disk_usage(self.root).free < needed + self.config["min_free_disk_mb"] * 1048576:
                raise RuntimeError("Central free disk insufficient for verified collection")
            directory.mkdir(parents=True, exist_ok=True)
            archive = directory / "result.zip"
            temporary = directory / "result.zip.part"
            transport.download(task_id, temporary)
            if sha(temporary) != remote["result_sha256"]:
                raise ValueError("Downloaded result archive hash mismatch")
            temporary.replace(archive)
            # Extract to a new directory; preserve any interrupted extraction as evidence.
            extracted = directory / ("extract-" + str(time.time_ns()))
            extracted.mkdir()
            unpack(archive, extracted, record["task"]["resources"]["disk_mb"] * 2 + 16)
            manifest = read(extracted / "manifest.json")
            if files_in(extracted / "output") != manifest:
                raise ValueError("Result file manifest differs")
            receipt = read(extracted / "output/dispatch-receipt.json")
            if receipt["task_id"] != task_id or receipt["state"] != remote["state"]:
                raise ValueError("Result receipt identity/state differs")
            write(seal, {"task_id": task_id, "result_sha256": remote["result_sha256"],
                         "output": str(extracted / "output"), "state": remote["state"], "collected": time.time()})
        else:
            saved = read(seal)
            if saved["result_sha256"] != remote["result_sha256"] or sha(directory / "result.zip") != remote["result_sha256"]:
                raise ValueError("Collected result identity changed")
            output = Path(saved["output"])
            if files_in(output) != read(output.parent / "manifest.json"):
                raise ValueError("Collected output changed before acknowledgement")
        record.update(state=remote["state"], collection=read(seal), remote=remote)
        if remote.get("error"):
            record["error"] = remote["error"]
        self.save(record)  # Durable verified copy before remote acknowledgement.
        transport.rpc("ack", task_id=task_id, result_sha256=remote["result_sha256"])
        record.update(acknowledged=True)
        self.save(record)

    def tick(self):
        # Transfers may be slow; a separate runner lock leaves submissions usable.
        with exclusive(self.root / "scheduler"):
            state = self.tasks()
            diagnostics = {}
            # 1. Fast status check across all assigned unacknowledged tasks (defer bulky downloads to Step 3).
            assigned = [r for r in state if "node" in r and not r.get("acknowledged")]
            to_collect = []

            def _check_status(r):
                try:
                    node = self.nodes[r["node"]]
                    self.bind(node)
                    transport = self.transport(node)
                    remote = transport.rpc("status", task_id=r["task_id"])
                    if remote["state"] in TERMINAL:
                        r.update(state=remote["state"], remote=remote)
                        if remote.get("error"):
                            r["error"] = remote["error"]
                        r.pop("last_error", None)
                        self.save(r)
                        return (r, remote, transport)
                    if remote["state"] == "ABSENT":
                        # Assignment was saved before upload/start. Restart only on SAME node, SAME identity.
                        if sha(r["archive"]) != r["archive_sha256"]:
                            raise ValueError("Central input archive changed")
                        if remote.get("input_ready_sha256") != r["archive_sha256"]:
                            transport.upload(r["archive"], r["task_id"], r["archive_sha256"])
                        remote = transport.rpc("start", task_id=r["task_id"], archive_sha256=r["archive_sha256"])
                        r.update(state="ASSIGNED" if remote["state"] == "DEFERRED" else remote["state"], remote=remote)
                        self.save(r)
                    else:
                        stale = time.time() - remote.get("heartbeat", time.time()) > 180
                        r.update(state="UNKNOWN" if stale else remote["state"], remote=remote)
                        self.save(r)
                    r.pop("last_error", None)
                    self.save(r)
                except Exception as exc:
                    r.update(last_error=str(exc), last_error_at=time.time())
                    self.save(r)
                return None

            if assigned:
                with ThreadPoolExecutor(max_workers=len(assigned)) as pool:
                    for item in pool.map(_check_status, assigned):
                        if item is not None:
                            to_collect.append(item)

            # 2. Dispatch next task to every compute-idle node BEFORE downloading finished results
            # so each node starts its next simulation while its previous result.zip transfers.
            compute_busy = {
                r["node"] for r in state
                if "node" in r and not r.get("acknowledged")
                and (r["state"] not in TERMINAL or r["state"] == "FAILED")
            }
            unacked_succeeded = {}
            for r in state:
                if "node" in r and r["state"] == "SUCCEEDED" and not r.get("acknowledged"):
                    unacked_succeeded[r["node"]] = unacked_succeeded.get(r["node"], 0) + 1
            idle_nodes = [
                node for node in self.nodes.values()
                if node["enabled"] and node["id"] not in compute_busy and unacked_succeeded.get(node["id"], 0) < 2
            ]

            def _probe_node(node):
                try:
                    self.bind(node, create=False)
                    return node["id"], self.transport(node).rpc("probe"), None
                except Exception as exc:
                    return node["id"], None, str(exc)

            probed = {}
            if idle_nodes:
                with ThreadPoolExecutor(max_workers=len(idle_nodes)) as pool:
                    for nid, info, err in pool.map(_probe_node, idle_nodes):
                        probed[nid] = (info, err)

            claimed = []
            for node in idle_nodes:
                probe, err = probed[node["id"]]
                if err is not None:
                    diagnostics[node["id"]] = {"error": err}
                    continue
                try:
                    transport = self.transport(node)
                    if any(r["state"] not in TERMINAL for r in probe["records"]):
                        diagnostics[node["id"]] = "Node has active/unresolved work"
                        continue
                    for r in state:
                        if r["state"] != "QUEUED":
                            continue
                        pin = self.root / "affinity" / (digest(r["task"]["cohort"]) + ".json")
                        if pin.exists() and read(pin)["node"] != node["id"]:
                            continue
                        needed = r["task"]["resources"]["disk_mb"] * 2
                        pressure = (probe["workdir_mb"] + needed > node["cleanup"]["max_workdir_mb"]
                                    or probe["resources"]["disk_free_mb"] < needed + node["min_free_disk_mb"])
                        if pressure and node["cleanup"]["enabled"]:
                            transport.rpc("cleanup", apply=True)
                            probe = transport.rpc("probe")
                        reason = rejection(node, r["task"], probe["resources"])
                        if probe["workdir_mb"] + needed > node["cleanup"]["max_workdir_mb"]:
                            reason = "Managed work directory budget insufficient"
                        if reason:
                            diagnostics.setdefault(node["id"], {})[r["task_id"]] = reason
                            continue
                        with exclusive(self.root):
                            latest = read(self.root / "tasks" / (r["task_id"] + ".json"))
                            if latest["state"] != "QUEUED":
                                r.update(latest)
                                continue
                            self.bind(node)
                            freeze(pin, {"node": node["id"]})
                            r.update(state="ASSIGNED", node=node["id"], assigned=time.time())
                            self.save(r)
                        claimed.append((node, r))
                        break
                except Exception as exc:
                    diagnostics[node["id"]] = {"error": str(exc)}

            def _launch_claimed(pair):
                node, r = pair
                try:
                    # Network failure after this point retains assignment; never opportunistically reroute.
                    if sha(r["archive"]) != r["archive_sha256"]:
                        raise ValueError("Central input archive changed")
                    transport = self.transport(node)
                    transport.upload(r["archive"], r["task_id"], r["archive_sha256"])
                    remote = transport.rpc("start", task_id=r["task_id"], archive_sha256=r["archive_sha256"])
                    r.update(state="ASSIGNED" if remote["state"] == "DEFERRED" else remote["state"], remote=remote)
                    self.save(r)
                except Exception as exc:
                    diagnostics[node["id"]] = {"error": str(exc)}

            if claimed:
                with ThreadPoolExecutor(max_workers=len(claimed)) as pool:
                    list(pool.map(_launch_claimed, claimed))

            # 3. Download, verify and acknowledge finished results concurrently while Step 2 jobs run.
            def _collect_one(item):
                r, remote, transport = item
                try:
                    self.collect(r, remote, transport)
                    r.pop("last_error", None)
                    self.save(r)
                except Exception as exc:
                    r.update(last_error=str(exc), last_error_at=time.time())
                    self.save(r)

            if to_collect:
                with ThreadPoolExecutor(max_workers=len(to_collect)) as pool:
                    list(pool.map(_collect_one, to_collect))

            write(self.root / "last-tick.json", {"time": time.time(), "nodes": diagnostics})
            return self.status()

    def status(self):
        return {"tasks": [{k: v for k, v in r.items() if k not in {"task", "archive", "remote"}} for r in self.tasks()],
                "last_tick": read(self.root / "last-tick.json") if (self.root / "last-tick.json").exists() else None}

    def cancel(self, task_id):
        with exclusive(self.root):
            record = next((r for r in self.tasks() if r["task_id"] == task_id), None)
            if record is None or record["state"] != "QUEUED" or "node" in record:
                raise ValueError("Only an unassigned QUEUED task can be cancelled")
            record.update(state="CANCELLED", cancelled=time.time())
            self.save(record)
            return {"task_id": task_id, "state": "CANCELLED"}

    def resume_start(self, task_id):
        with exclusive(self.root / "scheduler"):
            record = next((r for r in self.tasks() if r["task_id"] == task_id), None)
            if record is None or "node" not in record:
                raise ValueError("Task has no assigned node")
            node = self.nodes[record["node"]]
            self.bind(node)
            remote = self.transport(node).rpc("resume-start", task_id=task_id)
            record.update(state=remote["state"], remote=remote)
            self.save(record)
            return {"task_id": task_id, "state": record["state"]}

    def cleanup(self, apply=False):
        with exclusive(self.root / "scheduler"):
            results = {}
            for node in self.nodes.values():
                if node["enabled"]:
                    self.bind(node)
                    try:
                        results[node["id"]] = self.transport(node).rpc("cleanup", apply=apply)
                    except Exception as exc:
                        results[node["id"]] = {"error": str(exc)}
            return results
