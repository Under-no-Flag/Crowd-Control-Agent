"""Small auditable results for the paper, without publishing private future assignments."""
from collections import Counter
from contextlib import closing
from functools import lru_cache
import hashlib
from itertools import product
from pathlib import Path
import sqlite3

from crowd_control_agent.provenance import digest, freeze, read, sha, write


def coach_selection(args, spec):
    """Apply the frozen two-history ranking to every enrolled coach calendar and load."""
    if any((args.config,args.workers,args.policy,args.assessment,args.initializer,args.bank_dir)):
        raise ValueError("Use the complete development screen for timetable selection")
    root=args.workspace.resolve()
    directory=(args.out or root/"artifacts/unified").resolve()/spec["id"]
    design=directory/"registration/design.json"
    if read(design)["spec"]!=spec:
        raise ValueError("Registered coach calendars differ from the requested screen")
    registration=sha(design)
    candidates=[]
    joint_levels={}
    passed=useful=closed=0
    receipts=[]
    for i,(profile,load) in enumerate(product(spec["profiles"],spec["loads"]),1):
        rows=[]
        for h in range(1,1+len(spec["development"])):
            folder=directory/f"c{i:02}"/f"h{h:02}"
            pair=sha(folder/"pair.json")
            if read(folder/"seal.json")!=dict(pair=pair,registration=registration):
                raise ValueError(f"The development comparison changed at {folder}")
            receipts.append(pair)
            row=read(folder/"pair.json")
            if spec.get("require_full_clearance"):
                results=[read(folder/a/"result.json") for a in ("two_way","meter")]
                if results[0]["demand"]!=results[1]["demand"]:
                    raise ValueError("The two controls used different visitors")
                row["cleared"]=all(r["final"]==r["arrived"] for r in results)
                row["useful"] &= row["cleared"]
            rows.append(row)
        passed+=sum(r["passes"] for r in rows)
        closed+=sum(r["actual_closures"]>0 for r in rows)
        useful+=sum(r["useful"] and r["actual_closures"]>0 for r in rows)
        family_key=digest([profile,load["viewers"],load["existing"]])
        if all(r["passes"] and r.get("cleared",True) for r in rows):
            joint_levels.setdefault(family_key,set()).add(load["warm"])
        if all(r["useful"] and r["actual_closures"] for r in rows):
            rank=[min(r["completed_change"] for r in rows),
                  min(r["baseline"]["seconds"]-r["controlled"]["seconds"] for r in rows),
                  min(r["baseline"]["peak"]-r["controlled"]["peak"] for r in rows)]
            candidates.append(dict(id=i,profile=profile,load=load,rank=rank))
    if levels:=spec.get("qualification_warm_arrivals"):
        families={}
        for item in candidates:
            key=digest([item["profile"],item["load"]["viewers"],item["load"]["existing"]])
            families.setdefault(key,[]).append(item)
        candidates=[]
        for key,family in families.items():
            strict_levels=sorted(c["load"]["warm"] for c in family)
            if (joint_levels.get(key,set())==set(levels) and
                    len(strict_levels)>=spec.get("minimum_strict_warm_levels",len(levels))):
                first=family[0]
                rank=[min(c["rank"][i] for c in family) for i in range(3)]
                candidates.append({**first,"rank":rank,"warm_confirmation":strict_levels})
    candidates.sort(key=lambda c:(len(c.get("warm_confirmation",[])),c["rank"],-c["id"]),reverse=True)
    rules=root/"config/experiments/protocols/gorge_positive_selection.json"
    preregistered=directory/"registration/selection.json"
    if preregistered.is_file() and read(preregistered)!=read(rules):
        raise ValueError("Development ranking rules differ from the prior registration")
    result=dict(protocol=sha(rules),
                screen=registration,receipts=digest(receipts),pairs=len(receipts),passing_pairs=passed,
                useful_pairs=useful,pairs_with_closure=closed,candidates=candidates,
                selected=candidates[0] if candidates else None)
    freeze(directory/"registration/development_ranking.json",result)
    return result


