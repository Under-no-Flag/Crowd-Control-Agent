"""Register proposed Mode B histories without promoting them to qualified data."""

from collections import Counter
from itertools import product
from math import isfinite
from pathlib import Path
import subprocess

from ..config.experiment import identifier, seeds as native_seeds
from ..provenance import digest, exclusive, freeze, read, sha


REGIMES = ("0", "I", "II", "III", "IV")
ROUTES = ("Q1", "Q2", "Q3a", "Q3b", "Q4a", "Q4b", "Q5", "Q6")
ACTIONS = ("u0", "u1a", "u1b", "u2", "u3", "u4")
CALIBRATION_QUOTAS = dict(zip(REGIMES, (1, 3, 3, 1, 2), strict=True))
VALIDATION_QUOTAS = dict(zip(REGIMES, (3, 6, 8, 3, 4), strict=True))
SCARCITY_QUOTAS = {"high": 3, "medium": 3, "dense": 2}
REPLICAS = {"search": 8, "certification": 4, "evaluation": 5}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def validate_scene(scene, geometry):
    require(scene["engine_version"] == "11.0.12.0" and scene["simulation_threads"] == 6,
            "Mode B requires MassMotion 11.0.12.0 with six threads")
    require(tuple(row["id"] for row in scene["routes"]) == ROUTES,
            "The eight registered origin/destination flows are required")
    locations = set(geometry["nodes"]) | set(scene["activities"])
    require(all(route[key] in locations for route in scene["routes"]
                for key in ("origin", "destination", "alternate_destination", "activity") if key in route),
            "A registered flow references an unknown location")
    actions = scene["actions"]
    require(tuple(action["id"] for action in actions) == ACTIONS,
            "Mode B requires the full six-action menu")
    require(actions[0]["staff_posts"] == actions[0]["activation_hurdle"] == 0,
            "The baseline should neither use staff nor have an activation hurdle")
    by_staff = sorted(actions[1:], key=lambda action: action["staff_posts"])
    require(all(type(a["staff_posts"]) is int and 0 < a["staff_posts"] <= scene["staff_posts_max"]
                and 0 <= a.get("traffic_control_posts_included", 0) <= a["staff_posts"]
                and isfinite(a["activation_hurdle"]) and a["activation_hurdle"] > 0 for a in by_staff),
            "An intervention has an invalid staffing or activation requirement")
    required_gain = [a["activation_hurdle"] for a in by_staff]
    require(required_gain == sorted(required_gain), "Activation hurdles decrease as staffing rises")


