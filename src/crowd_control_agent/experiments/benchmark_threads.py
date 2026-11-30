"""Enroll the native thread setting for complete paired histories."""
from copy import deepcopy
from pathlib import Path

from crowd_control_agent.provenance import digest, freeze, read, sha
from .benchmark_provenance import register_native_design


def thread_count(policy, design, split, site, history):
    if design != policy["design"]:
        return 1
    if split.startswith("probes/"):
        split = {"t": "test", "d": "development"}[split.split("/")[1]]
    if history in policy["single_thread_histories"].get(split, {}).get(site, []):
        return 1
    return policy["threads"][split]


def register_execution(root, path, current, policy):
    # The old verifier enrollment remains independently reproducible. Reverse
    # only the explicitly fingerprinted thread-option changes for that check.
    if path.is_file() and read(path) != current:
        previous = deepcopy(current)
        for edit in policy["changed_inputs"]:
            source = previous
            for key in edit["keys"][:-1]:
                source = source[key]
            leaf = edit["keys"][-1]
            if source[leaf] != edit["current"]:
                raise ValueError("Unregistered change to native execution inputs")
            source[leaf] = edit["previous"]
        if read(path) != previous:
            register_native_design(root, path, previous)
    else:
        freeze(path, current)
    freeze(path.parent/"execution_revisions"/(policy["id"]+".json"), dict(
        original=sha(path), effective_native=digest(current), policy=policy, implementation=sha(Path(__file__))))
