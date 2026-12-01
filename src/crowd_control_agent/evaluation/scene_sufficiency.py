"""Complete station menus and audit the effective scenic controls in the sealed publication library."""
from collections import Counter
from copy import copy
import csv
from functools import lru_cache
from itertools import combinations
from pathlib import Path
from statistics import mean

from crowd_control_agent.analysis.benchmark_supplement import pedestrian_prefix
from crowd_control_agent.analysis.series import longest
from crowd_control_agent.evaluation.benchmark import comparison
from crowd_control_agent.experiments.conditional_test_split import Benchmark
from crowd_control_agent.experiments.publication_benchmark import PublicationBenchmark
from crowd_control_agent.orchestration.conditional_benchmark import prepare
from crowd_control_agent.orchestration.native_capacity import THREADS, queued_worker
from crowd_control_agent.provenance import digest, exclusive, freeze, read, sha, write


def certificate(bank,split,site,h,rep,expected):
    path=bank.store/"oracle"/split/site/h/f"r{rep}.json"
    if sha(path)!=expected:
        raise ValueError(f"Changed classification at {path}")
    return read(path)


def archived_cell(bank,split,site,h,state,rep,action,expected):
    """Locate the enrolled physical DB across the linked editions without launching an engine."""
    amended=bank.core.source
    lineage=(bank,bank.core,amended,amended.parent,amended.parent.parent)
    rel=Path(split)/site/h/digest(state)/f"r{rep}"/"t0"/action
    for parent in lineage:
        folder=parent.store/rel
        if not (folder/"branch.json").is_file():
            continue
        record=read(folder/"branch.json")
        if record["database"]!=expected:
            continue
        if (record["result"]!=sha(folder/"result.json") or record["public"]!=sha(folder/"observations.json")
                or record["inspection"]!=sha(folder/"inspection.json")):
            raise ValueError(f"Changed source receipt at {folder}")
        row=read(folder/"result.json")
        if row["parameters"]!=state or row["control"]!=action or row["database"]!=expected:
            raise ValueError("Source parameters differ from the signed cell")
        return row,folder
    raise ValueError(f"Missing signed physical branch for {rel}")


@lru_cache(maxsize=512)
def verify_scenic(folder, database):
    for stage in ("run","audit"):
        files=read(folder/(stage+"_files.json"))
        if (stage=="run" and files.get("gorge.mmdb")!=database or
                any(sha(folder/name)!=expected for name,expected in files.items())):
            raise ValueError(f"Changed scenic native archive at {folder}")
    cfg=read(folder/"run_job.json")["config"]
    return pedestrian_prefix(folder,"gorge",cfg["cutoff_s"])


@lru_cache(maxsize=512)
def bridge(folder,levels):
    cfg=read(folder/"run_job.json")["config"]
    with (folder/"archive_counts.csv").open(newline="") as stream:
        frames=[[int(row[f"cell{i}"]) for i in range(5)] for row in csv.DictReader(stream)
                if int(row["frame"])>=cfg["cutoff_s"]*cfg["fps"]]
    if len(frames)!=cfg["duration_s"]-cfg["cutoff_s"]:
        raise ValueError("Incomplete one-second bridge series")
    peak=max(map(max,frames))
    return peak,{str(level):dict(seconds=sum(max(frame)>=10*level for frame in frames),
        streak=max(longest(x>=10*level for x in cell) for cell in zip(*frames,strict=True))) for level in levels}


def scenic_pairs(bank,spec,split,h,rep,cert,level):
    levels=tuple(spec["gorge_density_people_m2"])
    rows=[]
    for w,state in enumerate(cert["states"]):
        def load(action):
            row,folder=archived_cell(bank,split,"gorge",h,state,rep,action,cert["databases"][f"{w}/{action}"])
            past=verify_scenic(folder,row["database"])
            if digest(read(folder/"observations.json")["0"])!=cert["clean_prefix"]:
                raise ValueError("The scenic branch has a different public history")
            return row,past,bridge(folder,levels)
        base,past,(bp,bt)=load("two_way")
        trial,other,(tp,tt)=load("meter")
        metrics=comparison("gorge",trial,base)
        if (not metrics["passes"] or past!=other or trial["demand"]!=base["demand"] or
                trial["arrived"]!=base["arrived"]):
            raise ValueError("Certified scenic alternative does not reproduce under the same history and roster")
        clear=trial["final"]==base["final"]==base["arrived"]
        relief=bt["1.5"]["seconds"]-tt["1.5"]["seconds"]
        criteria=bank.spec["gorge"]["spatial"]
        benefit=(metrics["completed_change"]>0 or relief>=criteria["reduction_s"] or bp-tp>=criteria["peak_reduction_people"])
        rows.append(dict(closes=trial["closes"],strict=bool(trial["closes"] and benefit and (level!="coach" or clear)),
             cleared=clear,exits=metrics["completed_change"],relief_s=relief,relief_peak=bp-tp,
             matched=all((metrics["completed_change"]==0,bp==tp,bt==tt)), sensitivity={k:(
                 max(tt[k]["streak"],*trial["streak"][1:]) < 10 and metrics["completed_change"]>=0) for k in tt},
             baseline=base["database"],trial=trial["database"]))
    return dict(worlds=len(rows),useful=sum(r["strict"] for r in rows),closures=sum(r["closes"]>0 for r in rows),
                all_clear=sum(r["cleared"] for r in rows),sensitivity={str(k):all(r["sensitivity"][str(k)] for r in rows) for k in levels},
                measured=rows)


