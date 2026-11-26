"""Eight Paper B decision methods on metered native queries; no reference access."""
import json
from math import dist, floor
import os
from pathlib import Path
from statistics import mean
import subprocess
import sys

from crowd_control_agent.provenance import read
from .flow_network import coarse_outcome


def response(case,x,b,incumbent):
    """Positive g indicates failure; J uses a preregistered, site-specific cost unit."""
    scale=case["scale"]
    if case["scene"]=="station":
        g=[(a-v-3)/3 for a,v in zip(x["peak"],b["peak"],strict=True)]
        g.extend([(b["exit"]-x["exit"])/10,0 if incumbent else (x["cost"]-.95*b["cost"])/scale])
    else:
        g=[(n-(case["spatial_limit_s"]-1))/10 for n in x["streak"]]
        if case["scene"]=="bund_waterfront":
            g.append((b["exit"]-x["exit"])/10)
    return dict(g=g,J=x["cost"]/scale)


class Meter:
    def __init__(self,case,entries,limit):
        self.case=case
        self.entries=entries
        self.limit=limit
        self.seen={}

    def query(self,w,a,s):
        key=(w,a,s)
        if key in self.seen:
            return self.seen[key]
        base=self.case["controls"][0]
        if a!=base and (w,base,s) not in self.seen:
            raise ValueError("A matched baseline must be purchased before a candidate")
        if len(self.seen)>=self.limit:
            raise ValueError("Method exceeded the native query budget")
        x=read(self.entries[key])
        b=x if a==base else read(self.entries[w,base,s])
        if (b["public"],b["demand"])!=(x["public"],x["demand"]):
            raise ValueError("Unpaired public history or input roster")
        self.seen[key]=response(self.case,x,b,a==base)
        return self.seen[key]

    def trace(self):
        return [dict(world=w,action=a,seed=s,**row) for (w,a,s),row in self.seen.items()]


def by_cost(case,outcomes,average=False):
    actions=case["controls"]
    base=actions[0]
    worlds=list(outcomes)
    aggregate=mean if average else max
    allowed=[]
    for a in actions:
        g=list(zip(*(outcomes[w][a]["g"] for w in worlds),strict=True))
        delta=[outcomes[w][a]["J"]-outcomes[w][base]["J"] for w in worlds]
        if max(map(aggregate,g))<=1e-10 and aggregate(delta)<=1e-10:
            allowed.append(a)
    if not allowed:
        return dict(action=None,menu=[],status="no_predicted_alternative")
    if average:
        objective={a:mean(outcomes[w][a]["J"] for w in worlds) for a in allowed}
    else:
        optimum={w:min(outcomes[w][a]["J"] for a in actions if max(outcomes[w][a]["g"])<=1e-10) for w in worlds}
        objective={a:max(outcomes[w][a]["J"]-optimum[w] for w in worlds) for a in allowed}
    winner=min(allowed,key=lambda a:(round(objective[a],10),actions.index(a)))
    return dict(action=winner,menu=allowed,status="ranked" if len(allowed)>1 else "direct",objective=objective)


def nearest(case):
    features=case["features"]
    centre=list(map(mean,zip(*features,strict=True)))
    return case["worlds"][min(range(len(features)),key=lambda i:dist(features[i],centre))]


def forecast(workspace,case,packet):
    cfg=read(workspace/case["model"])
    prior=read(workspace/"config/experiments/five_site_queue.json")[case["scene"]]
    raw={w:{a:coarse_outcome(case,cfg,prior,w,a,packet) for a in case["controls"]} for w in case["worlds"]}
    base=case["controls"][0]
    return {w:{a:response(case,x,raw[w][base],a==base) for a,x in table.items()} for w,table in raw.items()},raw


