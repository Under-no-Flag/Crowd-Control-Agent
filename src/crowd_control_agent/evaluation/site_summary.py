"""Portable results from sealed native runs, including paired and unpaired B8 checks."""
from collections import Counter
from itertools import groupby

from crowd_control_agent.provenance import read, sha, write


def archive_protocol(root, preset):
    """Validate the protocol used by a completed five-site archive."""
    from crowd_control_agent.config.experiment import identifier, seeds
    from crowd_control_agent.simulation.comparison import ADAPTERS

    spec=read(root/"config/experiments/protocols"/(identifier(preset["comparison"])+".json"))
    if len({c["id"] for c in spec["tasks"]})!=len(spec["tasks"]):
        raise ValueError("Duplicate decision history")
    seeds(spec["search_orders"]+spec["confirmation_orders"])
    for c in spec["tasks"]:
        if (c["scene"] not in ADAPTERS or len(c["features"])!=len(c["worlds"])
                or len(set(c["controls"]))!=len(c["controls"]) or not 0<c["lag"]<c["cut"]<c["check"]):
            raise ValueError("Invalid site protocol")
        for n in [c["id"],*c["controls"],*c["worlds"]]:
            identifier(n)
    return spec


def service_bounds(case, groups):
    rows=[]
    for order, subset in groupby(sorted(groups,key=lambda g:g["order"]),key=lambda g:g["order"]):
        panel=list(subset)
        for a in case["controls"][1:]:
            base=[g["native"][case["controls"][0]]["cost"] for g in panel]
            candidate=[g["native"][a]["cost"] for g in panel]
            delta=[x-y for x,y in zip(candidate,base,strict=True)]
            paired=max(delta)
            interval=max(candidate)-min(base)
            assert paired<=interval
            rows.append(dict(order=order,action=a,paired=paired,unpaired=interval,
                             extra_service_rejection=paired<=0<interval,
                             both_gains_and_losses=min(delta)<0<max(delta)))
    return rows


def export(workspace, storage, spec, destination):
    results=read(storage/"scores.json")
    decisions=read(storage/"decisions.json")
    if sha(storage/"decisions.json")!=results["decisions_sha256"]:
        raise ValueError("Decision identity changed")
    methods=decisions["decisions"]
    sites={}
    for c in spec["tasks"]:
        site=c["id"]
        panel=results["cases"][site]
        packet=read(storage/"public"/(site+".json"))
        groups=panel["groups"]
        # Counterexample discovery is counted once per distinct alternative. A
        # queried observation can falsify an action without a confidence certificate.
        discoveries=[]
        false_on_reference={a for g in groups for a,r in g["results"].items()
                            if a!=c["controls"][0] and not r["passed"]}
        for d in (d for d in methods if d["site"]==site):
            trace=read(storage/"methods"/site/f"budget{d['budget']}"/(d["method"]+".json"))
            purchased=trace["queries"]["search"]
            base_j={(r["world"],r.get("seed",r.get("replicate"))):r["J"] for r in purchased
                    if r["action"]==c["controls"][0]}
            witnessed={r["action"] for r in purchased if r["action"]!=c["controls"][0] and
                       (max(r["g"])>1e-10 or r["J"]-base_j[r["world"],r.get("seed",r.get("replicate"))]>1e-10)}
            discoveries.append(dict(budget=d["budget"],method=d["method"],
                search_witnesses=sorted(witnessed),also_fail_in_reference=sorted(witnessed & false_on_reference),
                reference_unsafe_candidates=sorted(false_on_reference),allocations=dict(Counter(
                    x["reason"] for x in trace["queries"].get("allocations",[])))))
        sites[site]={"case":c,"public":{"readings":len(packet),"nonzero":sum(r[3]>0 for r in packet),
                           "packet_sha256":sha(storage/"public"/(site+".json"))},
                     "common_heldout":panel["common_heldout"],"by_order":panel["by_order"],
                     "service_bounds":service_bounds(c,groups),"independent_groups":groups,
                     "search_counterexamples":discoveries}
    summary={"sources":{n:sha(storage/n) for n in ("native_registration.json","method_registration.json",
             "decisions.json","reference_registration.json","scores.json")},
             "summary":results["summary"],"decisions":methods,"sites":sites}
    file=destination/"2026-11-25_五场景论文B封存决策与留出结果.json"
    write(file,summary)
    return {"file":str(file),"sha256":sha(file)}