def scenic_summary(bank,spec,releases):
    result={}
    for split,release in releases.items():
        cases=release["gorge"]["histories"]
        orders=("0","1") if split=="test" else ("0",)
        by_history={}
        for h,entries in cases.items():
            by_order={}
            for rep in orders:
                item=entries[rep]
                if "meter" not in item["common"]:
                    if item["common"]:
                        raise ValueError("Expected to audit all published scenic common controls")
                    continue
                cert=certificate(bank,split,"gorge",h,rep,item["certificate"])
                group="coach" if int(h[1:])>bank.core.histories(split,"gorge") else "ordinary"
                by_order[rep]=scenic_pairs(bank,spec,split,h,rep,cert,group)
            by_history[h]=by_order
        counts={}
        for rep in orders:
            rows=[v[rep] for v in by_history.values() if rep in v]
            counts[rep]=dict(histories=len(cases),common=len(rows),zero_closures=sum(r["closures"]==0 for r in rows),
                effective=sum(2*r["useful"]>=r["worlds"] for r in rows),
                strict_world_orders=sum(r["useful"] for r in rows),common_world_orders=sum(r["worlds"] for r in rows),
                requalified_among_common={str(k):sum(r["sensitivity"][str(k)] for r in rows) for k in spec["gorge_density_people_m2"]})
        stable=sum(all(r in v and 2*v[r]["useful"]>=v[r]["worlds"] for r in orders) for v in by_history.values())
        result[split]=dict(by_order=counts,stable=stable,common_all_orders=sum(len(v)==len(orders) for v in by_history.values()),
                           histories=len(cases),cases=by_history)
    return result


def rank_menu(cells, actions, eligibility="passes"):
    common=[a for a in actions if all(row[a][eligibility] for row in cells)]
    alternatives=[a for a in common if a!=actions[0]]
    regrets={}
    for a in common:
        # Equation 3.13 compares with the cheapest physically safe control in each
        # realized world, including controls that fail the joint service screen.
        regrets[a]=max(row[a]["cost"]-min(row[b]["cost"] for b in actions if row[b]["capacity"]) for row in cells)
    reversals=[]
    for a,b in combinations(common,2):
        diffs={}
        for row in cells:
            diffs.setdefault(row["world"],[]).append(row[a]["cost"]-row[b]["cost"])
        low=min(diffs,key=lambda w:max(diffs[w]))
        high=max(diffs,key=lambda w:min(diffs[w]))
        if max(diffs[low])<0<min(diffs[high]):
            reversals.append(dict(actions=[a,b],low=max(diffs[low]),high=min(diffs[high]),witnesses=[low,high]))
    averages={a:mean(row[a]["cost"] for row in cells) for a in common}
    return dict(common=common,alternatives=alternatives,rank_reversals=reversals,regrets=regrets,
                minimax=[a for a,v in regrets.items() if v==min(regrets.values())],
                min_mean=[a for a,v in averages.items() if v==min(averages.values())])


