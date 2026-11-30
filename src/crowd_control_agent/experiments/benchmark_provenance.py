"""Preserve the original enrollment when a documented archive verifier is corrected."""
from copy import deepcopy
from pathlib import Path

from crowd_control_agent.provenance import digest, freeze, read, sha


def register_native_design(root, path, current):
    if not path.exists() or read(path)==current:
        freeze(path,current)
        return
    original = read(path)
    migration = read(root/"config/experiments/protocols/trc_verifier_revision.json")
    reconstructed = deepcopy(current)
    for change in migration["files"]:
        keys = change["keys"]
        value = reconstructed
        for key in keys[:-1]:
            value = value[key]
        if value[keys[-1]]!=change["new_sha256"]:
            raise ValueError("Unregistered change to benchmark inputs")
        value[keys[-1]] = change["previous_sha256"]
    if reconstructed!=original:
        raise ValueError("Benchmark enrollment changed outside the documented verifier correction")
    freeze(path.parent/"verifier_revisions"/(migration["id"]+".json"), dict(
        parent=sha(path), current=current, revision=digest(migration), enrollment_code=sha(Path(__file__))))
