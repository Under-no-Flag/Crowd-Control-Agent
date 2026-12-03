"""Evaluate safe effective action, relative delay reduction and feasible-action regret."""
from collections import defaultdict
from pathlib import Path
from statistics import mean, median, stdev
from math import sqrt
import numpy as np

from crowd_control_agent.provenance import read, write, sha, digest
from crowd_control_agent.evaluation.budget_methods import csv_rows
from crowd_control_agent.simulation.massmotion import run_native_job
from crowd_control_agent.orchestration.native_capacity import queued_worker, THREADS
from .decision_exposure import exposure, other_channels, records


def enroll(root, archive, spec, replay):
    wes = read(root/spec["wes"])
    folder = root/"doc/record/assets"
    rows = records(folder/(wes["id"]+"_逐项.csv"))
    if digest(rows)!=spec["wes_index_digest"]:
        raise ValueError("Changed history, seed, action or safety input")
    upstream = read(folder/(wes["id"]+"_汇总.json"))
    if (upstream["protocol"]!=replay or sha(root/replay["reference"])!=upstream["manuscript_sha256"] or
            any(sha(archive/name)!=value for name,value in upstream["archive_sha256"].items())):
        raise ValueError("Changed reference registration")
    path = archive/wes["repair_release"]
    if sha(path)!=wes["repair_sha256"]:
        raise ValueError("Changed repair enrollment")
    for name,screen in read(path)["screens"].items():
        if not name.startswith("independent/repair/"):
            continue
        history, order = name.split("/")[-1].split("r")
        supplement = read(path.parent/name/"summary.json")["measured"]["early"]
        for r,receipt in zip(supplement,screen["early"]["outcomes"],strict=True):
            for act, key, dbkey in (("routine","baseline_folder","baseline_database"),("early","trial_folder","trial_database")):
                source = Path(r[key])
                row = read(source/"measurement.json")
                if row["database"]!=receipt[dbkey] or r["world"]!=receipt["world"]:
                    raise ValueError("Unpaired repair input")
                audit = read(source/"audit_receipt.json")
                passed = (audit["longest"].get("upper",0)<10 and max((n for k,n in audit["entrance_queue_peaks"].items()
                          if k.split("_")[0] in ("5","6","7")), default=0)<=45)
                actual = receipt["passages_during_extra_opening"].get("early",{})
                rows.append(dict(panel="repair",site="bund_waterfront",history=history,order=str(order),
                     world=str(receipt["world"]),delay="0",group="repair",condition=str(receipt["world"]),
                     policy=act,action=act,baseline="routine",alerted="False",is_draw="False",
                     physical_action=str(act=="early" and actual.get("6_down",0)+actual.get("6_up",0)>0),
                     action_database=row["database"],usual_database=receipt["baseline_database"],
                     source=source.relative_to(archive).as_posix(),gated="0" if passed else "1",containing_peak="NA"))
    return rows


def measure_all(root, archive, spec, replay, rows):
    worker = Path(__file__).with_name("decision_sdk_frames.py")
    module = Path(__file__).with_name("decision_exposure.py")
    layout = root/"config/geometry/bund_behavior_layout.json"
    geometry = other_channels(read(layout))
    out = archive/"decision_metrics_cache"
    sources = {r["action_database"]:(r["site"],archive/r["source"]) for r in rows if r["source"]!="NA"}
    branches = []
    for db,(site,folder) in sorted(sources.items()):
        name = "waterfront" if site=="bund_waterfront" else site
        fps = read(folder/"run_job.json")["config"].get("fps",1)
        start,end = replay["windows"][site]
        branches.append(dict(sha=db,database=str(folder/(name+".mmdb")),
                             sample_frames=[(start+17)*fps-1,(end-13)*fps-1]))
    code = digest([sha(module),sha(module.with_name("bund_queue.py")),sha(layout),spec["slow_mps"],
                   spec["stair_approach_abs_x_m"],replay["windows"]])
    measured = {}
    sample=branches[:spec["sdk_sample_databases"]]
    job = dict(mode="probe",branches=sample,worker=sha(worker))
    dest = out/"sdk"/digest(job)[:20]
    with queued_worker(THREADS):
        run_native_job(dest,job,["frames.json"],worker,"DECISION_SDK_FRAMES")
    signatures = read(dest/"frames.json")
    for i in range(0,len(branches),100):
        batch = branches[i:i+100]
        for branch in batch:
            db = branch["sha"]
            site, folder = sources[db]
            stages = ["run_files.json","run_job.json","sensors_files.json" if site=="station" else "audit_files.json"]
            validation = signatures.get(db,{})
            key = digest([code,db,validation,*[sha(folder/name) for name in stages]])
            cache = out/"scores"/(key+".json")
            if cache.exists():
                stored = read(cache)
                if stored["key"]!=key or stored["digest"]!=digest(stored["result"]):
                    raise ValueError(f"Changed cached measurement {cache}")
                result = stored["result"]
            else:
                result = exposure(folder,site,db,validation,spec,replay["windows"],geometry)
                write(cache,dict(key=key,digest=digest(result),result=result))
            measured[db] = result
        print(f"Verified {min(i+100,len(branches))}/{len(branches)} native archives",flush=True)
    return measured


