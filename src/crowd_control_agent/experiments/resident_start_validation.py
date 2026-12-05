"""Validate revised initial placement using only roster and predecision native evidence."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

from ..evaluation.frozen_native_scores import committed
from ..provenance import digest, freeze, read, sha
from ..simulation import resident_placement as placement
from ..simulation import urban_gate1
from .urban_bank import require
from .urban_native_controls import branch_job


def verified(out, registration):
    path = out/"initialization_qualification.json"
    receipt = read(path)
    require(receipt["registration"] == registration and receipt["passed"] is True
            and sha(path) == read(out/"initialization_qualification.seal.json")["sha256"],
            "Unverified initial placement qualification")
    return receipt


def qualify(root, out, preset, study, workers):
    previous = root/preset["previous_score_archive"]
    require(sha(previous/"release.json") == study.contract["previous_registration"], "Changed QA comparison cohort")
    original = read(previous/"scoring_index.json")
    indices = {case.commitment: i for i, case in enumerate(study.cases)}
    selected, valid = {}, []
    for path in sorted((previous/"scores").glob("c*/o0/w*.json")):
        row = committed(path)
        ci, wi = indices[row["case"]], row["member"]
        require(row["registration"] == original["registration"] == study.contract["previous_registration"] and
                row["order"] == 0 and row["seed"] == study.cases[ci].seeds[0] and
                row["state_sha256"] == digest(study.cases[ci].worlds[wi]["state"]), "Changed old initialization receipt")
        if row["quality"]["initialization_complete"]:
            valid.append((ci, wi))
        else:
            selected[ci, wi] = "previous_cutoff_failure"
    require(selected and valid, "The repair validation requires both a previous failure and a positive control")
    selected[min(valid)] = "previous_cutoff_pass"
    failed_cases = sum(role == "previous_cutoff_failure" for role in selected.values())
    action = study.scene["actions"][0]

    def template(ci, wi, folder):
        case = study.cases[ci]
        return branch_job(root, folder, study.scene, study.protocol, case.history,
                          {"id": f"w{wi:03}", **case.worlds[wi]["state"]}, case.seeds[0], study.layout, action)

    settings = study.contract["resident_initialization"]
    key = placement.supports_key(template(0, 0, out/"qualification"))
    min_spacing = 2*(settings["radius_m"] + settings["min_pair_allowance_m"])
    support = {name: placement.support(key, name, min_spacing, settings["wall_clearance_m"], True)
               for name in placement.FLOORS}
    peaks = {}
    members = 0
    for ci, case in enumerate(study.cases):
        for wi, world in enumerate(case.worlds):
            roster = urban_gate1.build_roster(study.scene, study.protocol, case.history, world["state"],
                                             issue_anchored_resident_dwell=True)
            sizes = Counter(person["origin"] for person in roster if person["initial"])
            require(set(sizes) <= set(support) and all(n <= len(support[name]) for name, n in sizes.items()),
                    "A frozen resident roster exceeds the registered native footprint support")
            for name, n in sizes.items():
                if name not in peaks or n > peaks[name][0]:
                    peaks[name] = (n, (ci, wi))
            members += 1
    for _, member in peaks.values():
        selected.setdefault(member, "largest_initial_roster")
    registration = sha(out/"release.json")
    checks = list(sorted(selected))
    freeze(out/"qualification"/"reference.json",
           {"registration": registration, "cutoff_only": True, "complete_rosters_checked": members,
            "checks": [{"case": study.cases[ci].commitment, "member": wi, "role": selected[ci,wi]} for ci,wi in checks]})
    baseline = root/preset["original_initialization_evidence"] if "original_initialization_evidence" in preset else None
    if baseline:
        proof = read(baseline/"initialization_qualification.json")
        require(sha(baseline/"initialization_qualification.json") == preset["original_initialization_qualification_sha256"]
                and read(baseline/"qualification/reference.json")["checks"] == read(out/"qualification/reference.json")["checks"]
                and read(baseline/"release.json")["previous_registration"] == study.contract["previous_registration"],
                "The archived baseline does not cover these same predecision checks")

    def replay(spec):
        n, revised = spec
        ci, wi = checks[n]
        folder = out/"qualification"/f"p{n:02}"/("revised" if revised else "original")
        full = template(ci, wi, folder)
        job = {**full, "duration_frames": full["issue_frame"],
               "roster": [p for p in full["roster"] if p["arrival_frame"] < full["issue_frame"]]}
        job["roster_sha256"] = digest(job["roster"])
        if revised:
            prepared = placement.prepare_job(job, settings)
            placement.run_prepared(folder, prepared)
            evidence = read(folder/"resident_start.json")
        else:
            if baseline:
                folder = baseline/"qualification"/f"p{n:02}"/"original"
                job["folder"] = str(folder.resolve())
                require(digest(job) == digest(read(folder/"gate1_job.json")) and sha(folder/"gate1_launch.json") == proof["references"][n][0],
                        "Changed native initial-condition baseline")
                receipt = urban_gate1.verify_trial(folder)
            else:
                receipt = urban_gate1.run_trial(folder, job)
            evidence = placement.audit(folder, job, receipt)
        return {**evidence, "full_roster_sha256": full["roster_sha256"], "launch_sha256": sha(folder/"gate1_launch.json")}

    with ThreadPoolExecutor(max_workers=workers) as pool:
        trials = list(pool.map(replay, [(n, revised) for n in range(len(checks)) for revised in (False, True)]))
    pairs = list(zip(trials[::2], trials[1::2], strict=True))
    old_pass = old_failure = 0
    for key, (old, new) in zip(checks, pairs, strict=True):
        require(all(old[k] == new[k] for k in ("registered", "initial_ids_sha256", "roster_sha256", "full_roster_sha256")),
                "The repair changed registered residents or the arrival roster")
        old_pass += selected[key] == "previous_cutoff_pass" and old["missing_at_issue"] == 0
        old_failure += selected[key] == "previous_cutoff_failure" and old["missing_at_issue"] > 0
    result = {"registration": registration, "cutoff_only": True, "frozen_state_rosters_checked": members,
              "native_pairs": len(pairs), "previous_failures_enrolled": failed_cases, "old_failures_reproduced": old_failure,
              "old_positive_controls_reproduced": old_pass, "peak_supports_tested": len(peaks),
              "original_missing_at_issue_total": sum(old["missing_at_issue"] for old, _ in pairs),
              "revised_missing_at_issue_total": sum(new["missing_at_issue"] for _, new in pairs),
              "revised_pairs_complete": sum(new["quality_passed"] for _, new in pairs),
              "paired_public_prefixes_unchanged": sum(old["public_observation_sha256"] == new["public_observation_sha256"]
                                                       for old, new in pairs),
              "same_frozen_inputs": True, "references": [[a["launch_sha256"], b["launch_sha256"]] for a,b in pairs],
              "passed": old_failure == failed_cases and old_pass == 1 and all(n["quality_passed"] for _, n in pairs)}
    path = out/"initialization_qualification.json"
    freeze(path, result)
    freeze(out/"initialization_qualification.seal.json", {"sha256": sha(path)})
    require(result["passed"], "Revised native placement has not passed its predecision comparison")
    return result