def dwell_support(parent, core):
    from crowd_control_agent.evaluation.bund_dwell_support import partition, read_cutoff
    site="bund_waterfront"
    tasks=read(core / "curator/test_schedule.json")[site]
    conflict=read(parent / "dwell_support_v1/enrollment/h01/cutoff.json")
    cases={}
    for h, task in enumerate(tasks,1):
        name=f"h{h:02}"
        if h==1:
            folder=parent / conflict["source"]
            if any(sha(folder / k)!=v for k,v in conflict["files"].items()):
                raise ValueError("The original cutoff-conflict evidence changed")
            active=read_cutoff(folder)
            if digest(active)!=digest(conflict["active"]):
                raise ValueError("Observed ongoing visits differ from the enrolled conflict")
        else:
            branch=next(iter(sorted((parent / "test" / site / name).glob("*/r0/t0/two_way/branch.json"))))
            folder=branch.parent
            active=read_cutoff(folder)
        if read(folder / "run_job.json")["config"]["history_seed"]!=task["seed"]:
            raise ValueError("Dwell audit belongs to another history")
        states=task["states"]
        cases[name]=dict(ongoing=len(active), oldest_s=max((r[2] for r in active),default=None),
            minimum_s=min(s["dwell_max_s"] for s in states), valid=len(partition(states,active)), registered=len(states),
            events=sha(folder / "events.csv"), source=folder.relative_to(parent).as_posix())
    return dict(clean_histories=sum(v["valid"]==v["registered"] for v in cases.values()), cases=cases)


def pedestrian_prefix(folder, dbname, seconds):
    cfg=read(folder/"run_job.json")["config"]
    stop=seconds*cfg.get("fps",cfg.get("native_hz",1))
    db=folder/(dbname+".mmdb")
    checksum=hashlib.sha256()
    count=0
    with closing(sqlite3.connect(db.resolve().as_uri()+"?mode=ro",uri=True)) as conn:
        for frame,blob in conn.execute("SELECT FrameNumber,FrameBlob FROM Frames WHERE FrameNumber<? ORDER BY FrameNumber",(stop,)):
            if frame!=count:
                raise ValueError(f"Missing native pre-deployment frame at {db}")
            checksum.update(blob)
            count+=1
    if count!=stop:
        raise ValueError(f"Truncated native pre-deployment archive at {db}")
    return checksum.hexdigest()


def verify_frames(out, name, result):
    inherited=out / name / "inherited.json"
    if inherited.is_file():
        source=read(inherited)
        old=out.parent / source["source"]
        if source["seal"]!=sha(old / name / "seal.json"):
            raise ValueError("Inherited inspection seal changed")
        return verify_frames(old,name,result)
    manifest=out / "registration/native_roots.json"
    ordinary=out.parent.parent / read(manifest)["serial"] if manifest.is_file() else out.parent
    site = result["site"]
    baseline = "usual" if site=="station" else "two_way"
    dbname = "waterfront" if site=="bund_waterfront" else site
    states = read(out.parent / "oracle/test" / name / "r0.json")["states"]

    @lru_cache(maxsize=None)
    def prefix(folder):
        return pedestrian_prefix(folder,dbname,result["decision_s"])

    checks,threads,old_packets=[],set(),{}
    for pair in result["paired_evidence"]:
        key=digest(states[pair["world"]])
        rep=f"r{pair['order']}"
        cell=ordinary / "test" / name / key / rep
        ref=cell / "t0" / baseline
        trial=(out / "native" / name / key[:16] / rep / pair["action"] if site=="bund_waterfront"
               else cell / "t20" / pair["action"])
        rt=read(ref / "run_receipt.json").get("simulation_threads",1)
        tt=read(trial / "run_receipt.json").get("simulation_threads",1)
        if rt!=tt or read(trial / "branch.json")["database"]!=pair["database"] or prefix(ref)!=prefix(trial):
            raise ValueError(f"Changed pre-deployment pedestrian positions at {trial}")
        threads.add(rt)
        old=out.parent / "test" / name / key / rep / "t0" / baseline
        if manifest.is_file() and (old/"branch.json").is_file() and (key,rep) not in old_packets:
            old_packets[key,rep] = dict(
                issue=read(old/"observations.json")==read(ref/"observations.json"),
                inspection=read(old/"inspection.json")==read(ref/"inspection.json"),
                pedestrian_prefix=prefix(old)==prefix(ref))
        checks.append([pair["world"],pair["order"],pair["action"],prefix(ref)])
    return dict(compared=len(checks), threads=sorted(threads), sha256=digest(checks),
                previous_execution_overlap=len(old_packets),
                same_old_issue=sum(v["issue"] for v in old_packets.values()),
                same_old_inspection=sum(v["inspection"] for v in old_packets.values()),
                same_old_native_prefix=sum(v["pedestrian_prefix"] for v in old_packets.values()))


