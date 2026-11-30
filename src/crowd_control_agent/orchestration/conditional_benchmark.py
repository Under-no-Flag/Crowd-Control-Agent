"""CLI for the three-site benchmark with conditional operating envelopes."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from itertools import zip_longest
from inspect import getsource
from statistics import mean, stdev
import sys
from time import monotonic, sleep

from crowd_control_agent.evaluation.capacity_strata import certificate, next_cell
from crowd_control_agent.evaluation.benchmark import comparison
from crowd_control_agent.experiments.conditional_test_split import Benchmark
from crowd_control_agent.provenance import digest, exclusive, freeze, read, sha, write
from .native_capacity import queued_worker, reserve_workers


def prepare(bank):
    package = bank.root/"src/crowd_control_agent"
    sources = ("evaluation/benchmark.py","evaluation/capacity_strata.py","evaluation/station_routes.py",
               "evaluation/conditional_operations.py","evaluation/conditional_test.py",
               "orchestration/conditional_queries.py")
    # Distinct trials may legitimately arrive together. Serialize only the
    # registration and hash checks, releasing the lock before native work.
    deadline = monotonic()+60
    while True:
        try:
            with exclusive(bank.store/"prepare_lock"):
                from .native_source_profile import enrolled_sources
                with enrolled_sources(bank.store):
                    if bank.design["id"]=="trc_conditional_20261127_v2" and (bank.store/"disposition/final.json").is_file():
                        from crowd_control_agent.experiments.serial_benchmark import frozen_source
                        frozen_source(bank)
                    else:
                        bank.prepare()
                freeze(bank.store/"evaluation_design/v2/registration.json",
                       {**{path:sha(package/path) for path in sources},"classify":digest(getsource(classify))})
            return
        except RuntimeError as exc:
            if "already holds the lock" not in str(exc) or monotonic()>=deadline:
                raise
            sleep(0.2)


def classify(bank,split,site,h,rep):
    task = bank.task(split,site,h)
    controls = bank.base["sites"][site]["controls"]
    states = task["states"]
    rows, capacity, sources, demand = {}, {}, {}, {}
    prefix = None
    path = bank.store/"oracle"/split/site/f"h{h:02d}"/f"r{rep}.json"
    with exclusive(path.parent):
        order = [(0,controls[0])]
        if path.exists():
            order = [tuple(cell) for cell in read(path)["acquired"]]
        index = 0
        while True:
            w,a = order[index]
            r,folder = bank.branch(split,site,h,states[w],a,rep)
            clean = digest(read(folder/"observations.json")["0"])
            if (prefix is not None and prefix!=clean or demand.setdefault(w,r["demand"])!=r["demand"]):
                raise ValueError(f"Inconsistent conditioning or roster at {folder}")
            prefix = clean
            rows[w,a] = r
            sources[f"{w}/{a}"] = r["database"]
            if site=="station":
                capacity[w,a] = read(folder/"capacity.json")
            index += 1
            if index<len(order):
                continue
            result = certificate(site,controls,len(states),rows,capacity)
            if result["common"]:
                effects = {}
                for a in result["common"]:
                    pairs = [comparison(site,rows[w,a],rows[w,controls[0]]) for w in range(len(states))]
                    effects[a] = sum(p["completed_change"]>0 or p.get("approach_person_s_change",0)<0
                                     or p.get("service_cost_change_person_s",{}).get("60",0)<0 for p in pairs)
                result["worlds_with_strict_service_gain"] = effects
            result.update(clean_prefix=prefix,history=h,replicate=rep,site=site,split=split,
                          databases=sources,states=states,acquired=order)
            write(path,result)
            if result["category"]!="unresolved":
                return result
            order.append(next_cell(controls,len(states),rows,result))


def command(args):
    from crowd_control_agent.experiments.benchmark_revision import RevisedBenchmark
    preset = read(args.workspace/"config/experiments/presets"/(args.preset+".json"))
    if "supplement" in preset:
        from crowd_control_agent.experiments.publication_benchmark import PublicationBenchmark
        bank = PublicationBenchmark(args.workspace, args.out, read(args.workspace/preset["supplement"]))
    elif "amendment" in preset:
        from crowd_control_agent.experiments.amended_benchmark import AmendedBenchmark
        bank = AmendedBenchmark(args.workspace,args.out,read(args.workspace/preset["amendment"]))
        if "serial_execution" in preset:
            from crowd_control_agent.experiments.serial_benchmark import SerialBenchmark
            bank = SerialBenchmark(bank,preset["serial_execution"])
    else:
        bank = (RevisedBenchmark(args.workspace,args.out,read(args.workspace/preset["revision"]))
                if "revision" in preset else Benchmark(args.workspace,args.out))
    if any((args.initializer,args.policy,args.assessment,args.bank_dir)):
        raise ValueError("The native benchmark is independent of solution methods")
    if args.stage=="plan":
        return {"id":bank.design["id"],"sites":{n:{s:bank.histories(s,n) for s in ("development","test")}
                for n in bank.design["sites"]},"budgets":bank.design["budgets"],"replicates":bank.design["replicates"]}
    workers = args.workers or 1
    if workers!=1:
        raise ValueError("Use one worker per MassMotion host")
    split = "test" if args.stage=="evaluate" else "development"
    if args.stage in ("evaluate","score","verify") and (not args.reference or read(args.reference)!=bank.test):
        raise ValueError("Use the independently registered test manifest")
    opts = read(args.config) if args.config else {}
    amended = "amendment" in preset or "supplement" in preset
    if amended and args.stage=="diagnose" and not opts:
        from crowd_control_agent.evaluation.station_direction import diagnose
        return diagnose(bank)
    if amended and (args.stage in ("stratify","evaluate","strata-report","report") or
                    args.stage=="collect" and opts in ({"from_archives":True},{"completed_only":True})):
        from .amended_strata import command as amended_strata
        return amended_strata(bank,args,opts)
    threads = bank.thread_policy["threads"] if bank.design["id"]==bank.thread_policy["design"] else {"development":1,"test":1}
    if args.stage=="verify":
        if args.config:
            raise ValueError("Full verification uses the complete registered benchmark")
        if amended:
            from .amended_strata import verify
        else:
            from .benchmark_commissioning import verify
        return verify(bank,args,workers)
    if args.stage=="register" and args.config is None:
        prepare(bank)
        return read(bank.store/"curator/test_commitment.json")
    if args.stage in ("register","query","inspect","submit"):
        from .conditional_queries import access
        with reserve_workers(1,max(threads.values())):
            prepare(bank)
            while True:
                try:
                    active, timetable = bank, None
                    if hasattr(bank,"public_context"):
                        from crowd_control_agent.config.experiment import identifier
                        context = opts if args.stage=="register" else read(bank.store/"participants"/
                                  identifier(opts.get("trial"))/"registration.json")
                        active,timetable=bank.public_context(context.get("split","development"),context["site"],context["history"])
                        if timetable and args.stage=="query":
                            active.validate_state(context["site"],opts.get("state"))
                    response=access(active,args.stage,opts)
                    if timetable and args.stage=="register":
                        response["published_coach_timetable"]=timetable
                        if condition:=bank.spec["gorge"].get("public_operating_condition"):
                            response["published_operating_condition"]=condition
                    return response
                except RuntimeError as exc:
                    if "already holds the lock" not in str(exc):
                        raise
                    sleep(1)
    if args.stage=="score":
        from crowd_control_agent.evaluation.conditional_test import score
        if set(opts)!={"trial"}:
            raise ValueError("Select one sealed trial")
        with reserve_workers(1,threads["test"]):
            prepare(bank)
            return score(bank,opts["trial"])
    if args.stage=="qualify":
        from crowd_control_agent.evaluation.conditional_operations import qualify
        if set(opts)-{"site"}:
            raise ValueError("Optional selection is site")
        with reserve_workers(workers,threads["development"]):
            prepare(bank)
            with ThreadPoolExecutor(workers) as pool:
                return list(pool.map(lambda n:qualify(bank,n),[opts["site"]] if opts else bank.design["sites"]))
    if args.stage not in ("collect","stratify","evaluate","run","report","strata-report"):
        raise ValueError("Unsupported conditional benchmark stage")
    if set(opts)-{"site","history","replicate","state","control","delay_s"}:
        raise ValueError("Unknown benchmark selection")
    if args.stage!="run" and set(opts)&{"state","control","delay_s"}:
        raise ValueError("Explicit branches use the run stage")
    if "history" in opts and "site" not in opts:
        raise ValueError("Select the site for a history")
    sites = [opts["site"]] if "site" in opts else list(bank.design["sites"])
    jobs = [(n,h) for n in sites for h in ([opts["history"]] if "history" in opts else
                                          range(1,1+bank.histories(split,n)))]
    if args.stage in ("strata-report","report"):
        summary = release(bank)
        if args.stage=="strata-report":
            if not (bank.store/"design/registration.json").is_file():
                raise ValueError("No registered native benchmark in this storage root")
            write(bank.root/"doc/record/assets/2026-11-26_TRC条件工况基准核验.json",summary)
        return summary
    reservation = (queued_worker(threads[split]) if args.stage=="evaluate" and workers==1 and len(jobs)==1
                   else reserve_workers(workers,threads[split]))
    with reservation:
        prepare(bank)
        if args.stage in ("stratify","evaluate") and len(sites)>1:
            # Exercise all sites and load bands before repeating a long block of similar histories.
            bands = [(n,g) for n in sites if n=="station" for g in (0,2,1)]
            bands += [(n,g) for g in (0,2,1) for n in sites if n!="station"]
            groups = [[(s,h) for s,h in jobs if s==n and bank.task(split,s,h)["group"]==g]
                      for n,g in bands]
            jobs = [j for group in zip_longest(*groups) for j in group if j is not None]
            # Resume unfinished histories first. Certified histories still get
            # replayed against their original native receipts before this stage ends.
            orders = bank.test["replicates"] if split=="test" else [0]
            def finished(job):
                site,h = job
                folder = bank.store/"oracle"/split/site/f"h{h:02d}"
                return all((folder/f"r{rep}.json").is_file()
                           and read(folder/f"r{rep}.json")["category"]!="unresolved" for rep in orders)
            jobs.sort(key=finished)
        def one(job):
            site,h = job
            cfg = bank.task(split,site,h)
            if args.stage in ("collect","run"):
                r,folder = bank.branch(split,site,h,opts.get("state",cfg["states"][0]),
                    opts.get("control",bank.base["sites"][site]["controls"][0]),
                    opts.get("replicate",0),opts.get("delay_s",0))
                result = dict(site=site,history=h,database=r["database"],prefix=digest(read(folder/"observations.json")["0"]))
                if args.stage=="collect" and opts.get("replicate",0)==0:
                    freeze(bank.store/"history_index"/split/site/f"h{h:02}.json",
                           dict(**result,source=folder.relative_to(bank.store.parent).as_posix()))
                return result
            reps = [opts["replicate"]] if "replicate" in opts else bank.test["replicates"] if split=="test" else [0]
            return [classify(bank,split,site,h,rep)["category"] for rep in reps]
        def acquire(job):
            site,h = job
            try:
                result = one(job)
            except Exception as exc:
                write(bank.store/"attempt_errors"/split/site/f"h{h:02}.json",{"stage":args.stage,"error":str(exc)})
                print(f"{split}/{site}/h{h:02}: {exc}",file=sys.stderr,flush=True)
                raise
            print(f"{args.stage} verified {split}/{site}/h{h:02}",file=sys.stderr,flush=True)
            return result
        with ThreadPoolExecutor(workers) as pool:
            return list(pool.map(acquire,jobs))


def archived_anchor(bank, split, site, row):
    baseline = bank.base["sites"][site]["controls"][0]
    folder = bank.store/split/site/f'h{row["history"]:02d}'/digest(row["states"][0])/"r0/t0"/baseline
    if (folder/"inherited.json").is_file():
        link = read(folder/"inherited.json")
        folder = bank.store.parent/link["source"]
        if sha(folder/"branch.json") != link["receipt"]:
            raise ValueError("Inherited native receipt changed")
    return folder


def release(bank):
    output = {"design":bank.design["id"],"independent_split":bank.test["id"]}
    output["native_thread_enrollments"] = {f.stem:sha(f) for f in
                                          (bank.store/"design/execution_revisions").glob("*.json")}
    output["archive_verifier_revisions"] = {f.stem:sha(f) for f in
                                           (bank.store/"design/verifier_revisions").glob("*.json")}
    for split in ("development","test"):
        output[split] = {}
        for site in bank.design["sites"]:
            files = sorted((bank.store/"oracle"/split/site).glob("h*/r*.json"))
            rows = [read(f) for f in files]
            index = [read(f) for f in (bank.store/"history_index"/split/site).glob("h*.json")]
            for item in index:
                folder = bank.store.parent/item["source"]
                if (read(folder/"result.json")["database"]!=item["database"] or
                    digest(read(folder/"observations.json")["0"])!=item["prefix"]):
                    raise ValueError(f"Development history index changed at {folder}")
            anchors = {r["history"]:r["prefix"] for r in index}
            for r in rows:
                anchors.setdefault(r["history"],r["clean_prefix"])
            if (len(set(anchors.values()))!=len(anchors) or
                any(anchors[r["history"]]!=r["clean_prefix"] for r in rows)):
                raise ValueError(f"Repeated history or inconsistent clean prefix in {split}/{site}")
            done = [r for r in rows if r["category"]!="unresolved" and r["replicate"]==0]
            repeats = {(r["history"],r["replicate"]):r["category"] for r in rows if r["category"]!="unresolved"}
            complete = [r for r in done if all((r["history"],i) in repeats for i in bank.test["replicates"])]
            classes = Counter(r["category"] for r in done)
            required = {"common_admissible_alternative","no_common_alternative_with_reversal","all_controls_overloaded"}
            by_order = {str(i):dict(Counter(label for (_,rep),label in repeats.items() if rep==i))
                        for i in (bank.test["replicates"] if split=="test" else [0])}
            output[split][site] = dict(registered=bank.histories(split,site),verified=len(done),
                distinct_clean_prefixes=len(anchors),classes=dict(classes),missing_classes=sorted(required-classes.keys()),
                classes_by_order=by_order,all_orders_cover_three_classes=all(required<=v.keys() for v in by_order.values()),
                repeated_histories=len(complete),stable_across_orders=sum(
                    all(repeats[r["history"],i]==r["category"] for i in bank.test["replicates"]) for r in complete),
                measured_cells=sum(r["measured_cells"] for r in rows),
                receipts={f.parent.name+"/"+f.stem:sha(f) for f in files})
            if split=="development":
                output[split][site]["history_evidence"] = [{
                    "history":r["history"],"category":r["category"],"common":r["common"],
                    "strict_service_gain_by_control":r.get("worlds_with_strict_service_gain",{}),
                    "reversals":r["reversals"],"worlds":len(r["states"]),
                    "measured_cells":r["measured_cells"]} for r in done]
            if site=="gorge":
                from crowd_control_agent.evaluation.entry_counter import verified_entry_prefix
                folders = {r["history"]:bank.store.parent/r["source"] for r in index}
                folders.update({r["history"]:archived_anchor(bank,split,site,r) for r in rows if r["replicate"]==0})
                counters = [verified_entry_prefix(folder) for folder in folders.values()]
                output[split][site]["native_entry_counter_samples"] = sum(map(len,counters))
                output[split][site]["distinct_native_entry_prefixes"] = len({digest(p) for p in counters})
    output["native_qualification"] = {f.stem:{"receipt":sha(f),**read(f)}
                                     for f in (bank.store/"qualification").glob("*.json")}
    commitment = bank.store/"curator/test_commitment.json"
    if commitment.exists():
        output["test_commitment"] = read(commitment)
    acceptance = bank.store/"acceptance/station_interface.json"
    output["independent_interface_check"] = read(acceptance) if acceptance.exists() else None
    output["fully_verified"] = (len(output["native_qualification"])==len(bank.design["sites"]) and commitment.exists()
        and acceptance.exists()
        and all(row["verified"]==row["registered"] and row["all_orders_cover_three_classes"]
                and (split=="development" or row["repeated_histories"]==row["registered"])
                for split in ("development","test") for row in output[split].values()))
    # The first state in each registered band is a site-specific baseline, so retain
    # the actual exposure with each cost instead of pooling different visitor loads.
    anchors = {}
    waterfront = {f.stem:bank.store.parent/read(f)["source"] for f in
                  (bank.store/"history_index/development/bund_waterfront").glob("h*.json")}
    for f in (bank.store/"oracle/development/bund_waterfront").glob("h*/r0.json"):
        row = read(f)
        waterfront[f.parent.name] = archived_anchor(bank,"development","bund_waterfront",row)
    for history,d in waterfront.items():
        usual = read(d/"result.json")
        anchors[history] = dict(births=usual["births"],completed=usual["exits"],blocked=usual["blocked"],
            terminal_blocked=usual["terminal_blocked"],cost=usual["cost_by_terminal_weight"]["60"],
            parameters=usual["parameters"],entrance_peaks=usual["entrance_peaks"],database=usual["database"])
    costs = [v["cost"] for v in anchors.values()]
    output["waterfront_baseline"] = dict(histories=anchors, mean=mean(costs) if costs else None,
                                          sample_sd=stdev(costs) if len(costs)>1 else None)
    archive = bank.store.parent/bank.base["id"]/"bund_waterfront"
    if archive.is_dir():
        counts = Counter()
        rejected = []
        for path in sorted(archive.glob("h*/w*/*/result.json")):
            if path.parent.name=="two_way":
                continue
            counts["candidates"] += 1
            base = path.parents[1]/"two_way/result.json"
            if not base.exists():
                continue
            row = read(path)
            outcome = comparison("bund_waterfront",row,read(base))
            counts["paired"] += 1
            counts["space_pass"] += row["spatial_pass"]
            counts["joint_pass"] += outcome["passes"]
            if row["spatial_pass"] and not outcome["passes"]:
                rejected.append(dict(cell=path.parent.relative_to(archive).as_posix(),
                    db=row["database"],usual=read(base)["database"],change=outcome))
        output["historical_waterfront_rescore"] = dict(counts=dict(counts),rejected=rejected)
    return output
