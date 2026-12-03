"""Verify native products, thread receipts and physical pre-deployment histories without running a simulation."""
from pathlib import Path

from crowd_control_agent.analysis.benchmark_supplement import pedestrian_prefix
from crowd_control_agent.provenance import digest, freeze, read, sha


def verified_branch(directory, site, expected_hash, cut, threads=16):
    audit = "sensors" if site == "station" else "audit"
    branch_hashes = {}
    for stage in ("run", audit):
        path = directory/(stage + "_files.json")
        files = read(path)
        if stage == "run" and files.get(site+".mmdb") != expected_hash:
            raise ValueError(f"Unexpected physical database at {directory}")
        if any(sha(directory/name) != expected for name, expected in files.items()):
            raise ValueError(f"Changed native {stage} product at {directory}")
        branch_hashes[stage] = sha(path)
    config = read(directory/"run_job.json")["config"]
    receipt = read(directory/"run_receipt.json")
    if not receipt["success"] or config["simulation_threads"] != threads or receipt["simulation_threads"] != threads:
        raise ValueError(f"Native thread receipt differs at {directory}")
    result = read(directory/"result.json")
    if result["database"] != expected_hash or digest(read(directory/"observations.json")) != result["public"]:
        raise ValueError(f"Native outcome and issue packet differ at {directory}")
    prefix = pedestrian_prefix(directory, site, cut)
    return result, prefix, branch_hashes


def command(args, spec):
    if (args.config or args.bank_dir or args.workers not in (None, 1)
            or any((args.initializer, args.policy, args.assessment))):
        raise ValueError("Verify the complete native supplement against its independent reference")
    reference = read(args.workspace/spec["reference"])
    if read(args.reference) != reference:
        raise ValueError("Unexpected independent assignment")
    station = spec["benchmark"] == "station_platform_inspection"
    site = "station" if station else "gorge"
    directory = (args.out or args.workspace/"artifacts/unified").resolve()/spec["id"]
    registration = directory/"registration/design.json"
    design = read(registration)
    threads = design["simulation_threads" if station else "threads"]
    if design["preset" if station else "protocol"] != spec or design["reference"] != reference:
        raise ValueError("Native archive belongs to another experiment")
    test_file = "assignment.json" if station else "test.json"
    if sha(directory/"curator"/test_file) != design["test_commitment"]:
        raise ValueError("Independent assignment changed after registration")
    worlds = len(design["worlds"]) if station else len(spec["existing_residual_s"])*len(spec["new_dwell_s"])
    registered = sha(registration)
    prefixes = set()
    branch_hashes = {}
    totals = {}
    public = {}
    draws = {"development": spec["development"], "test": read(directory/"curator"/test_file)}
    for split, histories in draws.items():
        orders = reference["orders"] if split == "test" else [0]
        branches = 0
        public[split] = {}
        for h in range(1, len(histories)+1):
            history = {}
            for r in orders:
                for w in range(worlds):
                    cell = directory/split/f"h{h:02}"/f"r{r}"/f"w{w:02}"
                    data = cell/("measurements.json" if station else "pairs.json")
                    seal_key = "registration" if station else "design"
                    if read(cell/"seal.json") != {seal_key: registered, "result": sha(data)}:
                        raise ValueError(f"Changed scenario measurements at {cell}")
                    seen = read(data)
                    if station:
                        databases = {a: seen["results"][a]["database"] for a in design["controls"]}
                        cut = spec["platform_camera"]["cut_s"]
                    else:
                        databases = {a: seen["pairs"][a]["controlled_database"] for a in spec["controls"] if a != "two_way"}
                        baseline, = {v["baseline_database"] for v in seen["pairs"].values()}
                        databases["two_way"] = baseline
                        cut = read(cell/"two_way/run_job.json")["config"]["cutoff_s"]
                    rosters = set()
                    for action, expected in databases.items():
                        row, prefix, hashes = verified_branch(cell/action, site, expected, cut, threads)
                        if prefix != seen["prefix"]:
                            raise ValueError(f"Changed native pre-deployment history at {cell/action}")
                        prefixes.add(prefix)
                        rosters.add((row["demand"], row["public"], row["arrived"]))
                        branch_hashes[(cell/action).relative_to(directory).as_posix()] = hashes
                    if len(rosters) != 1:
                        raise ValueError(f"Unmatched people or public counts at {cell}")
                    if not history:
                        history = dict(issue_s=cut, at_issue=read((cell/next(iter(databases)))/"observations.json"))
                    if next(iter(rosters))[1] != digest(history["at_issue"]):
                        raise ValueError(f"Different public counts in the same history at {cell}")
                    branches += len(databases)
            if station:
                from crowd_control_agent.evaluation.platform_readings import inspect
                supplemental = {}
                for condition in spec["service_conditions"]:
                    tracks = {}
                    for error in spec["tracks"]:
                        packet = inspect(directory, spec, draws, dict(split=split, history=h, sensors="halls_and_platform",
                                                                     condition=condition, error=error))["at_issue"]
                        if packet[:-2] != history["at_issue"][str(error)]:
                            raise ValueError("The added camera changed the enrolled hall observations")
                        tracks[str(error)] = packet[-2:]
                    supplemental[condition] = tracks
                history["additional_at_issue"] = supplemental
            if any(t > at or at > cut for track in history["at_issue"].values() for t, at, _, _ in track):
                raise ValueError("Issue packet contains future observations")
            public[split][f"h{h:02}"] = history
        totals[split] = dict(histories=len(histories), world_orders=len(histories)*len(orders)*worlds, branches=branches)
    metadata = dict(design=registered, columns=["observed_at_s", "available_at_s", "counter", "people"], histories=public)
    report = Path(spec["record"])
    packets = args.workspace/report.with_stem(report.stem + "公开观测")
    freeze(packets, metadata)
    result = dict(registration=registered, assignment=design["test_commitment"], threads=threads, totals=totals,
                  distinct_physical_prefixes=len(prefixes), native_manifests=digest(branch_hashes),
                  public_observations=sha(packets), verifier=sha(Path(__file__)))
    previous=directory/"archive_verification.json"
    if previous.is_file():
        original=read(previous)
        if {**original,"verifier":result["verifier"]}!=result:
            raise ValueError("Native supplement verification differs from its original result")
        return original
    freeze(previous, result)
    return result