def station_case(bank,directory,split,h,rep,source_certificate):
    view=copy(bank.core)
    view.store=directory/"native16"
    task=view.task(split,"station",int(h[1:]))
    enrolled=certificate(bank,split,"station",h,rep,source_certificate)
    if task["states"]!=enrolled["states"]:
        raise ValueError("Station menu differs from the enrolled state grid")
    actions=view.base["sites"]["station"]["controls"]
    path=directory/"menus"/split/h/f"r{rep}.json"
    if path.is_file() and path.with_suffix(".seal").is_file():
        if read(path.with_suffix(".seal"))!=sha(path) or read(path)["source_certificate"]!=source_certificate:
            raise ValueError("Changed station menu")
        return read(path)
    tables=[]
    for w,state in enumerate(task["states"]):
        table={}
        with queued_worker(THREADS):
            for a in actions:
                rel=Path(split)/"station"/h/digest(state)/f"r{rep}"/"t0"/a
                # Reuse only the same 16-thread edition, including its signed fixed-east probes.
                provider=bank.core if (bank.core.store/rel/"branch.json").is_file() else view
                row,folder=Benchmark.branch(provider,split,"station",int(h[1:]),state,a,int(rep))
                past=pedestrian_prefix(folder,"station",bank.templates["station"]["cut"])
                if a==actions[0]:
                    base,prefix=row,past
                    if digest(read(folder/"observations.json")["0"])!=enrolled["clean_prefix"]:
                        raise ValueError("The new station reference differs from the enrolled hall counts")
                if (prefix!=past or row["demand"]!=base["demand"] or row["public"]!=base["public"]
                        or row["arrived"]!=base["arrived"]):
                    raise ValueError("Unmatched station measures")
                cap=read(folder/"capacity.json")["passes"]
                nonworsening=(row["cost"]<=base["cost"] and row["exit"]>=base["exit"] and
                              all(x<=y+3 for x,y in zip(row["peak"],base["peak"],strict=True)))
                table[a]=dict(cost=row["cost"],exits=row["exit"],capacity=cap,nonworsening=cap and nonworsening,passes=cap and
                              (a==actions[0] or comparison("station",row,base)["passes"]),database=row["database"])
        tables.append(table)
    tagged=[dict(row,world=i) for i,row in enumerate(tables)]
    value=dict(source_certificate=source_certificate,worlds=len(tables),states=task["states"],cells=tables,
               menu=rank_menu(tagged,actions))
    freeze(path,value)
    freeze(path.with_suffix(".seal"),sha(path))
    return value


def station_summary(bank,directory,spec,releases):
    stats={}
    for split,release in releases.items():
        site=release["station"]["histories"]
        positive=[h for h,orders in site.items() if any(x["common"] for x in orders.values())]
        if len(positive)!=spec["station_positive_histories"][split]:
            raise ValueError("Different station positive cohort")
        cases={}
        for h in positive:
            rows=[]
            menus={}
            actions=bank.base["sites"]["station"]["controls"]
            for r,item in site[h].items():
                report=station_case(bank,directory,split,h,r,item["certificate"])
                menus[r]=report["menu"]
                rows.extend(dict(cell,world=i) for i,cell in enumerate(report["cells"]))
            cases[h]=dict(orders=menus,joint=rank_menu(rows,actions),nonworsening=rank_menu(rows,actions,"nonworsening"))
        out=dict(histories=len(positive),cases=cases)
        for key in ("common","alternatives"):
            out["two_or_more_"+key]=sum(len(c["joint"][key])>=2 for c in cases.values())
        out["joint_strict_rank_reversal"]=sum(bool(c["joint"]["rank_reversals"]) for c in cases.values())
        for tier in ("joint","nonworsening"):
            choices=[c[tier] for c in cases.values()]
            out[tier+"_menu"]=dict(two_or_more_controls=sum(len(m["common"])>=2 for m in choices),
                two_or_more_alternatives=sum(len(m["alternatives"])>=2 for m in choices),
                strict_rank_reversal=sum(bool(m["rank_reversals"]) for m in choices),
                disjoint_minimax_and_mean=sum(bool(m["common"]) and not set(m["minimax"]).intersection(m["min_mean"]) for m in choices))
        stats[split]=out
    return stats


def classification_stability(release):
    report={}
    for site,data in release.items():
        transitions=Counter((orders["0"]["category"],orders["1"]["category"])
                            for orders in data["histories"].values())
        report[site]=dict(histories=data["complete"],agree=sum(n for (a,b),n in transitions.items() if a==b),
                          transitions={a+" -> "+b:n for (a,b),n in sorted(transitions.items())})
    return report


