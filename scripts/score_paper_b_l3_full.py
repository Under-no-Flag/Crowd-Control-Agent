"""Score archived factorial cells separately from post-decision reference orders."""
import argparse
from collections import Counter
from pathlib import Path
from statistics import mean

from evaluate_paper_b_l3_full import (
    A,BAND,D,F,FULL,LIMIT,OUT,PANEL,RAW,ROOT,T,W,branches,collect,load,sha,unchanged,verify,
)
from score_paper_b_branch_families import assess_worlds


def oracle(matrix):
    # The common scoring API requires its first action to have the canonical baseline name.
    names=["baseline",*A[1:]]
    x={w:dict(zip(names,[m[a] for a in A])) for w,m in matrix.items()}
    o=assess_worlds(x,"regret_compromise",names,LIMIT,BAND)
    return dict(disjoint=assess_worlds(x,"blind_cohort",names,LIMIT,BAND)["signature"],
                strict_compromise=o["signature"],all_acceptable=o["all_three_acceptable"],
                distinct_local=o["distinct_strict_local_optima"],mean_split=o["strict_mean_minimax_split"],
                common=[A[0] if a=="baseline" else a for a in o["common_acceptable"]])


def summarize(cells,pairs):
    out={}
    for name,worlds in pairs.items():
        rows=[]
        for h,m in cells.items():
            local={w:m[w] for w in worlds}
            o=oracle(local)
            # Service-only signature keeps the 2000 person-second band and excludes the density screen.
            service={w:{a:dict(v,peaks=[0,0]) for a,v in acts.items()} for w,acts in local.items()}
            rows.append(dict(history=h,**o,service_only=oracle(service)))
        out[name]=rows
    return out


def compare(cells):
    rows=load(OUT/"decisions.json")
    rules=[dict(history=r["history"],method=r["method"],budget="Q1",decision=dict(
           status="controlled_comparison",action=r["action"],menu=r["menu"])) for r in load(OUT/"q1_decisions.json")]
    groups={}
    for r in rows+rules:
        h=r["history"]
        if h not in cells:
            continue
        if "trace" in r and sha(Path(r["trace"]))!=r["digest"]:
            raise ValueError("Changed policy trace")
        d=r["decision"]
        if d.get("conditions"):
            # Both worlds share the same public information. No independent verification
            # message is supplied; the registered execution is the incumbent.
            assert d["action"] is None
        issued=d["action"]
        a=issued or A[0]
        actual={w:cells[h][w] for w in W}
        gold=set(oracle(actual)["common"])
        outcomes=[]
        for w,m in actual.items():
            delta=m[a]["total_J"]-m[A[0]]["total_J"]
            spatial=max(m[a]["peaks"])>LIMIT
            outcomes.append(dict(delta=delta,spatial=spatial,service=delta>BAND,harm=spatial or delta>BAND))
        key=r["budget"]+"/"+r["method"]
        groups.setdefault(key,[]).append(dict(h=h,issued=issued,status=d["status"],actual=a,
            false_accept=len(set(d["menu"])-gold),missed=len(gold-set(d["menu"])),
            menu=len(d["menu"]),outcomes=outcomes,calls=r.get("calls")))
    summary={}
    for key,rr in groups.items():
        obs=[v for r in rr for v in r["outcomes"]]
        new=[v for r in rr if r["issued"] not in (None,A[0]) for v in r["outcomes"]]
        direct=[v for r in rr if r["issued"] is not None for v in r["outcomes"]]
        summary[key]=dict(histories=len(rr),worlds=len(obs),issued=sum(r["issued"] is not None for r in rr),
            new_histories=len(new)//2,statuses=dict(Counter(r["status"] for r in rr)),
            new_harms=sum(v["harm"] for v in new),new_den=len(new),
            direct_harms=sum(v["harm"] for v in direct),direct_den=len(direct),
            density_exceed=sum(v["spatial"] for v in obs),service_exceed=sum(v["service"] for v in obs),
            all_harms=sum(v["harm"] for v in obs),mean_delta=mean(v["delta"] for v in obs),
            admitted_menu=sum(r["menu"] for r in rr),missed=sum(r["missed"] for r in rr),
            false_accept=sum(r["false_accept"] for r in rr),
            calls=sum(r["calls"]["total"] for r in rr if r["calls"]))
    return dict(details=groups,summary=summary)


def run(phase):
    public=load(F/"public.json")["histories"]
    cells={}
    if phase=="factorial":
        # This panel is retrospective, including the newly completed fourth corner
        # which was launched before the full decision freeze.
        prior={(r["seed"],"ready" if r["state"]=="ready" else "dwell",r["action"]):r["db_sha256"]
               for r in load(D/"cells.json")}
        prior.update({(r["seed"],"timing",r["action"]):r["alternate_database"] for r in load(T/"cells.json")})
        for packet in public:
            h=packet["seed"]
            roots=dict(ready=D/"native"/h/"ready",dwell=D/"native"/h/"remaining_dwell",
                       timing=T/"native"/h,both=Path(PANEL["native"])/h)
            mapping={(w,a,0):p/"reference"/a for w,p in roots.items() for a in A}
            data=collect(mapping,h,"factorial_"+h)
            if any(prior[h,w,a]!=v["sha256"] for (w,a,_),v in data.items() if w!="both"):
                raise ValueError("Archived branch differs from the previously scored native database")
            cells[h]={w:{a:data[w,a,0] for a in A} for w in roots}
        pairs=dict(PANEL["pairs"],joint=W)
    else:
        verify(OUT/"design_seal.json")
        verify(OUT/"decision_seal.json")
        for h in FULL["prospective_histories"]:
            mapping=branches("reference",h)
            for f in mapping.values():
                if (f/"behavior.mmdb").stat().st_mtime_ns<(OUT/"decision_seal.json").stat().st_mtime_ns:
                    raise ValueError("Reference predates decision freeze")
            data=collect(mapping,h,"reference_"+h)
            cells[h]={w:{a:data[w,a,0] for a in A} for w in W}
        pairs=dict(joint=W)
    unchanged(OUT/(phase+"_inventory.json"),cells)
    results=dict(histories=len(cells),native_branches=sum(len(m)*len(A) for m in cells.values()),
                 minimum=min(c["minimum"] for matrix in cells.values() for m in matrix.values() for c in m.values()),
                 signatures=summarize(cells,pairs),field_safety=None,
                 inventory_hash=sha(OUT/(phase+"_inventory.json")))
    unchanged(OUT/(phase+"_mechanisms.json"),results)
    if (OUT/"decision_seal.json").is_file():
        verify(OUT/"decision_seal.json")
        unchanged(OUT/(phase+"_scores.json"),dict(decision_seal=sha(OUT/"decision_seal.json"),
                  inventory=results["inventory_hash"],**compare(cells)))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("phase",choices=["factorial","reference"])
    run(parser.parse_args().phase)