def validate_design(protocol, histories):
    require(protocol["pool_size"] == 96 and protocol["replicas"] == REPLICAS,
            "Mode B requires a 96-member compatibility pool and independent 8/4/5 seed streams")
    features = protocol["feature_bounds"]
    require(len(features) == 5 and all(len(interval) == 2 and all(map(isfinite, interval))
            and interval[0] < interval[1] for interval in features.values()),
            "Expected five finite, non-degenerate latent feature ranges")
    require(protocol["calibration_quotas"] == CALIBRATION_QUOTAS
            and protocol["validation_quotas"] == VALIDATION_QUOTAS
            and protocol["scarcity_quotas"] == SCARCITY_QUOTAS,
            "The Mode B calibration, validation or rarity quotas changed")
    require(4 <= len(protocol["pilot"]) <= 6 and protocol["special"],
            "Register four to six pilot designs and the diagnostic studies")
    require(len({row["id"] for row in protocol["pilot"]}) == len(protocol["pilot"])
            and all(low <= row[feature] <= high for row in protocol["pilot"]
                    for feature, (low, high) in features.items()), "Invalid pilot ID or latent state")
    special = protocol["special"]
    ood = special["ood"]
    require(ood["count"] == 12 and ood["closed_link"] == "western_bypass"
            and ood["remaining_alternate_link"] == "eastern_bypass" and ood["apply_at_issue"] is True
            and ood["training_overlap_allowed"] is False, "Invalid west-bypass OOD design")
    require(special["condition_verification"]["wait_s"] == [0, 10, 20, 40]
            and special["condition_verification"]["target_regime"] == "II",
            "Invalid regime II verification design")
    require(protocol["sample_period_s"] > 0 and protocol["issue_s"] > protocol["sample_period_s"],
            "Invalid observation sampling or issue clock")

    ids, seeds, prefixes = set(), set(), set()
    splits = {name: [] for name in ("calibration", "validation", "ood")}
    scarcity = Counter()
    for row in histories:
        key = identifier(row["id"])
        require(key not in ids, f"Duplicate history ID {key}")
        ids.add(key)
        split = row["split"]
        require(split in splits, f"Unknown split for {key}: {split}")
        target = row["target_regime"]
        require(target in REGIMES if split != "ood" else target is None,
                f"Invalid target regime for {key}")
        if split == "validation" and target == "II":
            require(row["scarcity"] in SCARCITY_QUOTAS, f"Missing rarity target for {key}")
            scarcity[row["scarcity"]] += 1
        else:
            require(row["scarcity"] is None, f"Unexpected rarity target for {key}")

        stream = [row["history_seed"]]
        for role, size in REPLICAS.items():
            values = native_seeds(row[f"{role}_seeds"])
            require(len(values) == size, f"Incorrect number of {role} seeds for {key}")
            stream.extend(values)
        require(all(type(value) is int and 0 < value <= 2**31 - 1 for value in stream)
                and len(set(stream)) == len(stream) and seeds.isdisjoint(stream),
                f"Random stream overlap or invalid seed in {key}")
        seeds.update(stream)

        demand = row["demand"]
        topology = "western_bypass_closed_at_issue" if split == "ood" else "base_v3"
        require(demand["network_variant"] == topology, f"Incorrect network variant for {key}")
        prefix_recipe = demand["preissue"]
        rates = prefix_recipe["route_rates_people_min"]
        require(set(rates) == set(ROUTES) and all(isfinite(v) and v >= 0 for v in rates.values())
                and demand["future_forecast"], f"Invalid demand recipe for {key}")
        prefix_key = digest(prefix_recipe)
        require(prefix_key not in prefixes, f"Duplicate pre-issue demand recipe in {key}")
        prefixes.add(prefix_key)
        splits[split].append(row)

    for name, quota in (("calibration", CALIBRATION_QUOTAS), ("validation", VALIDATION_QUOTAS)):
        require(Counter(row["target_regime"] for row in splits[name]) == quota,
                f"Incorrect history quotas for {name}")
    require(scarcity == SCARCITY_QUOTAS and len(splits["ood"]) == 12,
            "Incorrect validation rarity or OOD enrollment")
    cores = protocol["pilot_contract"]["prefix_recipes"]
    require(set(cores) == {row["prefix_group"] for row in protocol["pilot"]},
            "Missing or unexpected pilot prefix groups")
    calibration_ids = {row["id"] for row in splits["calibration"]}
    pilot_seeds = native_seeds([row["comparison_seed"] for row in cores.values()])
    require(all(row["calibration_history"] in calibration_ids for row in cores.values())
            and seeds.isdisjoint(pilot_seeds), "Pilot recipes must use calibration histories and fresh seeds")
    phase = special["phase_diagram"]
    axes, fixed = phase["axes"], phase["fixed_features"]
    require(len(axes) == 2 and set(axes).isdisjoint(fixed) and set(axes) | set(fixed) == set(features)
            and phase["fixed_prefix_group"] in cores and phase["action_pair"] == ["u1a", "u1b"],
            "Invalid phase diagram feature or action design")
    require(all(len(values) >= 2 and values == sorted(set(values))
                and all(features[name][0] <= value <= features[name][1] for value in values)
                for name, values in axes.items())
            and all(features[name][0] <= value <= features[name][1] for name, value in fixed.items()),
            "Phase diagram must stay within the registered feature bounds")
    return splits


def repository_commit(root):
    result = subprocess.run(["git", "rev-parse", "HEAD"], cwd=root, capture_output=True, text=True)
    return result.stdout.strip() if result.returncode == 0 else None


def load_design(root, preset):
    paths = {name: preset[name] for name in ("scene", "protocol", "holdout")}
    scene, protocol, reference = (read(root / paths[name]) for name in paths)
    splits = validate_design(protocol, reference["histories"])
    for asset in ("model", "geometry"):
        paths[asset] = scene[asset]
        require(sha(root / paths[asset]) == scene[f"{asset}_sha256"], f"Changed frozen {asset}")
    validate_scene(scene, read(root / paths["geometry"]))
    return scene, protocol, splits, paths