def command(args, spec):
    if args.stage not in ("plan","diagnose") or args.out is None or any(
            value is not None for value in (args.config,args.workers,args.initializer,args.assessment,args.policy)):
        raise ValueError("Use plan or diagnose and pass the sealed archive root with --out")
    root, archive = args.workspace.resolve(),args.out.resolve()
    replay = read(root/spec["replay"])
    if args.stage=="plan":
        return dict(preset=spec,reference=replay["reference"],windows=replay["windows"])
    rows = enroll(root,archive,spec,replay)
    measured = measure_all(root,archive,spec,replay,rows)
    return report(root,archive,spec,replay,rows,measured)


def all_pass(items):
    return False if False in items else None if None in items else True


def any_pass(items):
    return True if True in items else None if None in items else False


def branch_cost(m, weight):
    return m["queue_s"]+m["excess_s"]+weight*m["terminal"]


def task_action(pair, measured, weight, delta, local):
    if sorted(int(r["order"]) for r in pair)!=[0,1]:
        raise ValueError("Each reference task needs exactly two distinct replay orders")
    base = [measured.get(r["usual_database"]) for r in pair]
    act = [measured.get(r["action_database"]) for r in pair]
    site = pair[0]["site"]
    default = all(r["action"]==r["baseline"] for r in pair)
    space, completion, activation = [],[],[]
    for r,m,b in zip(pair,act,base,strict=True):
        if m is None:
            space.append(None)
        elif float(r["gated"])>0 or (site=="gorge" and m["queue_peak"]>95):
            space.append(False)
        elif site=="station" and int(r["containing_peak"])>140 and not local:
            space.append(None)
        else:
            space.append(True)
        if site=="gorge":
            completion.append(m["unserved_900"]==0 if m else None)
        elif site=="station":
            completion.append(m["completed"]>=.98*b["completed"] if m and b else None)
        activation.append({"True":True,"False":False,"NA":None}[r["physical_action"]])
    safe = all_pass(space+completion)
    cost_lower = sum(branch_cost(m,weight) for m in act if m is not None)/len(act)
    j = mean(branch_cost(m,weight) for m in act) if all(act) else None
    j0 = mean(branch_cost(m,weight) for m in base) if all(base) else None
    gain = j0-j if j is not None and j0 is not None else None
    improved = gain>delta if gain is not None else False if j0 is not None and j0-cost_lower<=delta else None
    hit = all_pass([not default,any_pass(activation),safe,improved])
    return dict(action="|".join(sorted({r["action"] for r in pair})), default=default,
                activated=any_pass(activation), spatial=all_pass(space), feasible=safe, improved=improved, hit=hit,
                cost=j, cost_lower=cost_lower, base_cost=j0, gain=gain, rdr=100*gain/j0 if gain is not None and j0>0 else None,
                alert=all(r["alerted"]=="True" for r in pair),
                delta_completed=mean(m["completed"]-b["completed"] for m,b in zip(act,base)) if all(act+base) else None,
                delta_visits=mean(m["completed_visits"]-b["completed_visits"] for m,b in zip(act,base))
                if site=="bund_waterfront" and all(act+base) else None)


