"""Advance urban acceptance without opening the formal bank before the gates pass."""

from argparse import Namespace

from .urban_bank import archived_inputs, load_design, registration, require
from ..config.experiment import identifier
from ..orchestration.native_capacity import THREADS
from ..provenance import digest, exclusive, freeze, read, sha, write
from ..simulation.urban_gate0 import verify_gate0


def candidate(root, preset, archive):
    design_preset = read(root / preset["candidate_preset"])
    scene, protocol, splits, paths = load_design(root, design_preset)
    registration(root, archive, archive / "release.json", [*paths.values(), preset["candidate_preset"]],
                 archived_inputs(scene, protocol, splits))
    native = verify_gate0(archive / "gate_0", scene)
    identity = {"candidate_release": sha(archive / "release.json"),
                "gate0_provenance": sha(archive / "gate_0/gate0_provenance.json"),
                "specification": preset.get("candidate_specification_sha256") or sha(root / preset["specification"])}
    return scene, protocol, splits, native, identity


def gate_status(output, gate, scene):
    path = output / f"gate{gate}_result.json"
    if not path.is_file():
        return {"status": "no_evidence", "pass_gate": False}
    recorded = read(path)
    if gate == 1:
        from ..simulation.urban_gate1 import assess_gate1, verify_trial
        branches = {name: verify_trial(output / "gate_1" / name) for name in ("u0", "west_detour", "east_detour")}
        expected = assess_gate1(branches)
    else:
        from ..simulation.urban_gate2 import verify_gate2
        expected = verify_gate2(output / "gate_2", scene)
    require(recorded == expected, f"Gate {gate} summary does not match the sealed native branches")
    return {"status": "passed" if recorded.get("pass_gate") is True else "incomplete",
            "pass_gate": recorded.get("pass_gate") is True, "evidence": path.name}


def prefix_audit(folder, split):
    from ..observations.urban_compatibility import available_values
    from ..simulation.urban_gate1 import verify_trial

    path = folder / "gate1_launch.json"
    if not path.exists():
        return {"available": False}
    receipt = verify_trial(folder)
    packet = read(folder / "observations.json")
    clocks = packet["observations"]
    issue = packet["issue_time"]
    rows = [{"channel": f"{row['camera']}/{signal}", "observed_at": row["observed_at"],
             "available_at": row["available_at"], "value": row[signal]} for row in clocks
            for signal in ("occupancy_people", "forward_crossings_people", "reverse_crossings_people")]
    released = available_values(rows, issue)
    require(len(released) == len(rows) and all(row["available_at"] - row["observed_at"] in (2, 3) for row in rows),
            "The native public prefix included a late row or unregistered lag")
    planned = {row["id"] for row in split}
    require(receipt["history_id"] in planned, "Development prefix came from a held-out history")
    require(digest(packet) == receipt["public_observation_sha256"], "Public prefix digest differs from the native seal")
    return {"available": True, "history": receipt["history_id"], "issue_s": issue, "camera_rows": len(clocks),
            "released_values": len(released), "packet_sha256": receipt["public_observation_sha256"]}


def paired_prefix(output, trial, result):
    # Each branch receipt has already been checked by the Gate 2 archive validator.
    folder = output / trial / result["pilot_id"]
    native = [read(folder / name / "gate1_receipt.json") for name, action in result["actions"].items()
              if action["native_run"]]
    fingerprints = {tuple(row[key] for key in ("preissue_roster_sha256", "preissue_state_sha256",
                                               "public_observation_sha256")) for row in native}
    return {"trial": trial, "arms": len(native), "common_prefix": len(fingerprints) == 1,
            "common_seed_and_threads": len({(row["seed"], row["simulation_threads"]) for row in native}) == 1}