def dense_development(bank,spec,release):
    """Replay the host's signed acquisition order. Never fill an unmeasured cell with an estimate."""
    catalog={}
    for site,size in spec["dense_worlds"].items():
        actions=bank.base["sites"][site]["controls"]
        cases={}
        for h,orders in release[site]["histories"].items():
            item=orders["0"]
            if item["worlds"]!=size:
                continue
            cert=certificate(bank,"development",site,h,0,item["certificate"])
            cells={}
            first_spatial=first_joint=None
            outcomes={}
            for q,(w,a) in enumerate(cert["acquired"],1):
                row,folder=archived_cell(bank,"development",site,h,cert["states"][w],0,a,cert["databases"][f"{w}/{a}"])
                if (w,a) in cells:
                    raise ValueError("Duplicate purchase in the archived development order")
                cells[w,a]=row
                if a==actions[0]:
                    continue
                base=cells[w,actions[0]]
                if row["demand"]!=base["demand"] or row["public"]!=base["public"]:
                    raise ValueError("Unpaired dense development archive")
                if site=="station":
                    from crowd_control_agent.evaluation.capacity_strata import station_capacity
                    capacity=station_capacity(folder,bank.capacity)
                    if capacity!=read(folder/"capacity.json"):
                        raise ValueError("Changed station physical capacity")
                    safe=capacity["passes"]
                elif site=="gorge":
                    safe=max(row["streak"])<10
                else:
                    safe=row["spatial_pass"]
                ok=safe and comparison(site,row,base)["passes"]
                if ok != (w in cert["passes"][a]):
                    raise ValueError("Development replay differs from the sealed admissibility certificate")
                if not safe and first_spatial is None:
                    first_spatial=q
                if not ok and first_joint is None:
                    first_joint=q
                if site=="bund_waterfront":
                    costs=[base["cost_by_terminal_weight"]["60"],row["cost_by_terminal_weight"]["60"]]
                else:
                    costs=[base["cost"],row["cost"]]
                outcomes.setdefault(a,[]).append((w,*costs))
            widths={}
            for a,values in outcomes.items():
                _,usual,trial=zip(*values,strict=True)
                diff=[v-u for v,u in zip(trial,usual,strict=True)]
                paired=max(diff)-min(diff)
                unpaired=max(trial)-min(trial)+max(usual)-min(usual)
                widths[a]=dict(paired_worlds=len(values),paired_width=paired,unpaired_width=unpaired,
                               width_ratio=(paired/unpaired if unpaired and len(values)>1 else None))
            count=len(cells)
            cases[h]=dict(worlds=size, controls=len(actions), acquired=count, full_cells=size*len(actions),
                          certificate=item["certificate"],category=cert["category"],first_alternative_spatial_failure=first_spatial,
                          first_joint_failure=first_joint,paired_cost_widths=widths,
                          stopped_fraction=1-count/(size*len(actions)),
                          budgets={str(b):dict(charged=min(b,count),host_certificate_reached=count<=b,
                              spatial_witness=first_spatial is not None and first_spatial<=b,
                              joint_witness=first_joint is not None and first_joint<=b) for b in spec["budgets"]})
        catalog[site]=cases
    return catalog


def public_summary(result):
    public=dict(registration=result["registration"],stability=result["stability"],dense_development=result["dense_development"],
                scenic={split:{k:v for k,v in s.items() if k!="cases"} for split,s in result["scenic"].items()},
                station={split:{k:v for k,v in s.items() if k!="cases"} for split,s in result["station"].items()})
    public["station"]["development"]["examples"]=result["station"]["development"]["cases"]
    return public


def command(args,spec):
    if (args.stage not in ("plan","collect","diagnose","strata-report","report") or args.workers not in (None,1)
            or any((args.initializer,args.policy,args.assessment,args.bank_dir,args.config))):
        raise ValueError("Use collect for archived scenarios and diagnose for complete 16-thread station menus")
    bank=PublicationBenchmark(args.workspace,args.out,read(args.workspace/spec["source"]))
    out=bank.store.parent/spec["id"]
    prepare(bank)
    source=read(bank.root/spec["evidence"])
    releases={}
    for split,expected in source["releases"].items():
        path=bank.store/"release"/(split+".json")
        if sha(path)!=expected:
            raise ValueError("The scenario audit needs the published station, gorge and waterfront releases")
        releases[split]=read(path)
    design=dict(spec=spec,releases=source["releases"],code=sha(Path(__file__)),source_design=sha(bank.store/"design/registration.json"))
    with exclusive(out/"registration"):
        freeze(out/"registration/design.json",design)
    registration=sha(out/"registration/design.json")
    if args.stage=="plan":
        return design
    if args.stage=="collect":
        with exclusive(out/"archived"):
            result=dict(registration=registration,stability=classification_stability(releases["test"]),
                        scenic=scenic_summary(bank,spec,releases),dense_development=dense_development(bank,spec,releases["development"]))
            freeze(out/"archived/results.json",result)
            return dict(registration=registration,stored=sha(out/"archived/results.json"))
    if args.stage=="diagnose":
        with exclusive(out/"station"):
            result=station_summary(bank,out,spec,releases)
            freeze(out/"station/results.json",dict(registration=registration,station=result))
            return {s:{k:v for k,v in r.items() if k!="cases"} for s,r in result.items()}
    archived=read(out/"archived/results.json")
    menus=read(out/"station/results.json")
    if archived["registration"]!=registration or menus["registration"]!=registration:
        raise ValueError("Diagnostics belong to different source libraries")
    result=public_summary({**archived,**menus})
    result["receipts"]={f:sha(out/f/"results.json") for f in ("archived","station")}
    if args.stage=="strata-report":
        freeze(out/"release.json",result)
        write(bank.root/spec["record"],result)
    return result
