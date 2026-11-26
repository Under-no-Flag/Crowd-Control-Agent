"""Identify oracle task classes only when the acquired panel supplies a certificate."""
from crowd_control_agent.experiments.benchmark_sites import worlds
from crowd_control_agent.experiments.benchmark_history_extension import extension
from crowd_control_agent.provenance import read, write
from .benchmark import comparison


def classify(site_name, site, panel):
    base, *alternatives = site["controls"]
    count = len(worlds(site))
    cells = {(r["world"], r["control"]): r for r in panel}
    if len(cells) != len(panel) or len({r["public"] for r in panel}) > 1:
        raise ValueError("Duplicate cells or different public histories")
    passed, failed = {a: [] for a in alternatives}, {a: [] for a in alternatives}
    for (w, a), r in cells.items():
        if a == base or (w,base) not in cells:
            continue
        ok = comparison(site_name,r,cells[w,base])["passes"]
        (passed if ok else failed)[a].append(w)
    common = [a for a in alternatives if len(passed[a]) == count]
    reversal = {a:[min(passed[a]),min(failed[a])] for a in alternatives if passed[a] and failed[a]}
    complete = len(cells) == count * len(site["controls"])
    if common:
        category = "common_admissible_alternative"
    elif all(failed.values()) and reversal:
        category = "no_common_alternative_with_reversal"
    elif complete:
        # Relative station service and growth comparisons cannot by themselves establish physical overload.
        overload = (site_name == "bund_waterfront" and all(not r["spatial_pass"] for r in panel)
                    or site_name == "gorge" and all(max(r["streak"]) >= 10 for r in panel))
        category = "all_controls_overloaded" if overload else "other_no_common_alternative"
    else:
        category = "unresolved"
    return dict(category=category, verified_cells=len(cells), full_cells=count*len(site["controls"]),
                common=common, failure_witnesses={a:min(failed[a]) for a in alternatives if failed[a]},
                pass_fail_witnesses=reversal)


def diagnose(args):
    if any(getattr(args,k) is not None for k in ("config","workers","policy","assessment","initializer")):
        raise ValueError("Task classification uses acquired physical results")
    root = args.workspace.resolve()
    spec = read(root/"config/experiments/protocols/trc_sites.json")
    storage = (args.out or root/"artifacts/unified").resolve()/spec["id"]
    if read(storage/"registration.json")["protocol"] != spec:
        raise ValueError("Benchmark protocol changed")
    results = {}
    extra = extension(root,spec)
    for name, site in spec["sites"].items():
        results[name] = {}
        count = site["histories"]+(len(extra["warm_arrivals"]) if extra["site"] == name else 0)
        for h in range(1, count+1):
            folder = storage/name/f"h{h:02d}"
            panel = [read(p) for p in sorted(folder.glob("w*/*/result.json"))]
            results[name][str(h)] = classify(name,site,panel)
    write(storage/"oracle_evidence.json",results)
    return results