def signed_gate2(root, preset, output, scene, gate3, fallback, verify):
    from ..evaluation.urban_capacity_admission import recheck_gate2_capacity
    from .urban_gate2_signoff import command as signoff

    settings = preset.get("gate2_signoff")
    if settings is None:
        return fallback
    archive = root / settings["archive"]
    history = archive / "gate2_review.json"
    if not history.is_file():
        return fallback
    path = root / settings["preset"]
    design = read(path)
    require(read(root / design["scene"]) == scene and archive.name == design["id"],
            "Gate 2 signoff is from another scene or release")
    checked = signoff(Namespace(stage="verify", workspace=root, out=archive.parent, reference=path, config=None,
                               workers=None, bank_dir=None, initializer=None, policy=None, assessment=None), design)
    result = {"pass_gate": checked["gate2_pass"], "status": "passed" if checked["gate2_pass"] else "incomplete",
              "evidence": history.relative_to(root).as_posix()}
    if "capacity_profile_sha256" in checked:
        require(checked["capacity_profile_sha256"] == gate3["analysis_sources_sha256"]["capacity_profile"],
                "Gate 2 and Gate 3 must use the same capacity profile")
        result["confirmed_with_current_capacity"] = checked["confirmed_with_current_capacity"]
        return result
    if result["pass_gate"] and "analysis_sources_sha256" in gate3:
        capacity = recheck_gate2_capacity(root, output, scene, root / preset["gate3"]["capacity_profile"],
                                          gate3, design, history)
        path = output / "gate2_capacity_recheck.json"
        if verify:
            require(path.is_file() and digest(read(path)) == digest(capacity), "Changed Gate 2 capacity recheck")
        else:
            freeze(path, capacity)
        result.update(pass_gate=capacity["pass_gate"], status="passed" if capacity["pass_gate"] else "capacity_recheck_incomplete",
                      capacity_evidence=path.name, confirmed_with_current_capacity=capacity["confirmed"])
    return result


def report(root, preset, output, scene, splits, gate0, identity, verify, legacy_release):
    from ..evaluation.open_scene_metric_replay import audit_gate3

    gate1 = output
    if not (gate1 / "gate1_result.json").is_file() and preset.get("gate1_archive"):
        archive = root / preset["gate1_archive"]
        if (archive / "gate1_result.json").is_file():
            previous = read(archive / "release.json")
            require(all(previous[k] == identity[k] for k in ("candidate_release", "gate0_provenance")),
                    "Archived Gate 1 belongs to a different candidate")
            gate1 = archive
    prefix = prefix_audit(gate1 / "gate_1/u0", splits["calibration"])
    gate1_result = gate_status(gate1, 1, scene)
    if gate1 != output:
        gate1_result["evidence"] = (gate1 / "gate1_result.json").relative_to(root).as_posix()
    filename = "gate3_scene_replay.json" if legacy_release else "gate3_metric_audit.json"
    gate3_path = output / filename
    if verify and not legacy_release:
        require(gate3_path.is_file(), "Run report to record the single-scene Gate 3 evidence before verify")
    gate3 = audit_gate3(root, output, scene, preset.get("gate3"))
    if verify and gate3_path.is_file():
        require(digest(read(gate3_path)) == digest(gate3), "Changed Gate 3 scene replay")
    else:
        freeze(gate3_path, gate3)
    source = root / "src/crowd_control_agent"
    gates = {"0": {"pass_gate": True, "status": "passed", "route_checks": len(gate0["checks"])},
             "1": gate1_result, "2": signed_gate2(root, preset, output, scene, gate3, gate_status(output, 2, scene),
                                                 verify and not legacy_release),
             "3": {"pass_gate": gate3["pass_gate"] is True, "status": gate3["status"], "evidence": filename},
             "4": {"pass_gate": False, "status": "candidate_bank_only",
                   "registered_recipes": {name: len(rows) for name, rows in splits.items()},
                   "compatibility_code_sha256": sha(source / "observations/urban_compatibility.py"),
                   "oracle_code_sha256": sha(source / "evaluation/urban_oracle.py"),
                   "missing": ["calibrated public observation operator", "native compatibility and oracle panels",
                               "independent regime and verification-coverage audit"]},
             "5": {"pass_gate": False, "status": "native_development_preflight_pending",
                   "native_prefix_check": prefix,
                   "targeted_confirmation_code_sha256": sha(source / "methods/assessment/targeted_confirmation.py"),
                   "missing": ["calibrated 0/15/25 percent noise and masked-camera coverage",
                               "B6/B7/Ours budget-32 native preflight", "complete leakage and manuscript audit"]}}
    prefixes = []
    if (output / "gate2_result.json").is_file():
        prefixes.append(paired_prefix(output, "gate_2", read(output / "gate2_result.json")))
    for trial in ("gate_2_reroute", "gate_2_reroute_fifo", "gate_2_graph", "gate_2_graph_fifo", "gate_2_fifo"):
        evidence = output / (trial + "_result.json")
        if not evidence.is_file():
            continue
        from ..simulation.urban_gate2 import verify_gate2
        checked = verify_gate2(output / trial, scene)
        require(read(evidence) == checked, f"Changed Gate 2 follow-up evidence: {trial}")
        gates["2"].setdefault("development_rechecks", []).append(evidence.name)
        prefixes.append(paired_prefix(output, trial, checked))
    gates["5"]["controlled_prefix_pairs"] = prefixes
    blocking = next((gate for gate, result in gates.items() if not result["pass_gate"]), None)
    result = {"gates": gates, "first_blocking_gate": blocking, "formal_benchmark_allowed": blocking is None}
    write(output / ("scene_acceptance_status.json" if legacy_release else "status.json"), result)
    return result


