"""Keep Paper B decisions and held-out microscopic consequences on opposite sides of a seal."""
from collections import defaultdict
from itertools import product
from math import isfinite
from statistics import mean

from crowd_control_agent.methods.assessment.comparison import decide, forecast, response
from crowd_control_agent.provenance import digest, freeze, read, sha


def method_registration(workspace,storage,spec):
    package=workspace/"src/crowd_control_agent"
    inputs=[package/"methods/assessment"/name for name in ("comparison.py","flow_network.py","neural.py")]
    inputs += [package/"evaluation/comparison.py",package/"orchestration/comparison.py",
               workspace/"config/experiments/five_site_queue.json",
               workspace/"scripts/paper_b_residual_search.py",workspace/"scripts/paper_b_certify_actions.py"]
    record={"protocol":digest(spec),"inputs":{p.relative_to(workspace).as_posix():sha(p) for p in inputs},
            "measurement":"one realized first registered world and first reference order per task, plus all held-out paired outcomes",
            "harm":"joint spatial or service deterioration, reported apart from failure to reach a minimum improvement",
            "pooled_cost":"site cost difference divided by its preregistered scale",
            "hard_veto":"no independently certified receiving stock limits in the five models"}
    freeze(storage/"method_registration.json",record)
    return record


def entries(storage,phase,case,orders,verify_raw=False):
    directory=storage/phase/case["id"]
    index=read(directory/"index.json")
    table={}
    for r in index:
        key=(r["world"],r["control"],r["order"])
        branch_dir=directory/key[0]/key[1]/str(key[2])
        seal_path=branch_dir/"verified.json"
        if key in table or sha(seal_path)!=r["verified"]:
            raise ValueError(f"Unregistered or duplicated measurement at {branch_dir}")
        for name,h in read(seal_path).items():
            if sha(branch_dir/name)!=h:
                raise ValueError(f"Response receipt has changed at {branch_dir/name}")
            if verify_raw and name.endswith("_files.json"):
                for f,v in read(branch_dir/name).items():
                    if sha(branch_dir/f)!=v:
                        raise ValueError(f"Native archive has changed at {branch_dir/f}")
        table[key]=branch_dir/"outcome.json"
    if set(table)!=set(product(case["worlds"],case["controls"],orders)):
        raise ValueError("Incomplete native panel")
    return table


def seal_methods(workspace,storage,spec):
    method_registration(workspace,storage,spec)
    indexes={c["id"]:{ph:sha(storage/ph/c["id"]/"index.json") for ph in ("search","confirmation")}
             for c in spec["tasks"]}
    sources={"design_indexes":indexes,"methods":sha(storage/"method_registration.json"),
             "native":sha(storage/"native_registration.json")}
    path=storage/"decisions.json"
    if path.exists():
        sealed=read(path)
        if sealed["sources"]!=sources:
            raise ValueError("The methods or design bank changed after decisions were sealed")
        for name,h in sealed["evidence"].items():
            if sha(storage/name)!=h:
                raise ValueError("A decision trace or public packet changed: "+name)
        return sealed
    decisions=[]
    evidence={}
    for case in spec["tasks"]:
        site=case["id"]
        public=storage/"public"/(site+".json")
        packet=read(public)
        evidence[public.relative_to(storage).as_posix()]=sha(public)
        bank=entries(storage,"search",case,spec["search_orders"])
        final=entries(storage,"confirmation",case,spec["confirmation_orders"])
        coarse,balances=forecast(workspace,case,packet)
        folder=storage/"methods"/site
        freeze(folder/"coarse.json",balances)
        evidence[(folder/"coarse.json").relative_to(storage).as_posix()]=sha(folder/"coarse.json")
        for level,budget in enumerate(spec["budgets_in_complete_panels"],1):
            for name in spec["methods"]:
                chosen,trace=decide(workspace,spec,case,packet,name,budget,bank,final,coarse)
                applied=chosen["action"] or case["controls"][0]
                if applied not in case["controls"]:
                    raise ValueError("Method selected an unavailable actuator")
                p=folder/f"budget{level}"/(name+".json")
                freeze(p,{"public":sha(public),"decision":chosen,"queries":trace})
                evidence[p.relative_to(storage).as_posix()]=sha(p)
                decisions.append({"site":site,"method":name,"budget":level,"ceiling":trace["budget"],
                    "search":len(trace["search"]),"confirmation":len(trace["confirmation"]),"applied":applied,
                    "issued":applied!=case["controls"][0],"status":chosen["status"],"menu":chosen["menu"]})
    freeze(path,dict(sources=sources,evidence=evidence,decisions=decisions))
    return read(path)