def evaluate(rows, measured, weight, delta, local=False):
    cells = defaultdict(lambda: defaultdict(list))
    for r in rows:
        key = (r["panel"],r["site"],r["history"],r["world"],r["delay"])
        cells[key][r["policy"]].append(r)
    tasks = []
    for (panel,site,h,world,delay),policies in cells.items():
        scores = {p:task_action(pair,measured,weight,delta,local) for p,pair in policies.items()}
        menu = {p:scores[p] for p,pair in policies.items() if all(r["action"]==p for r in pair)}
        opportunity = any_pass([x["hit"] for x in menu.values()])
        safe_candidates = {p:x["cost"] for p,x in menu.items() if x["feasible"] is True and x["cost"] is not None}
        possible = [x["cost_lower"] for x in menu.values() if x["feasible"] is not False]
        best = min(safe_candidates.values(),default=None)
        floor = min(possible,default=None)
        oracle = ("empty" if not possible else "exact" if best is not None and best==floor else "incomplete")
        overload = all_pass([None if x["spatial"] is None else not x["spatial"] for x in menu.values()])
        for p,x in scores.items():
            pair = policies[p]
            denom = x["base_cost"]
            selected = x["cost"]
            known = denom is not None and denom>0 and selected is not None
            npr = 100*(selected-best)/denom if known and oracle=="exact" else None
            if x["feasible"] is True and npr is not None and npr < -1e-10:
                raise ValueError("Feasible action beats certified optimum")
            tasks.append(dict(panel=panel,site=site,history=h,world=world,delay=int(delay),policy=p,
                              condition=pair[0]["condition"],is_draw=all(r["is_draw"]=="True" for r in pair),
                              group="|".join(sorted({r["group"] for r in pair})),
                              **x,opportunity=opportunity,
                              other_opportunity=any_pass([v["hit"] for a,v in menu.items() if a!=x["action"]]),
                              overload=overload,oracle=oracle,oracle_cost_upper=best,
                              oracle_cost_lower=floor,verified_best="|".join(k for k,v in safe_candidates.items() if v==best),
                              npr=npr,npr_low=100*(selected-best)/denom if known and best is not None else None,
                              npr_high=100*(selected-floor)/denom if known and floor is not None else None))
    return tasks


def estimate(rows,key):
    clusters = defaultdict(list)
    for r in rows:
        if r[key] is not None:
            clusters[r["history"]].append(r[key])
    values = [mean(x) for x in clusters.values()]
    return dict(n=sum(map(len,clusters.values())),histories=len(values),mean=mean(values) if values else None,
                median=median(values) if values else None,
                se=stdev(values)/sqrt(len(values)) if len(values)>1 else None)


def feasible_rate(rows):
    # Each task admits only (hit, opportunity) in {(0,0),(0,1),(1,1)}.
    possibilities = {(0,0)}
    for r in rows:
        increments = [(hit,op) for hit,op in ((0,0),(0,1),(1,1))
                      if (r["hit"] is None or hit==r["hit"]) and (r["opportunity"] is None or op==r["opportunity"])
                      and not (op and not hit and r["other_opportunity"] is False)]
        possibilities = {(a+c,b+d) for a,b in possibilities for c,d in increments}
    ratios = [100*a/b for a,b in possibilities if b]
    return dict(low=min(ratios,default=None),high=max(ratios,default=None),may_be_empty=(0,0) in possibilities)


def summary(rows):
    feasible_choices = [r for r in rows if r["feasible"] is True]
    alert = [(r["alert"],r["overload"]) for r in rows if r["overload"] is not None]
    tp = alert.count((True,True)); fp = alert.count((True,False)); fn = alert.count((False,True))
    return dict(n=len(rows),hits=sum(r["hit"] is True for r in rows),hit_unknown=sum(r["hit"] is None for r in rows),
                opportunities=sum(r["opportunity"] is True for r in rows),
                opportunity_unknown=sum(r["opportunity"] is None for r in rows),sear_feasible=feasible_rate(rows),
                gain=estimate(rows,"gain"),rdr=estimate(rows,"rdr"),completed=estimate(rows,"delta_completed"),
                completed_visits=estimate(rows,"delta_visits"),
                zero_baseline=sum(r["base_cost"]==0 for r in rows),
                feasible=sum(r["feasible"] is True for r in rows),infeasible=sum(r["feasible"] is False for r in rows),
                empty=sum(r["oracle"]=="empty" for r in rows),incomplete=sum(r["oracle"]=="incomplete" for r in rows),
                exact=sum(r["oracle"]=="exact" for r in rows),npr_feasible=estimate(feasible_choices,"npr"),
                npr_raw=estimate(rows,"npr"),npr_unsafe=estimate([r for r in rows if r["feasible"] is False],"npr"),
                alert=dict(tp=tp,fp=fp,fn=fn,known=len(alert),f1=2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else None))


