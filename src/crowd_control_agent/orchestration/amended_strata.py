"""Carry signed unaffected classifications forward and acquire changed physical cases."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from crowd_control_agent.evaluation.bund_dwell_support import partition, read_cutoff
from crowd_control_agent.experiments.benchmark_threads import thread_count
from crowd_control_agent.orchestration.conditional_benchmark import classify, prepare
from crowd_control_agent.orchestration.native_capacity import queued_worker
from crowd_control_agent.provenance import digest, exclusive, freeze, read, sha, write


def prime_archives(bank, split, site, h, rep):
    """Start the standard classifier from already measured cells in the new support."""
    from crowd_control_agent.evaluation.capacity_strata import certificate

    src = bank.physical_source(split, site, h)
    if not src:
        return
    old, task = src.task(split,site,h), bank.task(split,site,h)
    if old == task or any(task[k] != old[k] for k in ("seed","order","level","overrides")):
        return
    if thread_count(bank.thread_policy,bank.design["id"],split,site,h) != thread_count(
            src.thread_policy,src.design["id"],split,site,h):
        return
    controls = bank.base["sites"][site]["controls"]
    path = bank.store / "oracle" / split / site / f"h{h:02}" / f"r{rep}.json"
    if path.exists():
        return
    rows, capacity, cells = {}, {}, []
    with exclusive(path.parent):
        if path.exists():
            return
        for w, state in enumerate(task["states"]):
            if state not in old["states"]:
                continue
            family = src.store / split / site / f"h{h:02}" / digest(state) / f"r{rep}" / "t0"
            for a in controls:
                if not any((family / a / n).is_file() for n in ("branch.json","inherited.json")):
                    continue
                if a != controls[0] and (w,controls[0]) not in rows:
                    continue
                row, folder = bank.branch(split,site,h,state,a,rep)
                rows[w,a] = row
                if site == "station":
                    capacity[w,a] = read(folder / "capacity.json")
                cells.append((w,a))
            if cells and certificate(site,controls,len(task["states"]),rows,capacity)["category"] != "unresolved":
                break
        if cells:
            # classify replays every cell and verifies the common history, roster and
            # physical constraints before signing a classification in the new edition.
            write(path, dict(category="unresolved", acquired=cells, source_design=src.design["id"]))


def certificate_hash(source, split, site, h, rep, spec):
    if hasattr(source,"spec"):
        return read(source.store/"case_seals"/split/site/f"h{h:02}/r{rep}.json")["certificate"]
    if split=="development":
        release=read(source.root/spec["parent_development_release"])
        if release["design"]!=source.design["id"]:
            raise ValueError("Unexpected development release")
        return release["development"][site]["receipts"][f"h{h:02}/r{rep}"]
    final=read(source.store/"disposition/final.json")
    if final["schedule"]!=sha(source.store/"curator/test_schedule.json"):
        raise ValueError("Unexpected parent held-out assignment")
    return final["histories"][f"{site}/h{h:02}"]["orders"][str(rep)]["sha256"]


def classify_cached(bank, split, site, h, rep):
    """Use the original stopping rule without reserving a simulator for disk reads."""
    path = bank.store / "oracle" / split / site / f"h{h:02}" / f"r{rep}.json"
    if not path.exists():
        return None
    states = bank.task(split,site,h)["states"]
    available = {(digest(states[w]), a) for w, a in read(path)["acquired"]}

    class MissingBranch(Exception):
        pass

    class Archives:
        def __getattr__(self, name):
            return getattr(bank, name)

        def branch(self, split, site, h, state, action, rep):
            if (digest(state), action) not in available:
                raise MissingBranch
            cell = bank.store / split / site / f"h{h:02}" / digest(state) / f"r{rep}" / "t0" / action
            if not any((cell / name).is_file() for name in ("branch.json","inherited.json")):
                raise MissingBranch
            return bank.branch(split,site,h,state,action,rep)

    try:
        return classify(Archives(),split,site,h,rep)
    except MissingBranch:
        return None


def finish(bank,split,site,h,rep):
    path=Path(f"{split}/{site}/h{h:02}/r{rep}.json")
    cert=bank.store/"oracle"/path
    seal=bank.store/"case_seals"/path
    task=bank.task(split,site,h)
    source=bank.physical_source(split,site,h)
    with exclusive(seal.parent):
        if seal.exists():
            if read(seal)["certificate"]!=sha(cert):
                raise ValueError(f"Changed classification at {cert}")
            return
        origin=None
        if source and source.task(split,site,h)==task:
            original=source.store/"oracle"/path
            expected=certificate_hash(source,split,site,h,rep,bank.spec)
            if sha(original)!=expected:
                raise ValueError(f"Source classification differs from release at {original}")
            row=read(original)
            origin=dict(design=source.design["id"],certificate=expected)
            freeze(cert,row)
        else:
            prime_archives(bank,split,site,h,rep)
            row=classify_cached(bank,split,site,h,rep)
            if row is None:
                with queued_worker(thread_count(bank.thread_policy,bank.design["id"],split,site,h)):
                    row=classify(bank,split,site,h,rep)
        if ((row["site"],row["history"],row["split"],row["replicate"],row["states"])!=
                (site,h,split,rep,task["states"]) or row["category"]=="unresolved"):
            raise ValueError("Incomplete or mismatched physical classification")
        support=None
        if site=="bund_waterfront" and task["group"]==0:
            if origin and hasattr(source,"spec"):
                support=read(source.store/"case_seals"/path)["cutoff_support"]
            else:
                base=bank.base["sites"][site]["controls"][0]
                _,folder=bank.branch(split,site,h,task["states"][0],base,rep)
                active=read_cutoff(folder)
                eligible=partition(task["states"],active)
                support=dict(oldest_age_s=max((a for _,_,a in active),default=None),ongoing=len(active),
                             eligible=len(eligible),registered=len(task["states"]),events=sha(folder/"events.csv"))
            if support["eligible"]!=len(task["states"]):
                raise ValueError("Revised dwell bounds do not cover the observed past")
        record=dict(certificate=sha(cert),origin=origin,cutoff_support=support)
        if site=="gorge" and source is None and "gorge" in bank.spec:
            from crowd_control_agent.analysis.benchmark_supplement import pedestrian_prefix
            from crowd_control_agent.experiments.gorge_arrivals import useful_pair
            effects={}
            for action in row["common"]:
                pairs=[]
                for state in task["states"]:
                    baseline, ref = bank.branch(split,site,h,state,"two_way",rep)
                    trial, folder = bank.branch(split,site,h,state,action,rep)
                    cutoff=bank.templates[site]["cut"]
                    past=pedestrian_prefix(ref,site,cutoff)
                    if (past!=pedestrian_prefix(folder,site,cutoff) or baseline["demand"]!=trial["demand"] or
                            baseline["arrived"]!=trial["arrived"]):
                        raise ValueError("Scenic action changed the pre-deployment population or its assigned visits")
                    pair=useful_pair(baseline,ref,trial,folder,bank.spec["gorge"]["spatial"])
                    pair.update(prefix=past,arrivals=trial["arrived"],baseline_final=baseline["final"],controlled_final=trial["final"])
                    if bank.spec["gorge"].get("require_full_clearance"):
                        pair["useful"] &= baseline["final"]==trial["final"]==trial["arrived"]
                    pairs.append(pair)
                    if action=="meter" and not trial["closes"]:
                        pairs[-1]["useful"]=False
                effects[action]=dict(worlds=len(pairs), useful=sum(p["useful"] for p in pairs), pairs=pairs)
            record["scenic_effects"]=effects
        freeze(seal,record)


def summary(bank,split):
    sites={}
    for site in bank.design["sites"]:
        eligible=range(1,bank.histories(split,site)+1)
        orders=bank.test["replicates"] if split=="test" else [0]
        cases={}
        for h in eligible:
            per_order={}
            for rep in orders:
                path=Path(f"{split}/{site}/h{h:02}/r{rep}.json")
                seal=bank.store/"case_seals"/path
                if not seal.exists():
                    continue
                receipt=read(seal)
                cert=bank.store/"oracle"/path
                if receipt["certificate"]!=sha(cert):
                    raise ValueError(f"Changed certificate at {cert}")
                row=read(cert)
                per_order[str(rep)]=dict(category=row["category"],common=row["common"],
                    prefix=row["clean_prefix"],worlds=len(row["states"]),**receipt)
            if per_order:
                if len({r["prefix"] for r in per_order.values()})!=1:
                    raise ValueError("Future order changed the prefix")
                cases[f"h{h:02}"]=per_order
        if len({next(iter(c.values()))["prefix"] for c in cases.values()})!=len(cases):
            raise ValueError(f"Repeated public histories in {site}/{split}")
        sites[site]=dict(registered=len(eligible),complete=sum(len(c)==len(orders) for c in cases.values()),
            by_order={str(rep):dict(Counter(c[str(rep)]["category"] for c in cases.values() if str(rep) in c))
                      for rep in orders},histories=cases)
    return sites


def command(bank,args,opts):
    if args.stage=="collect" and opts=={"completed_only":True}:
        prepare(bank)
        for split in ("development","test"):
            orders=bank.test["replicates"] if split=="test" else [0]
            for site in bank.design["sites"]:
                for h in range(1,bank.histories(split,site)+1):
                    source=bank.physical_source(split,site,h)
                    if source is None or source.task(split,site,h)!=bank.task(split,site,h):
                        continue
                    if all((source.store/"case_seals"/split/site/f"h{h:02}"/f"r{r}.json").is_file() for r in orders):
                        for r in orders:
                            finish(bank,split,site,h,r)
        return {s:{site:v["complete"] for site,v in summary(bank,s).items()} for s in ("development","test")}
    if args.stage == "collect" and opts == {"from_archives":True}:
        prepare(bank)
        for split in ("test","development"):
            for site in bank.design["sites"]:
                for h in range(1, bank.histories(split,site)+1):
                    for rep in (bank.test["replicates"] if split=="test" else [0]):
                        prime_archives(bank,split,site,h,rep)
        return {"design":bank.design["id"], "source":"signed, physically identical cells in the new support"}
    if args.workers not in (None,1) or set(opts)-{"site","history","replicate"}:
        raise ValueError("Use one worker and a registered history or order")
    prepare(bank)
    if args.stage in ("report","strata-report"):
        return {split:summary(bank,split) for split in ("development","test")}
    split="test" if args.stage=="evaluate" else "development"
    orders=bank.test["replicates"] if split=="test" else [0]
    if ("replicate" in opts and opts["replicate"] not in orders or
            "history" in opts and "site" not in opts):
        raise ValueError("Invalid history/order selection")
    jobs=[(s,h) for s in ([opts["site"]] if "site" in opts else bank.design["sites"])
          for h in ([opts["history"]] if "history" in opts else range(1,bank.histories(split,s)+1))]
    # Enroll unchanged tasks first. Group orders for one history to avoid investigating
    # a participant-facing task before both paired future orders have been registered.
    def priority(job):
        s,h=job
        src=bank.physical_source(split,s,h)
        return (not(src and src.task(split,s,h)==bank.task(split,s,h)),s!="bund_waterfront",h)
    def run_history(job):
        for r in ([opts["replicate"]] if "replicate" in opts else orders):
            finish(bank,split,*job,r)
    with exclusive(bank.store/("classify_"+split)),ThreadPoolExecutor(args.workers or 1) as pool:
        list(pool.map(run_history,sorted(jobs,key=priority)))
    result=summary(bank,split)
    if all(s["complete"]==s["registered"] for s in result.values()):
        freeze(bank.store/"release"/(split+".json"),result)
    return {site:{k:v for k,v in s.items() if k!="histories"} for site,s in result.items()}


def verify(bank, args, workers):
    from argparse import Namespace
    from crowd_control_agent.evaluation.conditional_operations import qualify
    from crowd_control_agent.orchestration.benchmark_commissioning import station_trial

    if workers != 1:
        raise ValueError("Use one native worker")
    prepare(bank)
    for site in bank.design["sites"]:
        with queued_worker(bank.thread_policy["threads"]["development"]):
            qualify(bank, site)
    with queued_worker(thread_count(bank.thread_policy, bank.design["id"], "test", "station", 1)):
        station_trial(bank)
    for stage in ("stratify", "evaluate"):
        command(bank, Namespace(**{**vars(args), "stage": stage}), {})
    return dict(qualified=list(bank.design["sites"]),
                inspection=read(bank.store / "acceptance/station_interface.json"),
                releases={s:sha(bank.store / "release" / (s+".json")) for s in ("development","test")})