def consequence(c,x,b):
    scene=c["scene"]
    delta=x["cost"]-b["cost"]
    growth=b["exit"]-x["exit"]
    base=x["branch"]["control"]==c["controls"][0]
    if scene=="station":
        spatial=any(u>v+3 for u,v in zip(x["peak"],b["peak"],strict=True))
        gain=(True if base else 100*x["cost"]<=95*b["cost"])
        safe=not spatial and growth<=0 and gain
        harm=spatial or growth>0 or delta>0
    else:
        spatial=max(x["streak"])>=c["spatial_limit_s"]
        safe=not spatial and growth<=0 and delta<=0
        harm=not safe
    val=response(c,x,b,base)
    if (max(val["g"])<=1e-10 and delta<=0)!=safe:
        raise ValueError("Independent scoring differs from the registered margins")
    return {"passed":safe,"spatial_failure":(None if base and scene=="station" else spatial),
            "harmful":harm,"cost_change":delta,"completion_gain":-growth}


def score(workspace,storage,spec,orders):
    sealed=read(storage/"decisions.json")
    if sha(storage/"decisions.json")!=read(storage/"reference_registration.json")["decisions"]:
        raise ValueError("Reference results are attached to another decision")
    cases={}
    applied_rows=[]
    for c in spec["tasks"]:
        site=c["id"]
        for ph,seeds in (("search",spec["search_orders"]),("confirmation",spec["confirmation_orders"])):
            entries(storage,ph,c,seeds,verify_raw=True)
        m=entries(storage,"evaluation",c,orders,verify_raw=True)
        observations=digest(read(storage/"public"/(site+".json")))
        groups=[]
        for w,s in product(c["worlds"],orders):
            raw={a:read(m[w,a,s]) for a in c["controls"]}
            b=raw[c["controls"][0]]
            if {r["public"] for r in raw.values()}!={observations} or len({r["demand"] for r in raw.values()})!=1:
                raise ValueError("Unpaired held-out group")
            results={a:consequence(c,r,b) for a,r in raw.items()}
            feasible=[a for a,r in results.items() if r["passed"]]
            actions=[a for a in feasible if a!=c["controls"][0]]
            lowest=min((raw[a]["cost"] for a in feasible),default=None)
            group=dict(world=w,order=s,alternatives=actions,baseline_passed=results[c["controls"][0]]["passed"],
                       results=results,native=raw)
            groups.append(group)
            for d in sealed["decisions"]:
                if d["site"]==site:
                    a=d["applied"]
                    actual=results[a]
                    applied_rows.append({**d,"world":w,"order":s,"realized":w==c["worlds"][0] and s==orders[0],
                        **actual,"normalized_cost_change":actual["cost_change"]/c["scale"],
                        "regret_native_cost":raw[a]["cost"]-lowest if lowest is not None and a in feasible else None})
        sets=[set(g["alternatives"]) for g in groups]
        within_order={}
        for s in orders:
            menus=[set(g["alternatives"]) for g in groups if g["order"]==s]
            within_order[str(s)]={"common":sorted(set.intersection(*menus)),
                                  "each_world_has_alternative":all(menus),"all_worlds_empty":not any(menus)}
        cases[site]={"common_heldout":sorted(set.intersection(*sets)),"by_order":within_order,"groups":groups}
    summary=[]
    for level,name in product(range(1,len(spec["budgets_in_complete_panels"])+1),spec["methods"]):
        panel=[r for r in applied_rows if r["budget"]==level and r["method"]==name]
        primary=[r for r in panel if r["realized"]]
        issued=[r for r in primary if r["issued"]]
        exposure=[r for r in panel if r["issued"]]
        harmful=sum(r["harmful"] for r in issued)
        def mean_by_site(field):
            groups=defaultdict(list)
            for r in panel:
                groups[r["site"]].append(r[field])
            return mean(map(mean,groups.values()))
        summary.append(dict(budget=level,method=name,tasks=len(primary),issued=len(issued),harmful=harmful,
            conditional_harm=harmful/len(issued) if issued else None,
            realized_normalized_cost=mean(r["normalized_cost_change"] for r in primary),
            all_worlds_normalized_cost=mean_by_site("normalized_cost_change"),
            issued_world_orders=len(exposure),failing_issued_world_orders=sum(not r["passed"] for r in exposure),
            harmful_issued_world_orders=sum(r["harmful"] for r in exposure),
            all_task_search_queries=sum(r["search"] for r in primary),
            all_task_confirmation_queries=sum(r["confirmation"] for r in primary)))
    result={"decisions_sha256":sha(storage/"decisions.json"),"cases":cases,"consequences":applied_rows,"summary":summary}
    freeze(storage/"scores.json",result)
    return {"summary":summary,"scores":str(storage/"scores.json")}