def inspection_report(out, threshold, verify_native=False):
    design_file = out / "registration/design.json"
    cohort = read(design_file)["cases"]
    sites = read(out.parent / "design/registration.json")["base"]["sites"]
    cases = {}
    for name, orders in cohort.items():
        folder = out / name
        if not (folder / "seal.json").exists():
            continue
        expected = sha(folder / "result.json")
        if read(folder / "seal.json") != {"result":expected, "design":sha(design_file)}:
            raise ValueError(f"Inspection certificate changed for {name}")
        row = read(folder / "result.json")
        actions=sites[row["site"]]["controls"][1:]
        realized=(row["realized_world"],row["realized_order"])
        failures={(p["world"],p["order"],p["action"]) for p in row["paired_evidence"] if not p["passes"]}
        realized_empty=bool(actions) and all((*realized,a) in failures for a in actions)
        cases[name] = dict(reversal_orders=orders, common=row["common"], receipt=expected,
            examined=len(row["examined"]), world_orders=row["world_orders"], exhaustive=row["exhaustive"],
            all_delayed_alternatives_failed_in_realized_world=realized_empty,packet=row["at_inspection"],
            compatible_examined={e:sum(e in w["compatible"] for w in row["examined"]) for e in row["common"]},
            action_evidence=[dict(world=p["world"],order=p["order"],action=p["action"],tracks=p["tracks"],
                                  passes=p["passes"],completed_change=p["comparison"]["completed_change"],
                                  physical=p["physical"],database=p["database"]) for p in row["paired_evidence"]])
        if verify_native:
            cases[name]["native_prefixes"]=verify_frames(out,name,row)
    groups = {"union":list(cohort), "both_orders":[k for k,v in cohort.items() if len(v)==2],
              "order_0":[k for k,v in cohort.items() if 0 in v], "order_1":[k for k,v in cohort.items() if 1 in v]}
    for case in cohort:
        site = case.split("/")[0]
        groups.setdefault(site, []).append(case)
    rates = {}
    for group, names in groups.items():
        finished = [cases[n] for n in names if n in cases]
        counts = {error:sum(bool(r["common"][error]) for r in finished) for error in ("0","0.15")}
        rates[group] = dict(registered=len(names), completed=len(finished), solved=counts,
            realized_world_without_passing_action=sum(r["all_delayed_alternatives_failed_in_realized_world"] for r in finished),
            below_quarter={e:n/len(names)<threshold for e,n in counts.items()} if len(finished)==len(names) else None)
    return dict(registration=sha(design_file), groups=rates, cases=cases,
                release=sha(out / "final.json") if (out / "final.json").exists() else None)


def reopening_report(out, histories):
    release = out / "release.json"
    if not release.exists():
        summaries = (out / "independent/repair").glob("h*r*/summary.json")
        return dict(histories=histories, completed_orders=sum(1 for _ in summaries), release=None)
    data = read(release)
    cases, prefixes = {}, set()
    for h in range(1, 1+histories):
        orders, past = {}, set()
        for rep in (0,1):
            path = f"independent/repair/h{h:02}r{rep}"
            result = data["screens"][path]["early"]
            rows = result["outcomes"]
            pairs = read(out / path / "summary.json")["measured"]["early"]
            for pair in pairs:
                past.add(read(Path(pair["baseline_folder"]) / "measurement.json")["physical_history"])
            crossings=[r["passages_during_extra_opening"] for r in rows]
            def both_directions(counts,channel):
                return sum(counts.get(channel+"_"+direction,0) for direction in ("up","down"))
            six=[both_directions(c["early"],"6") for c in crossings]
            ramp_change=[both_directions(c["early"],"7")-both_directions(c["routine"],"7") for c in crossings]
            if any(both_directions(c["routine"],"6") for c in crossings) or min(six)<=0:
                raise ValueError("Early and routine stair passages disagree with the registered extra opening")
            orders[str(rep)] = dict(common=result["common"], useful=result["useful_common"],
                pairs=len(rows), strict_exits=sum(r["completed_change"]>0 for r in rows),
                reduced_cost=sum(r["cost_change"]<0 for r in rows),
                recovered_space=sum(not r["baseline_spatial_pass"] and r["passes"] for r in rows),
                extra_exits=[min(r["completed_change"] for r in rows),max(r["completed_change"] for r in rows)],
                passages_on_early_stair=[min(six),max(six)],
                ramp7_passage_change=[min(ramp_change),max(ramp_change)],
                cost_change_person_s=[min(r["cost_change"] for r in rows),max(r["cost_change"] for r in rows)])
        if len(past)!=1 or prefixes & past:
            raise ValueError("Reopening histories or paired futures do not have distinct, fixed physical prefixes")
        prefixes.update(past)
        cases[f"h{h:02}"]=orders
    return dict(histories=histories, completed_orders=2*histories, native_archives=data["archives"],
                release=sha(release), cases=cases)