def groups(tasks,replay):
    grouped = defaultdict(list)
    for r in tasks:
        panel,site,policy = r["panel"],r["site"],r["policy"]
        if panel=="publication":
            grouped[f"常规/{site}/{policy}"].append(r)
            grouped[f"工况/{site}/{r['group']}/{policy}"].append(r)
        elif panel=="inspection" and r["delay"]==0 and "/" not in policy:
            grouped[f"条件/{site}/{r['condition']}/{policy}"].append(r)
        elif panel=="inspection" and r["is_draw"] and r["delay"]==replay["inspection_delays"][site] and policy.endswith("/0.15"):
            grouped[f"现场策略/{site}/{policy}"].append(r)
        elif panel=="repair":
            grouped[f"检修/{site}/{policy}"].append(r)
    return {k:summary(v) for k,v in grouped.items()}


def paired_rdr_tests(tasks,replay,spec):
    from scipy.stats import rankdata
    rng=np.random.default_rng(spec["bootstrap_seed"])
    results={}
    for site,act in replay["fixed_actions"].items():
        values=np.asarray([r["rdr"] for r in tasks if r["site"]==site and r["panel"]=="publication"
                           and r["policy"]==act and r["rdr"] is not None])
        if not values.size:
            continue
        boots=rng.choice(values,size=(spec["bootstrap_samples"],len(values))).mean(axis=1)
        v=values[values!=0]
        ranks=rankdata(abs(v),method="average")
        # Exact sign randomization conditional on the observed nonzero absolute ranks.
        null=np.array([0.])
        for rank in ranks:
            null=np.concatenate((null+rank,null-rank))
        observed=abs(np.sign(v)@ranks)
        results[site]=dict(n=len(values),nonzero=len(v),bootstrap95=np.quantile(boots,[.025,.975]).tolist(),
                           wilcoxon_exact=float(np.mean(np.abs(null)>=observed)))
    running=0
    for i,site in enumerate(sorted(results,key=lambda s:results[s]["wilcoxon_exact"])):
        running=max(running,min(1.,(len(results)-i)*results[site]["wilcoxon_exact"]))
        results[site]["holm"]=running
    return results


def report(root,archive,spec,replay,rows,measured):
    from .wes_replay import bund_traces
    wes = read(root/spec["wes"])
    traces, hashes = bund_traces(root,archive,replay,wes)
    for db,queues in traces.items():
        total=[sum(v) for v in zip(*queues.values(),strict=True)]
        m=measured[db]
        if (sum(total),total[-1],max(total))!=(m["queue_s"],m["terminal"],m["queue_peak"]):
            raise ValueError(f"Study entrances differ from the independent SDK trace {db}")
    weight,delta=spec["primary_terminal_s"],spec["primary_delta_person_s"]
    tasks = evaluate(rows,measured,weight,delta)
    primary = groups(tasks,replay)
    sensitivity = {}
    for w,d in sorted({(w,delta) for w in spec["terminal_seconds"]}|{(weight,d) for d in spec["delta_person_s"]}):
        if (w,d)!=(weight,delta):
            sensitivity[f"w{w}_d{d}"] = groups(evaluate(rows,measured,w,d),replay)
    local = groups(evaluate(rows,measured,weight,delta,local=True),replay)
    dest = root/"doc/record/assets"
    stem=spec["id"]
    csv_rows(dest/(stem+"_任务.csv"),tasks)
    detail = []
    for r in rows:
        m=measured.get(r["action_database"],{})
        detail.append({**{k:r[k] for k in ("panel","site","history","order","world","delay","policy","action","source",
                                           "usual_database","action_database","physical_action","gated","containing_peak")},
                       **{k:m.get(k) for k in next(iter(measured.values()))}})
    csv_rows(dest/(stem+"_分支.csv"),detail)
    inputs = {name:sha(root/name) for name in [replay["reference"],spec["replay"],spec["wes"],
             *["src/crowd_control_agent/analysis/"+f for f in ("decision_metrics.py","decision_exposure.py",
                 "decision_sdk_frames.py","decision_metric_figures.py","bund_queue.py")]]}
    write(dest/(stem+"_汇总.json"),dict(preset=spec,inputs=inputs,repair_sha256=wes["repair_sha256"],
          released=read(dest/(wes["id"]+"_汇总.json"))["archive_sha256"],unique_databases=len(measured),
          independent_queue_trace_sha256=hashes,independent_queue_databases=len(traces),
          primary=primary,local_spatial_only=local,sensitivity=sensitivity,rdr_tests=paired_rdr_tests(tasks,replay,spec)))
    from .decision_metric_figures import render
    render(dest,stem,primary,replay)
    return dict(tasks=len(tasks),rows=len(rows),databases=len(measured),output=str(dest))
