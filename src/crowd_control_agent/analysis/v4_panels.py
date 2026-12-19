"""Reconstruct read-only public tasks and ledger outcomes from verified projections."""

from dataclasses import replace
import json
import lzma
from pathlib import Path
from tempfile import TemporaryDirectory
from functools import lru_cache

from ..methods.assessment.paper_b_v2 import adapters as ad
from ..methods.assessment.paper_b_v2.contracts import (
    BenchmarkTask,
    ObservationPacket,
    WorldState,
    BranchOutcome,
)
from ..provenance import sha
from .paper_b_v2_multi_order import MultiOrderHistory


def read_bank(folder, name, expected):
    path = folder / (name + ".json.xz")
    if sha(path) != expected:
        raise ValueError(f"Changed archive: {name}")
    data = json.loads(lzma.decompress(path.read_bytes()))
    if data["name"] != name:
        raise ValueError("Archive mismatch")
    return data


@lru_cache
def adapter_for(scene):
    if scene == ad.V21:
        return ad.ItaewonSceneAdapter(scene_id=scene)
    if scene in (ad.FUZIMIAO_TRACK_A, "fuzimiao_qinhuai_b3"):
        root = Path(__file__).resolve().parents[3]
        config = Path("config/experiments/fuzimiao")
        suffix = "track_a_v1" if scene == ad.FUZIMIAO_TRACK_A else "b3"
        definition = json.loads((root / config / f"scene_{suffix}.json").read_bytes())
        geom = Path(definition["geometry"])
        if sha(root / geom) == definition["geometry_sha256"]:
            return ad.FuzimiaoSceneAdapter(scene_id=scene)
        # The frozen geometry is bound to the Windows checkout bytes. Still check the exact digest.
        with TemporaryDirectory() as tmp:
            base = Path(tmp)
            (base / config).parent.mkdir(parents=True)
            (base / config).symlink_to(root / config)
            (base / geom).parent.mkdir(parents=True)
            (base / geom).write_bytes(
                (root / geom).read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
            )
            if sha(base / geom) != definition["geometry_sha256"]:
                raise ValueError("Unrecognized geometry")
            return ad.FuzimiaoSceneAdapter(workspace=base, scene_id=scene)
    if scene == "bund_v2041_crossing_r3b":
        return ad.BundSceneAdapter()
    raise ValueError("Unknown development scene")


def restore_task(row, size=None):
    return BenchmarkTask(
        **{
            **row,
            "observation": ObservationPacket(**row["observation"]),
            "pool": tuple(WorldState(**w) for w in row["pool"][:size]),
        }
    )


def branch(row):
    m, cost, effect, margins, records = row
    keys = (
        "facility",
        "metric",
        "value",
        "threshold",
        "exceedance",
        "max_continuous_s",
        "cumulative_s",
        "grid_complete",
        "below",
    )
    return BranchOutcome(m, cost, effect, margins, tuple(dict(zip(keys, r, strict=True)) for r in records))


def restore_history(bank, part, size=None):
    tasks = tuple(restore_task(t, size) for t in part["tasks"])
    task = tasks[0]
    seeds = tuple(part["seeds"])
    if (
        len(seeds) != len(set(seeds))
        or len(seeds) != len(part["orders"])
        or len(tasks) not in (1, len(seeds))
    ):
        raise ValueError("Invalid archive roles")
    orders = tuple(
        {
            w.world_id: dict(zip(task.actions, map(branch, row), strict=True))
            for w, row in zip(task.pool, panel[:size], strict=True)
        }
        for panel in part["orders"]
    )
    return MultiOrderHistory(
        task, part["track"], bank, seeds, orders, (), {}, {}, {}, tasks if len(tasks) > 1 else ()
    )


def rotations(count, reps):
    if count not in (3, 5) or reps not in (1, 2) or (count == 3 and reps == 2):
        raise ValueError("Incompatible role counts")
    for s in range(count):
        order = tuple((s + i) % count for i in range(count))
        # In M5 both confirmation designs use exactly the same two evaluation orders.
        yield s, order[1 : 1 + reps], order[-(2 if count == 5 else 1) :]


def blind_task(t):
    return replace(t, certification_seeds=())