def strata_report(out, splits):
    summary = {}
    for split, counts in splits.items():
        orders = (0,1) if split=="test" else (0,)
        sites = {}
        for site, count in counts.items():
            cases, stable_scenic = {}, {}
            for h in range(1,count+1):
                by_order = {}
                useful_actions = []
                for rep in orders:
                    rel = Path(split) / site / f"h{h:02}" / f"r{rep}.json"
                    seal = out / "case_seals" / rel
                    if not seal.exists():
                        continue
                    record = read(seal)
                    certificate = out / "oracle" / rel
                    if record["certificate"] != sha(certificate):
                        raise ValueError(f"Changed site classification at {certificate}")
                    row = read(certificate)
                    effect = {a:{"useful_worlds":v["useful"], "worlds":v["worlds"],
                        "pairs":[{k:p[k] for k in ("completed_change","baseline","controlled","actual_closures",
                                                   "prefix","arrivals","baseline_final","controlled_final")}
                                 for p in v["pairs"]]} for a,v in record.get("scenic_effects",{}).items()}
                    by_order[str(rep)] = dict(category=row["category"], common=row["common"],
                        worlds=len(row["states"]), measured=row["measured_cells"], prefix=row["clean_prefix"],
                        support=record["cutoff_support"], effects=effect, certificate=record["certificate"])
                    if "scenic_effects" in record:
                        useful_actions.append({a for a,v in effect.items() if 2*v["useful_worlds"]>=v["worlds"]})
                if by_order:
                    cases[f"h{h:02}"]=by_order
                if len(useful_actions)==len(orders):
                    stable_scenic[f"h{h:02}"]=sorted(set.intersection(*useful_actions))
            sites[site] = dict(registered=count, completed=sum(len(rs)==len(orders) for rs in cases.values()),
                by_order={str(r):dict(Counter(rs[str(r)]["category"] for rs in cases.values() if str(r) in rs))
                          for r in orders}, cases=cases)
            if stable_scenic:
                sites[site]["stable_supplemental_controls"]=stable_scenic
        summary[split]=sites
    return summary


def paper_summary(result, private_hash):
    """Report denominators and outcomes without distributing the full held-out answer key."""
    public=dict(design=result["design"], releases=result["releases"], private_evidence_sha256=private_hash,
                reopening=result["reopening"],cutoff_support=result["cutoff_support"],
                station_fixed_east=result["station_fixed_east"],gorge_development_screens=result["gorge_development_screens"])
    public["inspection"]={k:v for k,v in result["inspection"].items() if k!="cases"}
    public["inspection"]["receipts"]={k:v["receipt"] for k,v in result["inspection"]["cases"].items()}
    prefixes=[v["native_prefixes"] for v in result["inspection"]["cases"].values()]
    public["inspection"]["native_verified_pairs"]=sum(p["compared"] for p in prefixes)
    public["inspection"]["previous_execution_overlaps"]=sum(p["previous_execution_overlap"] for p in prefixes)
    public["inspection"]["matching_previous_native_prefixes"]=sum(p["same_old_native_prefix"] for p in prefixes)
    public["strata"]={}
    for split,sites in result["strata"].items():
        public["strata"][split]={}
        for site,stats in sites.items():
            entry={k:stats[k] for k in ("registered","completed","by_order")}
            entry["certificates"]={h:{r:v["certificate"] for r,v in orders.items()} for h,orders in stats["cases"].items()}
            if stable:=stats.get("stable_supplemental_controls"):
                entry["supplemental_histories"]=len(stable)
                entry["stable_histories"]=sum(bool(a) for a in stable.values())
                entry["useful_worlds_by_order"]={r:[{a:v["useful_worlds"] for a,v in stats["cases"][h][r]["effects"].items()}
                  for h in sorted(stable)] for r in next(iter(stats["cases"].values()))}
            public["strata"][split][site]=entry
    return public


