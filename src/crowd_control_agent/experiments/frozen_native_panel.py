"""Collect native, paired certification orders for an already registered cohort."""
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from pathlib import Path

from ..config.experiment import identifier
from ..evaluation import blind_order_review, urban_oracle
from ..evaluation import urban_heldout_truth as native_scores
from ..evaluation.urban_compatibility_projection import project_readings
from ..evaluation.urban_prefix_calibration import forecast_domain, summarize
from ..observations.urban_compatibility import compatible_pool
from ..orchestration.native_capacity import MAX_WORKERS, THREADS
from ..provenance import digest, exclusive, freeze, read, sha
from ..simulation import urban_gate1
from .single_scene_reference_intake import enrollment
from .urban_bank import require
from .urban_heldout_truth import native_path
from .urban_native_controls import branch_job


@dataclass
class Case:
    history: dict
    seeds: list
    worlds: list
    centre: int
    commitment: str
    verification: dict


@dataclass
class Study:
    scene: dict
    protocol: dict
    layout: dict
    capacity: dict
    settings: dict
    cases: list
    contract: dict


def study(root, preset):
    cohort = read(root / preset["cohort_preset"])
    intake_config = read(root / preset["intake_preset"])
    archive = root / cohort["intake_dir"]
    require(sha(archive/"release.json") == cohort["registration_sha256"] and
            sha(archive/"intake.json") == cohort["intake_sha256"] and
            sha(root/cohort["policy_menu"]) == cohort["policy_menu_sha256"], "Changed frozen cohort, intake or menu")
    release, intake = read(archive/"release.json"), read(archive/"intake.json")
    enrolled, jobs, forecasts, scene, protocol, minute, operator, matrix = enrollment(root, archive, intake_config)
    require(release == enrolled, "Registered prefix jobs or observation model changed")
    blind_order_review.make_cohort(release, intake, cohort["registration_sha256"])
    inputs = read(root / preset["scoring_preset"])
    bank = root / inputs["candidate_archive"]
    recipes = {}
    for path in (bank/"calibration/recipes.json", bank/"evaluation_inputs/validation_recipes.json"):
        for row in read(path)["histories"]:
            recipes[row["id"]] = row["demand"]
    acceptance = root / inputs["acceptance_archive"]
    gates = read(acceptance/"status.json")["gates"]
    capacity_file = root / inputs["capacity_profile"]
    require(all(gates[str(n)]["pass_gate"] is True for n in range(4)) and
            read(acceptance/gates["3"]["evidence"])["analysis_sources_sha256"]["capacity_profile"] ==
            read(root/gates["2"]["evidence"])["capacity_profile_sha256"] == sha(capacity_file),
            "The capacity rules differ from the accepted Gate 2/3 evidence")
    capacity = read(capacity_file)
    layout = read(root/intake_config["native_archive"]/"release.json")["layout"]
    require(capacity["scene_id"] == scene["id"] and capacity["control_layout_id"] == layout["id"],
            "Wrong scene or control layout for native scoring")
    settings = read(root/inputs["native_controls"])["scoring"]
    evidence = {row["id"]: row for row in intake["history_evidence"]}
    cases = []
    issue = protocol["issue_s"]
    for row, (folder, job, _) in zip(release["reference_histories"], jobs, strict=True):
        name = row["id"]
        certify = row["streams"]["certification"]
        demand = recipes[row["source_id"]]
        manifests = read(folder/"gate1_launch.json")
        files = read(folder/"gate1_files.json")
        require(row["source_sha256"] == digest(demand) and row["job_sha256"] == digest(job)
                and sha(folder/"gate1_launch.json") == intake["native_launches"][folder.relative_to(archive).as_posix()]
                and sha(folder/"gate1_files.json") == manifests["gate1_files.json"]
                and sha(folder/"observations.json") == files["observations.json"], "Changed reference packet or demand")
        noisy = summarize(read(folder/"observations.json"), issue, noise=intake_config["pool_noise_fraction"],
                          seed=row["streams"]["noise"][0])
        public = project_readings(noisy, minute, operator, matrix, issue)
        adjusted = {**operator, "feature_bounds": forecast_domain(operator["feature_bounds"], forecasts[name])}
        worlds = compatible_pool(public, issue, adjusted, size=intake_config["size"], seed=row["streams"]["pool"][0])["worlds"]
        require(digest(public) == evidence[name]["issued_features_sha256"] and
                digest(worlds) == evidence[name]["pool_members_sha256"] and len(worlds) == blind_order_review.WORLDS,
                "Reconstructed public readings or compatible states differ from the frozen intake")
        history = {"id": name, "history_seed": row["streams"]["roster"][0], "demand": demand}
        centre = min(range(len(worlds)), key=lambda i: worlds[i]["distance"])
        verification = evidence[name].get("independent_field_subsets", {})
        require(isinstance(verification, dict) and set(verification) <= {a["id"] for a in scene["actions"][1:]}
                and all(isinstance(subset, list) and len(set(subset)) == len(subset) and
                        all(type(i) is int and 0 <= i < len(worlds) for i in subset) for subset in verification.values()),
                "Invalid independently registered field-check subset")
        cases.append(Case(history, certify, worlds, centre, digest([row["job_sha256"], digest(worlds), certify]), verification))
    package = Path(__file__).resolve().parents[1]
    sources = [Path(__file__), Path(native_scores.__file__), Path(urban_oracle.__file__),
               *sorted((package/"simulation").glob("urban_*.py")),
               *[package/name for name in ("analysis/urban_capacity.py", "analysis/gate1_trajectory_review.py",
                 "evaluation/open_scene_metric_replay.py", "evaluation/open_scene_metrics.py", "evaluation/frozen_native_scores.py",
                 "evaluation/urban_gate2_replay.py", "evaluation/urban_route_construction.py",
                 "experiments/urban_gate2_reversal.py", "experiments/urban_native_controls.py",
                 "simulation/massmotion.py", "orchestration/native_capacity.py")]]
    actions = [a["id"] for a in scene["actions"]]
    require(len(actions) == len(set(actions)) == 6 and actions[0] == "u0", "Incomplete frozen protective menu")
    contract = {"preset": digest(preset), "intake": cohort["intake_sha256"], "reference": cohort["registration_sha256"],
                "capacity": sha(capacity_file), "scoring": settings, "model": scene["model_sha256"],
                "menu": cohort["policy_menu_sha256"], "native_threads": THREADS, "max_workers": MAX_WORKERS,
                "case_commitments": [c.commitment for c in cases], "pool_size": blind_order_review.WORLDS,
                "order": "first registered certification order; final evaluation streams reserved",
                "centre": "minimum frozen observation distance; first pool index breaks ties",
                "checks": "use only independently committed field verification subsets",
                "evidence": "retain original pilot group, verify temporary native files then retain nonspatial paired scores, launch and product manifests",
                "field_subsets_present": sum(bool(c.verification) for c in cases),
                "analysis": {p.relative_to(package).as_posix(): sha(p) for p in sources},
                "formal_benchmark_allowed": False}
    if "initial_resident_method" in preset:
        from ..simulation import resident_placement
        from . import resident_start_validation

        previous = root/preset["previous_score_archive"]/"release.json"
        require(sha(previous) == preset["previous_registration_sha256"], "Changed original native cohort release")
        original = read(previous)
        bound = ("intake", "reference", "capacity", "scoring", "model", "menu", "case_commitments",
                 "pool_size", "order", "centre", "checks", "field_subsets_present", "native_threads", "max_workers")
        require(all(contract[k] == original[k] for k in bound), "The initialization revision changed a frozen study input")
        require(preset["initial_resident_method"] == resident_placement.METHOD, "Unknown resident initializer")
        contract["resident_initialization"] = resident_placement.policy(scene["model"])
        contract["previous_registration"] = sha(previous)
        for file in (Path(resident_placement.__file__), resident_placement.WORKER, Path(resident_start_validation.__file__)):
            contract["analysis"][file.relative_to(package).as_posix()] = sha(file)
    return Study(scene, protocol, layout, capacity, settings, cases, contract)


