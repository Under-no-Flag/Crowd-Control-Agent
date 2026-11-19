"""Delayed camera-independent service counters for a native closed-loop development experiment."""
from paper_b_baseline_decisions import assess, decide


def validate_feedback(spec, cfg):
    integer_fields = {"period_s", "report_lag_s", "action_lag_s", "forecast_s", "world_budget",
                      "switch_cost_person_s", "queue_limit", "rule_deadband"}
    if "action_budget" in spec:
        integer_fields.add("action_budget")
    if set(spec) != integer_fields | {"actions", "rate_offsets", "policies"}:
        raise ValueError("Unknown or missing feedback options")
    if any(type(spec[k]) is not int or spec[k] < 0 for k in integer_fields):
        raise ValueError("Nonnegative integer timing, budget and threshold required")
    period = spec["period_s"]
    if not (0 < spec["report_lag_s"] < period and 0 < spec["action_lag_s"] < period
            and cfg["cutoff_s"] > period and spec["forecast_s"] > 0):
        raise ValueError("Invalid feedback timing")
    if cfg.get("service_location") != "receiver" or any(k in cfg for k in
            ("queue_feedback_measure", "transferable_slots_per_s")):
        raise ValueError("Delayed experiments require receiver service without a second feedback controller")
    actions = spec["actions"]
    if list(actions) != ["baseline","assist_a","assist_b"] or any(len(v) != 2 or
            any(type(n) is not int or n<0 for n in v) or sum(v)!=sum(actions["baseline"]) for v in actions.values()):
        raise ValueError("Three fixed-resource action pairs required")
    policies = spec["policies"]
    methods = {"maintain","rule","point","stratified","boundary","fixed_a","fixed_b"}
    if "action_budget" in spec:
        if len(spec["rate_offsets"]) != 3 or not 5 <= spec["action_budget"] <= 9:
            raise ValueError("Action-cell scheduling requires three alternatives and 5-9 cells")
        methods.update(("cell_stratified","cell_boundary"))
    methods.update("once_"+m for m in ("rule","point","stratified","cell_stratified","cell_boundary") if m in methods)
    if set(policies) != set(cfg["admission_capacity_per_s"]) or set(policies.values()) - methods:
        raise ValueError("Unknown feedback policy")
    if any(v!=actions["baseline"] for v in cfg["admission_capacity_per_s"].values()):
        raise ValueError("Every policy must begin with the same service capacity")
    offsets=spec["rate_offsets"]
    if (not offsets or any(len(v)!=2 or any(type(x) not in (int,float) for x in v) for v in offsets)
            or offsets[(len(offsets)-1)//2] != [0,0] or not 0<spec["world_budget"]<=len(offsets)
            or spec["queue_limit"]!=cfg["queue_limit_per_direction_people"]):
        raise ValueError("Invalid forecast alternatives or queue limit")


def schedule_cells(actions, simulate, budget, method):
    """Both schedulers share initial cells and the same finite-set stopping test."""
    worlds = (0, 1, 2)
    default = actions[0]
    initial = [(w, default) for w in worlds] + [(1, a) for a in actions[1:]]
    remaining = [(w, a) for a in actions[1:] for w in (0, 2)]
    seen = {cell: simulate(*cell) for cell in initial}
    def priority(cell):
        w, a = cell
        failed = any(max(v["g"]) > 0 for (_, act), v in seen.items() if act == a)
        projected = [x+y-z for x,y,z in zip(seen[1,a]["g"],seen[w,default]["g"],seen[1,default]["g"])]
        return failed, abs(max(projected))
    while True:
        possible = [a for a in actions if all(max(v["g"]) <= 0 for (_, act),v in seen.items() if act == a)]
        if not possible:
            state, choice = "no_common", None
            break
        if len(possible) == 1 and all((w, possible[0]) in seen for w in worlds):
            state, choice = "common", possible[0]
            break
        if not remaining:
            table = {w:{a:seen[w,a] for a in actions} for w in worlds}
            result = assess(worlds, actions, table, [0,1])
            state, choice = result["state"], result["action"]
            break
        if len(seen) == budget:
            state, choice = "undecided", None
            break
        cell = min(remaining, key=priority) if method == "cell_boundary" else remaining[0]
        remaining.remove(cell)
        seen[cell] = simulate(*cell)
    return dict(state=state, action=choice, branch_queries=len(seen),
                queried_cells=[list(cell) for cell in seen])


def choose(spec, method, samples, issued, effective, executed, current):
    first,last=samples[-2:]
    start=last["observed_at"]
    assert first["available_at"]<=last["available_at"]<=issued<effective
    if method.startswith("once_"):
        if len(samples)>2:
            return dict(issue=issued,effective=effective,observed_at=samples[1]["observed_at"],
                        available_at=samples[1]["available_at"],action=current,state="held",model_cells=0)
        method=method[5:]
    elapsed=start-first["observed_at"]
    q=last["queue"]
    rate=[(q[i]-first["queue"][i]+last["admitted"][i]-first["admitted"][i])/elapsed for i in (0,1)]
    assert min(rate)>=0
    if method in ("fixed_a","fixed_b"):
        return dict(issue=issued,effective=effective,observed_at=start,available_at=last["available_at"],
                    action="assist_a" if method=="fixed_a" else "assist_b",state="precommitted",
                    model_cells=0,estimated_arrivals=rate)
    difference=q[0]-q[1]
    rule="baseline" if abs(difference)<=spec["rule_deadband"] else ("assist_a" if difference>0 else "assist_b")
    actions=spec["actions"]
    pool=list(range(len(spec["rate_offsets"])))
    def simulate(w,a):
        arrivals=[max(0,x+y) for x,y in zip(rate,spec["rate_offsets"][w])]
        state=list(q)
        peak=list(q)
        loss=spec["switch_cost_person_s"]*int(a!=current)
        for t in range(start,effective+spec["forecast_s"]):
            capacity=actions[executed[t]] if t<issued else actions[current] if t<effective else actions[a]
            state=[max(0,n-c)+inflow for n,c,inflow in zip(state,capacity,arrivals)]
            peak=[max(i,j) for i,j in zip(peak,state)]
            loss+=sum(state)
        return dict(J=loss,g=[v-spec["queue_limit"] for v in peak])
    if method in ("cell_stratified","cell_boundary"):
        r=schedule_cells(list(actions),simulate,spec["action_budget"],method)
    else:
        r=decide(pool,list(actions),lambda w:{a:simulate(w,a) for a in actions},
                 method,[0,1],spec["world_budget"],rule)
    return dict(issue=issued,effective=effective,observed_at=start,available_at=last["available_at"],
                action=r["action"] or "baseline",state=r["state"],model_cells=r["branch_queries"],
                estimated_arrivals=rate,**({"queried_cells":r["queried_cells"]} if "queried_cells" in r else {}))