def command(args, preset):
    require(args.stage in ("plan", "register", "qualify", "report", "verify")
            and args.workers in (None, 1) and all(getattr(args, role) is None
            for role in ("initializer", "assessment", "policy", "bank_dir")),
            "Use plan, register, qualify, report or verify with a single native worker")
    root = args.workspace.resolve()
    output = (args.out or root / "artifacts/unified").resolve() / identifier(preset["id"])
    overlay = read(args.config) if args.config else {}
    require(not set(overlay) - {"candidate_archive", "gate", "route_choice", "gate_fifo"}
            and ("gate" not in overlay or args.stage == "qualify" and overlay["gate"] in (1, 2)),
            "Qualification may select Gate 1 or 2; other overrides are unsupported")
    require(("route_choice" not in overlay or overlay.get("gate") == 2
             and (type(overlay["route_choice"]) is bool or overlay["route_choice"] == "graph"))
            and ("gate_fifo" not in overlay or overlay.get("gate") == 2 and type(overlay["gate_fifo"]) is bool),
            "Actuation variants require explicit Gate 2 qualification")
    archive = (root / overlay.get("candidate_archive", preset["candidate_archive"])).resolve()
    scene, protocol, splits, gate0, identity = candidate(root, preset, archive)
    identity["specification"] = sha(root / preset["specification"])
    if preset.get("gate3"):
        definition = preset["gate3"]
        identity["gate3_definition_sha256"] = digest({"design": definition,
                                                      "capacity_profile": sha(root / definition["capacity_profile"])})
    signoff = preset.get("gate2_signoff", {})
    if "previous" in signoff:
        identity["gate2_signoff_sha256"] = digest({"preset": sha(root / signoff["preset"]), "archive": signoff["archive"]})
    result = {"release": str(output / "release.json"), "gate_0_verified": True,
              "simulation_threads": THREADS, "workers": 1}
    if args.stage == "plan":
        return {**result, "next_native_stage": "gate_1", "formal_benchmark_allowed": False}

    release = output / "release.json"
    with exclusive(output):
        if args.stage == "register":
            freeze(release, identity)
            return result
        archived = read(release) if release.is_file() else {}
        if ("previous" in signoff and "gate2_signoff_sha256" not in archived
                and args.stage in ("report", "verify")):
            identity.pop("gate2_signoff_sha256")
            preset = {**preset, "gate2_signoff": signoff["previous"]}
        old_spec = (archived.get("specification") if args.stage in ("report", "verify")
                    and archived.get("specification") in preset.get("archived_specifications", ()) else None)
        historical = {key: value for key, value in identity.items() if key != "gate3_definition_sha256"}
        legacy_release = old_spec is not None and archived == {**historical, "specification": old_spec}
        require(archived == identity or legacy_release, "Acceptance inputs are missing or changed")
        if args.stage == "verify":
            require(args.reference.resolve() == release, "Verify requires the acceptance release.json")
        if args.stage in ("report", "verify"):
            return {**result, "archived_gate0_threads": gate0["simulation_threads"],
                    **report(root, preset, output, scene, splits, gate0, identity, args.stage == "verify", legacy_release)}

        reference = {"histories": splits["calibration"]}
        qualification = {}
        if overlay.get("gate") in (None, 1):
            from ..simulation.urban_gate1 import run_gate1
            measured = run_gate1(root, output / "gate_1", scene, protocol, reference, threads=THREADS)
            write(output / "gate1_result.json", measured)
            qualification["gate_1"] = measured
        # Physical proofs may be collected while a failed Gate 1 criterion is investigated.
        # Only the ordered gates in the final status can release the formal experiment.
        if overlay.get("gate") in (None, 2):
            from ..simulation.urban_gate2 import run_gate2
            reroute = overlay.get("route_choice", False)
            fifo = overlay.get("gate_fifo", False)
            route_suffix = "_graph" if reroute == "graph" else "_reroute" if reroute else ""
            trial = "gate_2" + route_suffix + ("_fifo" if fifo else "")
            if reroute or fifo:
                measured = run_gate2(root, output / trial, scene, protocol, reference, threads=THREADS,
                                     route_choice=reroute, gate_fifo=fifo)
                write(output / (trial + "_result.json"), measured)
            else:
                measured = run_gate2(root, output / trial, scene, protocol, reference, threads=THREADS)
                write(output / "gate2_result.json", measured)
            qualification["gate_2"] = measured
        return {**result, **qualification, "formal_benchmark_allowed": False}