def collect_group(root, folder, data, case, member, order, workers, progress=None):
    history = case.history
    state = {"id": f"w{member:03}", **case.worlds[member]["state"]}
    seed = case.seeds[order]

    def collect(action):
        branch = native_path(folder, history["id"], seed, action["id"])
        job = branch_job(root, branch, data.scene, data.protocol, history, state, seed, data.layout, action)
        if "resident_initialization" in data.contract:
            from ..simulation import resident_placement
            prepared = resident_placement.prepare_job(job, data.contract["resident_initialization"])
            return resident_placement.run_prepared(branch, prepared)["simulation_threads"]
        return urban_gate1.run_trial(branch, job)["simulation_threads"]

    with ThreadPoolExecutor(max_workers=workers) as pool:
        pending = [pool.submit(collect, action) for action in data.scene["actions"]]
        for done, future in enumerate(as_completed(pending), 1):
            require(future.result() == THREADS, "Wrong native thread count")
            if progress:
                progress(done)


def command(args, preset):
    require(args.stage in ("register", "plan", "collect", "run", "report", "verify", "qualify") and
            not any(getattr(args, opt) for opt in ("config", "bank_dir", "initializer", "policy", "assessment")) and
            args.workers in ((None, 1, MAX_WORKERS) if args.stage in ("run", "collect", "qualify") else (None,)),
            "Use the frozen study settings and up to two native workers")
    root = args.workspace.resolve()
    out = (args.out or root/"artifacts/unified").resolve() / identifier(preset["id"])
    registration = out/"release.json"
    if args.stage in ("report", "verify"):
        from ..evaluation.frozen_native_scores import report
        return report(out, args.reference)
    data = study(root, preset)
    plan = {"candidates": len(data.cases), "states_per_candidate": blind_order_review.WORLDS, "actions": 6,
            "first_order_branches": len(data.cases) * blind_order_review.CELLS, "threads_per_branch": THREADS}
    if args.stage == "plan":
        return plan
    with exclusive(out):
        if args.stage == "register":
            freeze(registration, data.contract)
            return {**plan, "registration": sha(registration)}
        require(read(registration) == data.contract, "Changed registration or implementation")
        if args.stage == "qualify":
            from .resident_start_validation import qualify
            require("resident_initialization" in data.contract, "This preset does not change resident placement")
            return qualify(root, out, preset, data, args.workers or MAX_WORKERS)
        if "resident_initialization" in data.contract:
            from .resident_start_validation import verified
            verified(out, sha(registration))
        from ..evaluation.frozen_native_scores import run
        return run(root, out, data, args.workers or MAX_WORKERS, first_group_only=args.stage == "collect")