def simple(name,case,packet,meter,orders):
    actions=case["controls"]
    worlds=case["worlds"]
    if name=="rule":
        visible={sensor:n for _,_,sensor,n in packet}
        rule=case["rule"]
        above=any(n>=rule["threshold"]*(2 if case["scene"]=="gorge" and k.endswith("mouth") else 1)
                  for k,n in visible.items())
        chosen=rule["control"] if above else actions[0]
        return dict(action=chosen,status="sensor_rule",menu=[chosen],latest_counts=visible)
    tested=[nearest(case)] if name=="point" else worlds
    samples={w:{a:[] for a in actions} for w in tested}
    for seed in orders:
        for w in tested:
            for a in actions:
                if len(meter.seen)<meter.limit:
                    samples[w][a].append(meter.query(w,a,seed))
    if name=="blackbox":
        def features(w,a):
            return [*case["features"][worlds.index(w)],*[int(a==b) for b in actions]]
        xs,ys=[],[]
        for (w,a,_),r in meter.seen.items():
            xs.append(features(w,a))
            ys.append([r["J"],*r["g"]])
        path=Path(os.environ.get("CROWD_ALPHAPOSE_PYTHON","D:/Anaconda/envs/Alphapose/python.exe")).resolve()
        if path.parent.name.lower()!="alphapose" or not path.is_file():
            raise ValueError("The registered Alphapose neural environment is unavailable")
        keys=[(w,a) for w in worlds for a in actions]
        result=subprocess.run([str(path),str(Path(__file__).with_name("neural.py"))],
                              input=json.dumps({"x":xs,"y":ys,"predict":[features(*k) for k in keys]}),
                              text=True,capture_output=True,check=True,
                              env={**os.environ,"OPENBLAS_NUM_THREADS":"1","OMP_NUM_THREADS":"1","MKL_NUM_THREADS":"1"})
        fit=json.loads(result.stdout)
        if Path(fit["interpreter"]).resolve()!=path:
            raise ValueError("Unexpected neural interpreter")
        table={w:{} for w in worlds}
        for (w,a),v in zip(keys,fit.pop("predictions"),strict=True):
            table[w][a]=dict(J=v[0],g=v[1:])
        return dict(**by_cost(case,table),network=fit,predictions=table)
    table={w:{a:dict(J=mean(r["J"] for r in rs),g=list(map(mean,zip(*(r["g"] for r in rs),strict=True))))
              for a,rs in candidates.items()} for w,candidates in samples.items()}
    return by_cost(case,table,average=name=="mean")


def decide(workspace,spec,case,packet,name,budget,bank,terminal,coarse):
    legacy=str(workspace/"scripts")
    if legacy not in sys.path:
        sys.path.insert(0,legacy)
    from paper_b_residual_search import SearchSettings, run_search
    from paper_b_certify_actions import certify
    worlds,actions=case["worlds"],case["controls"]
    count=len(worlds)*len(actions)
    limit=floor(budget["search"]*count)
    end_limit=floor(budget["confirmation"]*count)
    if name in ("rule","point","mean","blackbox"):
        meter=Meter(case,{**bank,**terminal},limit+end_limit)
        output=simple(name,case,packet,meter,spec["search_orders"]+spec["confirmation_orders"])
        return output,dict(search=meter.trace(),confirmation=[],budget=limit+end_limit)
    options=spec["solver"]
    settings=SearchSettings(min_reps=options["min_reps"],z=spec["z"],beta=options["beta"],
                            length_scale=options["length_scale"],g_prior_sd=1,dJ_prior_sd=1,
                            epsilon_g=options["epsilon_g"],epsilon_J=options["epsilon_J"],
                            epsilon_loss=options["cost_tolerance"])
    design=Meter(case,bank,limit)
    confirm=Meter(case,terminal,end_limit)
    features=dict(zip(worlds,case["features"],strict=True))
    anchors=[nearest(case)]
    if name=="ocba":
        # Fund complete initial paired replicates on a preselected, space-filling fixed pool.
        capacity=min(len(worlds),limit//(len(actions)*settings.min_reps))
        while len(anchors)<capacity:
            anchors.append(max((w for w in worlds if w not in anchors),
                               key=lambda w:min(dist(features[w],features[v]) for v in anchors)))
    search=run_search(features,coarse,actions,spec["search_orders"],limit,design.query,
                      initial_worlds=anchors,method="uniform" if name=="unpaired" else name,settings=settings)
    # No pre-issue survey distinguishes these latent worlds, so no conditional group
    # may be certified by looking up its future arrival rate.
    observable={w:{"rates":[]} for w in worlds}
    output,confirmation=certify(worlds,actions,observable,search,confirm.query,spec["confirmation_orders"],
                                end_limit,z=spec["z"],tolerance=0,interval=name=="unpaired",
                                posterior_order=name=="residual")
    if len(design.seen)!=search["used"] or len(confirm.seen)!=confirmation["used"]:
        raise ValueError("Uncharged native query")
    output["fixed_support"]=anchors
    output["certified_receiving_capacity"]=None
    return output,dict(search=search["trace"],allocations=search["allocations"],confirmation=confirmation["trace"],
                       budget=limit+end_limit)