def station_directions(core):
    """Count distinct light histories and fixed-east passes in each future order."""
    report=core/"release/station_fixed_east.json"
    cases=read(report)
    counts={}
    for key,item in cases.items():
        split,h,order=key.split("/")
        cert=core/"oracle"/split/"station"/h/(order+".json")
        if item["certificate"]!=sha(cert):
            raise ValueError("Station direction diagnosis used a different classification")
        side={(18,24):"east",(76,82):"west"}[tuple(item["west_percent"])]
        group=counts.setdefault(split,{}).setdefault(order,{}).setdefault(side,dict(histories=0,fixed_east_passes=0))
        group["histories"]+=1
        group["fixed_east_passes"]+=int(item["east_passes_all"])
    for split,orders,each in (("development",["r0"],3),("test",["r0","r1"],2)):
        for order in orders:
            if any(counts[split][order][side]["histories"]!=each for side in ("west","east")):
                raise ValueError("Incomplete directional diagnosis for the light station histories")
    return dict(receipt=sha(report),by_direction=counts)


def development_screens(root, storage, screens):
    result={}
    for name in screens:
        spec=read(root/"config/experiments/presets"/(name+".json"))
        directory=storage/spec["id"]
        if "candidates" in spec:
            files=[directory/f"c{i+1:02}"/f"h{j+1:02}"/"pair.json"
                   for i in range(len(spec["candidates"])) for j in range(len(spec["development"]))]
            pairs=[read(p) for p in files]
            result[name]=dict(pairs=len(files),passing_pairs=sum(p["passes"] for p in pairs),
                pairs_with_closure=sum(p["actual_closures"]>0 for p in pairs),
                useful_pairs=sum(p["useful"] and p["actual_closures"]>0 for p in pairs),
                receipts=digest([sha(p) for p in files]))
        else:
            selection=read(directory/"registration/development_ranking.json")
            if selection["screen"]!=sha(directory/"registration/design.json"):
                raise ValueError("Coach evidence refers to another operating screen")
            result[name]={k:v for k,v in selection.items() if k!="candidates"}
    return result


def command(args, preset):
    if args.stage not in ("report","strata-report") or any((args.config,args.workers,args.initializer,
                                                          args.assessment,args.policy,args.bank_dir)):
        raise ValueError("Use report to inspect the registered evidence, or strata-report to export a complete release")
    root=args.workspace.resolve()
    storage=(args.out or root / "artifacts/unified").resolve()
    ensemble=read(root / preset["bank"])
    base=read(root / preset["core"])
    old=read(root / base["parent_revision"])
    inspect=read(root / preset["inspection"])
    repair=read(root / preset["reopening"])
    histories=len(read(root / repair["reference"])["histories"])
    bank=storage / ensemble["id"]
    splits={s:{k:v for k,v in counts.items()} for s,counts in preset["histories"].items()}
    for split in splits:
        splits[split]["gorge"] += len(ensemble["gorge"][split])
    result=dict(design=ensemble["id"], strata=strata_report(bank,splits),
                inspection=inspection_report(storage / old["id"] / inspect["id"],inspect["low_rate"],
                                             verify_native=args.stage=="strata-report"),
                reopening=reopening_report(storage / repair["id"],histories))
    if args.stage=="strata-report":
        if (not result["inspection"]["release"] or not result["reopening"]["release"]
                or any(v["registered"]!=v["completed"] for sites in result["strata"].values() for v in sites.values())):
            raise ValueError("The paper evidence still has incomplete independent histories")
        result["releases"]={s:sha(bank / "release" / (s+".json")) for s in splits}
        result["station_fixed_east"]=station_directions(storage / ensemble["serial_core"])
        result["gorge_development_screens"]=development_screens(root,storage,preset["gorge_screens"])
        result["cutoff_support"]=dwell_support(storage / old["id"],storage / base["id"])
        if result["cutoff_support"]["clean_histories"]!=splits["test"]["bund_waterfront"]:
            raise ValueError("A registered waterfront world contradicts its cutoff history")
        local=bank / "release/paper_evidence.json"
        freeze(local,result)
        result=paper_summary(result,sha(local))
        write(root / preset["record"],result)
    return result
