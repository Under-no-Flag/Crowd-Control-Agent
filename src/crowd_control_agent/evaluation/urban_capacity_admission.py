"""Apply a scene's current capacity redlines to its historical Gate 2 proofs."""

from collections import defaultdict
from pathlib import Path

from ..experiments.urban_bank import require
from ..provenance import read, sha
from .open_scene_metric_replay import _replay_panel


def recheck_gate2_capacity(root, output, scene, profile_path, gate3, signoff_design, signoff_path):
    signoff = read(signoff_path)
    profile = read(profile_path)
    source = gate3["analysis_sources_sha256"]
    geometry = root / scene["geometry"]
    context = (root, output, scene, read(geometry), sha(geometry), profile, source)
    registered = {Path(path).name: root / path for group in ("positive_candidates", "safety_reversal", "safe_ranking_reversal")
                  for path in signoff_design[group]}
    by_panel = defaultdict(set)
    for group in signoff["reversals"].values():
        for pair in group:
            by_panel[pair["panel"]].update(pair["worlds"])
    for row in signoff["positive_mechanisms"]:
        by_panel[row["panel"]].add(row["world"])
    replays = {panel: _replay_panel(registered[panel], context, sorted(worlds)) for panel, worlds in by_panel.items()}
    checks = {"positive_mechanisms": [], "safety_reversal": [], "safe_ranking_reversal": []}
    for claim in signoff["positive_mechanisms"]:
        panel, world, arm = (claim[key] for key in ("panel", "world", "arm"))
        row = replays[panel][world][arm]
        require(row["roster_sha256"] == claim["roster_sha256"], f"Different roster in {panel}/{world}")
        checks["positive_mechanisms"].append({**claim, "space_safe": row["space_safe"],
                                             "capacity_exceedance": _flow_peaks(row), "confirmed": row["space_safe"] is True})
    for kind, cases in signoff["reversals"].items():
        for pair in cases:
            panel = pair["panel"]
            arms = pair["opposed_actions"]
            worlds = pair["worlds"]
            rows = [[replays[panel][world][arm] for arm in arms] for world in worlds]
            states = [[row["space_safe"] for row in side] for side in rows]
            deltas = [a["cost_person_s"] - b["cost_person_s"] for a, b in rows]
            both_directions = states in ([[True, False], [False, True]], [[False, True], [True, False]])
            safe_ranking = states == [[True, True], [True, True]] and deltas[0] * deltas[1] < 0
            checks[kind].append({"panel": panel, "worlds": worlds, "opposed_actions": arms, "space_safe": states,
                                 "cost_gaps_person_s": deltas, "capacity_exceedance": [[_flow_peaks(row) for row in side] for side in rows],
                                 "confirmed": both_directions if kind == "safety_reversal" else safe_ranking})
    matched = {key: sum(row["confirmed"] for row in cases) for key, cases in checks.items()}
    return {"capacity_profile": profile["id"], "analysis_source_sha256": sha(Path(__file__)),
            "history_signoff_sha256": sha(signoff_path), "checks": checks, "confirmed": matched,
            "pass_gate": matched["positive_mechanisms"] >= 2 and matched["safety_reversal"] >= 1
            and matched["safe_ranking_reversal"] >= 1}


def _flow_peaks(row):
    return {name: link["thresholds"]["1.0"]["worst_event"]["window"] for name, link in row["sections"].items()
            if link["thresholds"]["1.0"]["exceeds"]}
