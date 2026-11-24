"""Exploratory fixed-size support-point sampling. Generate from public inputs before scoring against hidden states."""
import copy
import hashlib
from pathlib import Path

import numpy as np
from scipy.optimize import LinearConstraint, minimize
from paper_b_observation_pool import ConsistencySet, HallHistory
from run_paper_b_t10_observation_pool import PRESET, ROOT, load, sha, verify_pools, write
from score_paper_b_t10_observation_pool import evaluate, heldout


def augment(model, y, arm):
    worlds = arm["worlds"]
    if len(worlds)<3:
        return []
    h=model.hall
    current=np.array([w["state"]["blind"] for w in worlds])
    interior=[int(i) for i in np.argsort(abs(current-np.median(current)),kind="stable")
              if current[i] not in (min(current),max(current))]
    direction=(-2*h.exited[-1]-h.visible[-1])@h.expand
    whitened=np.linalg.solve(model.chol,y[:model.dim]-h.intercept[:model.dim])
    radius=arm["lambda_effective"]*model.tau
    constraints=[LinearConstraint(model.G,-np.inf,h.bounds),
                 dict(type="ineq",fun=lambda v:radius**2-np.sum((model.A@v-whitened)**2),
                      jac=lambda v:-2*model.A.T@(model.A@v-whitened))]
    changes=[]
    taken={w["history_digest"] for w in worlds}
    for sign,anchor in ((1.,np.argmin(current)),(-1.,np.argmax(current))):
        if not interior:
            break
        old=worlds[anchor]
        start=np.array(old["history_bins"])
        fit=minimize(lambda v:(float(sign*direction@v),sign*direction), start, jac=True,
                     method="SLSQP",bounds=model.range,constraints=constraints, options=dict(ftol=1e-11,maxiter=600))
        best_value=sign*current[anchor]
        best=None
        for weight in (1.,.999,.995,.99,.98,.95,.9,.8,.6,.4,.2):
            bins=start+weight*(fit.x-start)
            profile=h.expand@bins
            r=np.diff(np.r_[0,np.floor(np.cumsum(profile)+.5)]).astype(int)
            if not h.physical(profile) or not h.physical(r):
                continue
            distance=model.distance(h.observation(r),y)
            if max(distance,model.distance(h.observation(profile),y))>radius+1e-8:
                continue
            digest=hashlib.sha256(r.astype("<i4").tobytes()).hexdigest()
            state=h.state(r)
            if sign*state["blind"]>=best_value-1e-8 or digest in taken:
                continue
            best_value=sign*state["blind"]
            best=dict(history_bins=bins.tolist(),history_rates=r.tolist(),state=state,predicted=h.observation(r).tolist(),
                      distance=distance,history_digest=digest)
        if best is not None:
            i=interior.pop(0)
            # Retain the removed world's future bookings and dwell, changing only its compatible history.
            changes.append(dict(index=i,world=dict(worlds[i],**best)))
            taken.add(best["history_digest"])
    return changes


def run():
    spec=load(PRESET)
    out=ROOT/spec["output"]
    dest=out/"support_points"
    events=verify_pools(out)
    bank=load(ROOT/spec["work_bank"]/"design.json")
    hall=HallHistory(bank["physical_config"],spec)
    cal=load(out/"calibration.json")
    hall.set_operator(cal["beta"])
    models={m:ConsistencySet(hall,cal["covariance"]["total"],int(m),spec) for m in ("3","4")}
    public_changes={n:{m:augment(model,np.asarray(e["public"]["values"]),e["online"][m]) for m,model in models.items()}
                    for n,e in events.items()}
    write(dest/"replacements.json",public_changes)
    write(dest/"seal.json",dict(source=sha(Path(__file__)),original=sha(out/"pool_seal.json"),replacements=sha(dest/"replacements.json"),
                               design="Exploratory after primary blind-stock coverage was scored. Seek both ends using public constraints only. Keep the original pool size and future allocations."))
    # Private evaluation begins only after the public-only replacements have been frozen.
    raw=Path(load(ROOT/spec["panel"]/"seal.json")["root"])
    results={}
    for n,e in events.items():
        event=copy.deepcopy(e)
        truth=heldout(raw,n,event["public"],bank)
        results[n]={}
        for m,model in models.items():
            for change in public_changes[n][m]:
                event["online"][m]["worlds"][change["index"]]=change["world"]
            r=evaluate(hall,model,event,truth,spec["reference_tolerances"])
            results[n][m]=dict(size=r["n"],changed=len(public_changes[n][m]),blind_bracketed=r["blind_bracketed"],
                               joint_near=sum(v["joint_near"] for v in r["endpoints"]))
    summary={m:{k:sum(row[m][k] for row in results.values()) for k in ("size","changed","blind_bracketed","joint_near")} for m in models}
    write(dest/"scores.json",dict(seal=sha(dest/"seal.json"),summary=summary,events=results))
    print(summary,flush=True)


if __name__=="__main__":
    run()