def archived_inputs(scene, protocol, splits):
    phase = protocol["special"]["phase_diagram"]
    axes = phase["axes"]
    points = [{**phase["fixed_features"], **dict(zip(axes, values, strict=True))}
              for values in product(*axes.values())]
    verification = protocol["special"]["condition_verification"]
    inspections = [dict(history=row["id"], sensor=sensor, wait_s=wait, observation_variant=variant)
                   for row in splits["validation"] if row["target_regime"] == "II"
                   for sensor, wait, variant in product(verification["sensors"], verification["wait_s"],
                                                        verification["observation_variants"])]
    return {
        "protocol.json": {"scene": scene, "protocol": protocol, "status": "candidate_registration"},
        "calibration/recipes.json": {"histories": splits["calibration"]},
        "calibration/phase_grid.json": {"settings": phase, "points": points, "status": "unrun_design"},
        "evaluation_inputs/validation_recipes.json": {"histories": splits["validation"]},
        "evaluation_inputs/ood_recipes.json": {"histories": splits["ood"]},
        "evaluation_inputs/verification_grid.json": {"settings": verification, "positions_and_times": inspections,
                                                      "status": "unrun_design"},
    }


def summary(preset, protocol, splits):
    return {
        "id": preset["id"],
        "status": "candidate_registration",
        "history_counts": {name: len(rows) for name, rows in splits.items()},
        "target_regimes": {"calibration": CALIBRATION_QUOTAS, "validation": VALIDATION_QUOTAS},
        "target_validation_ii_scarcity": SCARCITY_QUOTAS,
        "actions": list(ACTIONS),
        "pilot_designs": len(protocol["pilot"]),
        "target_pool_size_per_history": protocol["pool_size"],
        "planned_validation_oracle_branches": len(splits["validation"]) * len(ACTIONS) * REPLICAS["evaluation"],
        "qualified_history_count": 0,
        "formal_benchmark_allowed": False,
    }


def registration(root, folder, manifest, sources, contents, create=False):
    source_hashes = {path: sha(root / path) for path in sources}
    code_hash = digest(Path(__file__).read_text(encoding="utf-8"))
    if not create:
        require(manifest.is_file(), "Register the candidate bank before qualification or verification")
    for name, data in contents.items():
        path = folder / name
        if create:
            freeze(path, data)
        require(path.is_file() and digest(read(path)) == digest(data), f"Changed registered input: {name}")
    commit = read(manifest)["base_commit"] if manifest.exists() else repository_commit(root)
    expected = {
        "schema": 1, "status": "candidate_registration", "base_commit": commit,
        "registration_code_digest": code_hash,
        "sources": source_hashes,
        "files": {name: sha(folder / name) for name in contents},
    }
    if create:
        freeze(manifest, expected)
    require(read(manifest) == expected, "Candidate bank release does not match its inputs")


def command(args, preset):
    require(args.stage in ("plan", "register", "qualify", "verify") and args.workers in (None, 1)
            and all(getattr(args, key) is None for key in ("config", "initializer", "policy", "assessment", "bank_dir")),
            "Use plan, register, qualify or verify with the registered Mode B settings and one worker")
    root = args.workspace.resolve()
    folder = (args.out or root / "artifacts/unified").resolve() / identifier(preset["id"])
    scene, protocol, splits, paths = load_design(root, preset)
    result = summary(preset, protocol, splits)
    if args.stage == "plan":
        return result

    contents = archived_inputs(scene, protocol, splits)
    sources = [*paths.values(), f"config/experiments/presets/{args.preset}.json"]
    manifest = folder / "release.json"
    if args.stage == "verify":
        require(args.reference.resolve() == manifest, "Verify requires this bank's release.json as its reference")
    with exclusive(folder):
        registration(root, folder, manifest, sources, contents, create=args.stage == "register")
        if args.stage == "qualify":
            from ..simulation.urban_gate0 import run_gate0
            result["gate_0"] = run_gate0(root, folder / "gate_0", scene)
        if args.stage == "verify" and (folder / "gate_0/gate0_provenance.json").exists():
            from ..simulation.urban_gate0 import verify_gate0
            result["gate_0"] = verify_gate0(folder / "gate_0", scene)
    return {**result, "release": str(manifest), "registered_inputs_verified": True}
