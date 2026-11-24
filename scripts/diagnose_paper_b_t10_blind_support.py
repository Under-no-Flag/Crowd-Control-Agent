"""Test whether the true blind stock can occur anywhere in each sealed continuous history set."""
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.optimize import LinearConstraint, linprog, minimize

from paper_b_observation_pool import ConsistencySet, HallHistory
from run_paper_b_t10_observation_pool import PRESET, ROOT, load, sha, verify_pools, write
from score_paper_b_t10_observation_pool import heldout, span


def stock_witness(model, observed, stock, radius):
    h = model.hall
    # Blind = N - visible at t0 - completed exits. This equality is used only by the scorer.
    c = (-2*h.exited[-1]-h.visible[-1])@h.expand
    rhs = stock-(h.n-h.v1)
    lp_args = dict(A_ub=model.G,b_ub=h.bounds,A_eq=c[None,:],b_eq=[rhs],bounds=model.range,method="highs")
    start = linprog(np.zeros(len(c)),**lp_args)
    if start.status==2:
        return dict(status="outside_physics")
    if not start.success:
        return dict(status="unresolved")
    target = np.linalg.solve(model.chol,np.array(observed[:model.dim])-h.intercept[:model.dim])
    def objective(v):
        residual = model.A@v-target
        return float(residual@residual), 2*model.A.T@residual
    fit = minimize(objective,start.x,method="SLSQP",jac=True,bounds=model.range,
                   constraints=[LinearConstraint(model.G,-np.inf,h.bounds),LinearConstraint(c,rhs,rhs)],
                   options=dict(ftol=1e-11,maxiter=500))
    q,grad = objective(fit.x)
    if not h.physical(h.expand@fit.x) or abs(c@fit.x-rhs)>1e-6:
        return dict(status="unresolved")
    dual = linprog(grad,**lp_args)
    if not dual.success:
        return dict(status="unresolved")
    lower = max(0., min(q,q+dual.fun-grad@fit.x))
    if q<=radius**2+1e-8:
        status="feasible"
    elif lower>radius**2+1e-8:
        status="outside_observation_set"
    else:
        status="unresolved"
    return dict(status=status,minimum_distance_bounds=[float(np.sqrt(lower)),float(np.sqrt(q))],radius=radius)


def run():
    spec=load(PRESET)
    out=ROOT/spec["output"]
    events=verify_pools(out)
    raw=Path(load(ROOT/spec["panel"]/"seal.json")["root"])
    bank=load(ROOT/spec["work_bank"]/"design.json")
    hall=HallHistory(bank["physical_config"],spec)
    cal=load(out/"calibration.json")
    hall.set_operator(cal["beta"])
    models={m:ConsistencySet(hall,cal["covariance"]["total"],int(m),spec) for m in ("3","4")}
    cases={}
    for n,event in events.items():
        p=event["public"]
        truth=heldout(raw,n,p,bank)
        state=hall.state(truth["profile"])
        measured_visible=p["values"][3]
        cases[n]=dict(active_error=state["active"]-truth["blind"]-measured_visible,
                      visible_error=state["visible"]-measured_visible,blind_error=state["blind"]-truth["blind"],
                      arms={})
        for arm,model in models.items():
            effective=event["online"][arm]["lambda_effective"]
            cases[n]["arms"][arm]=(stock_witness(model,p["values"],truth["blind"],model.tau*effective)
                                   if effective else dict(status="severe_mismatch"))
    counts={arm:dict(Counter(c["arms"][arm]["status"] for c in cases.values())) for arm in models}
    errors={k:span([v[k] for v in cases.values()]) for k in ("active_error","visible_error","blind_error")}
    write(out/"blind_support.json",dict(pool_seal=sha(out/"pool_seal.json"),scorer=sha(Path(__file__)),counts=counts,
                                       error_people=errors,cases=cases))
    print(counts,errors)


if __name__=="__main__":
    run()
