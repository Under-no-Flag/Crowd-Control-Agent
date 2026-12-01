"""Score the timing and camera interventions separately on the same recorded pedestrians."""
from collections import Counter
from functools import lru_cache
from itertools import product
from pathlib import Path
import csv

from crowd_control_agent.analysis.benchmark_supplement import pedestrian_prefix
from crowd_control_agent.analysis.inspection_observations import attainable_supports, packet, series
from crowd_control_agent.evaluation.benchmark import comparison
from crowd_control_agent.evaluation.conditional_operations import gorge_gate
from crowd_control_agent.evaluation.conditional_test import compatible
from crowd_control_agent.experiments.gorge_arrivals import useful_pair
from crowd_control_agent.experiments.inspection_timing import branch_folder, verify_branch
from crowd_control_agent.provenance import digest, exclusive, freeze, read, sha, write


def rule_hashes(root):
    files = ["evaluation/inspection_timing", "analysis/inspection_observations", "analysis/bund_inspection_camera",
             "evaluation/benchmark", "evaluation/conditional_test", "evaluation/conditional_operations",
             "experiments/gorge_arrivals"]
    return {name:sha(root/"src/crowd_control_agent"/(name+".py")) for name in files}


@lru_cache(maxsize=64)
def plaza_load(folder):
    cut = read(folder/"run_job.json")["config"]["cutoff_s"]
    with (folder/"frames.csv").open(newline="") as stream:
        values = [int(r["plaza_gate"]) for r in csv.DictReader(stream) if int(r["second"])>cut]
    return max(values),sum(values)


def spatial(site, row, folder):
    if site == "station":
        return read(folder/"capacity.json")["passes"]
    if site == "gorge":
        return max(row["streak"]) < 10
    return row["spatial_pass"]


def consequence(site, action, base, ordinary, row, folder, criteria, start):
    pair = comparison(site,row,base)
    physical = spatial(site,row,folder)
    passed = pair["passes"] and physical
    details = {}
    gain = pair["completed_change"] > 0
    harmful = not physical or pair["completed_change"] < 0
    if site == "station":
        decision = row["deployment"]
        used = sum(n for label,n in row["crossings"].items() if label.endswith("ReserveLane"))
        if decision and (decision["ordered_at"]<start or decision["opens_at"]<decision["ordered_at"]):
            raise ValueError("Station opened before the registered deployment clock")
        active = bool(decision and used)
        cost = pair["approach_person_s_change"]
        gain |= cost < 0
        harmful |= cost > 0 or any(a>b+3 for a,b in zip(row["peak"],base["peak"],strict=True))
        details.update(ordered_at_s=decision["ordered_at"] if decision else None,
                       opened_at_s=decision["opens_at"] if decision else None, reserve_crossings=used,
                       approach_person_s_change=cost)
    elif site == "gorge":
        opts = read(folder/"run_job.json")["config"]
        restricted = action in ("loop","loop_meter")
        gate = gorge_gate(folder,start,restricted,opts["fps"],opts["duration_s"])
        switches = [s["at"] for s in read(folder/"run_receipt.json")["switches"] if s["closed"]]
        if any(t<start for t in switches):
            raise ValueError("Entrance closure preceded deployment")
        active = restricted or bool(switches)
        match = useful_pair(base,ordinary,row,folder,criteria)
        gain |= match["useful"]
        peak_before,load_before = plaza_load(ordinary)
        peak_after,load_after = plaza_load(folder)
        details.update(bridge_restriction_s=gate["starts_s"], first_entrance_closure_s=min(switches,default=None),
                       entrance_closures=len(switches),high_load_s_reduction=match["baseline"]["seconds"]-match["controlled"]["seconds"],
                       bridge_peak_reduction=match["baseline"]["peak"]-match["controlled"]["peak"],
                       plaza_peak=[peak_before,peak_after],plaza_person_s_change=load_after-load_before,
                       terminal_remaining=[base["arrived"]-base["final"],row["arrived"]-row["final"]])
    else:
        # The existing audit checks the full ramp schedule. Retain the observed restricted seconds.
        archive = folder/"archive_states.json"
        if sha(archive)!=read(folder/"audit_job.json")["archive_states_sha256"]:
            raise ValueError("Waterfront gate intervals differ from the audited native archive")
        gates = read(archive)["gates"]
        ends = read(folder/"run_receipt.json")["gate_ends"]
        restricted = {t for name,end in zip(("BC_Ramp07_1","BC_Ramp07_3"),ends,strict=True)
                      for obj,first,last,state in gates[end] if obj==name and state==0
                      for t in range(first,last+1)}
        if not restricted or min(restricted)<start:
            raise ValueError("Alternative ramp operation is absent or precedes deployment")
        active = bool(restricted)
        cost = pair["service_cost_change_person_s"]["60"]
        gain |= cost < 0
        harmful |= cost > 0
        details.update(weighted_blocked_person_s_change=cost,entrance_peaks=row["entrance_peaks"],
                       six=row["stair6"],seven=row["ramp7"],deployed_at_s=start,
                       first_restriction_s=min(restricted),ramp_restricted_s=len(restricted))
    return dict(passes=passed,spatial=physical,active=active,strict=bool(passed and active and gain),
                harmful=harmful,completed_change=pair["completed_change"],
                default_database=base["database"],action_database=row["database"],**details)


def common_actions(indices, cells, actions, field):
    return [a for a in actions if all(cells[i]["arms"][a][field] for i in indices)]


def score_packet(clean, actual, released, realized, cells, actions, err):
    mask = frozenset(i for i,p in enumerate(clean) if compatible(actual,p,err))
    groups = attainable_supports(clean,err,released)
    if realized not in mask or mask not in groups:
        raise ValueError("Actual world or observed packet outside the registered support")
    alternatives = common_actions(mask,cells,actions,"passes")
    strict = common_actions(mask,cells,actions,"strict")
    choice = next(iter(strict or alternatives),None)
    truth = cells[realized]
    alert = all(cells[i]["all_overloaded"] for i in mask)
    possible_sets = sorted({tuple(common_actions(group,cells,actions,"passes")) for group in groups})
    return dict(compatible=len(mask),common=alternatives,strict=strict,action=choice,
                realized_strict=bool(choice and truth["arms"][choice]["strict"]),
                realized_harm=bool(choice and truth["arms"][choice]["harmful"]),
                capacity_alert=alert,realized_all_overloaded=truth["all_overloaded"],
                any_packet=any(possible_sets),every_packet=all(possible_sets),support_patterns=len(groups),
                common_sets_over_attainable_packets=possible_sets)


def history(root, store, spec, base, template, split, site, h, draw, reps, clocks, design):
    controls = base["sites"][site]["controls"]
    default,*actions = controls
    cfg = spec["sites"][site]
    seed,first,wstar = draw
    cut,lag = template["cut"],template["lag"]
    original = base["sites"][site]["inspection"]
    criteria = read(root/spec["spatial_criteria"])["gorge"]["spatial"]
    measurements, baselines, issues, locations = [],[],[],[]
    for r in reps:
        for w,state in enumerate(cfg["states"]):
            loc = branch_folder(store,split,site,h,r,w,0,default)
            row = verify_branch(loc,design)
            if (row["parameters"]!=state or row["history_seed"]!=seed or row["order"]!=first+r or row["control"]!=default):
                raise ValueError("Mismatched default world or history assignment")
            baselines.append(row)
            locations.append(loc)
            issues.append(read(loc/"observations.json"))
            measurements.append(series(root,store/"camera_cache",loc,site,spec,cut+max(spec["delays_s"])-lag))
    if any(p!=issues[0] for p in issues):
        raise ValueError("A cutoff observation distinguishes the enrolled worlds or orders")
    realized = reps.index(0)*len(cfg["states"])+wstar
    cells_by_clock = {}
    reversals = []
    for delay in clocks:
        cells = []
        for i,(baseline,ordinary) in enumerate(zip(baselines,locations,strict=True)):
            ri,w = divmod(i,len(cfg["states"]))
            r = reps[ri]
            actual = {}
            for action in actions:
                loc = branch_folder(store,split,site,h,r,w,delay,action)
                row = verify_branch(loc,design)
                if row["parameters"] != baseline["parameters"] or row["control"]!=action:
                    raise ValueError("Mismatched paired alternative")
                actual[action] = consequence(site,action,baseline,ordinary,row,loc,criteria,cut+delay)
            cells.append(dict(world=w,order=r,arms=actual,all_overloaded=not spatial(site,baseline,ordinary)
                              and all(not v["spatial"] for v in actual.values())))
        if not delay:
            for rep in reps:
                indices = [i for i,cell in enumerate(cells) if cell["order"]==rep]
                if (not common_actions(indices,cells,actions,"passes") and
                    any(any(cells[i]["arms"][a]["passes"] for i in indices) for a in actions)):
                    reversals.append(rep)
        tracks = {}
        for err in spec["tracks"]:
            k = str(err)
            released = {tuple(v[:3]):v[3] for v in issues[realized][k]}
            variants = {}
            for option in spec["variants"]:
                def make(i,error):
                    return packet(measurements[i],seed,cut+delay,lag,original,cfg["upstream"],spec["window_offsets_s"],option,error)
                observed = make(realized,err)
                if any(v[-1]!=released[tuple(v[:3])] for v in observed if tuple(v[:3]) in released):
                    raise ValueError("Replayed observation differs from the already released count")
                clean = [make(i,0) for i in range(len(cells))]
                variants[option] = score_packet(clean,observed,released,realized,cells,actions,err)
                variants[option]["packet"] = observed
            original_common = set(variants["original_single"]["common"])
            for name in ("original_five","upstream_single","upstream_five"):
                if not original_common.issubset(variants[name]["common"]):
                    raise ValueError("Additional truthful counts removed a previously certified action")
            tracks[k] = variants
        fixed = {"station":"open_east", "gorge":"meter", "bund_waterfront":"split"}[site]
        cells_by_clock[str(delay)] = dict(realized_admissible=[a for a in actions if cells[realized]["arms"][a]["passes"]],
                                          cells=cells,tracks=tracks,fixed_action=fixed,
                                          fixed_outcome=cells[realized]["arms"][fixed])
    return dict(cutoff_reversal_orders=reversals,clocks=cells_by_clock)


def summarize(cases):
    summary = {}
    for h in cases:
        for delay,rows in h["clocks"].items():
            for k,variants in rows["tracks"].items():
                table = summary.setdefault(delay,{}).setdefault(k,{})
                for name,v in variants.items():
                    counts = table.setdefault(name,Counter())
                    counts["histories"] += 1
                    counts["realized_has_action"] += bool(rows["realized_admissible"])
                    counts["common"] += bool(v["common"])
                    counts["strict"] += bool(v["strict"])
                    counts["incremental_common"] += bool(v["common"]) and not variants["issue"]["common"]
                    counts["incremental_strict"] += bool(v["strict"]) and not variants["issue"]["strict"]
                    counts["gained_over_original"] += bool(v["common"]) and not variants["original_single"]["common"]
                    counts["strict_gain_over_original"] += bool(v["strict"]) and not variants["original_single"]["strict"]
                    for field in ("realized_strict","realized_harm","capacity_alert","realized_all_overloaded","any_packet","every_packet"):
                        counts[field] += int(v[field])
                    counts["false_alert"] += v["capacity_alert"] and not v["realized_all_overloaded"]
                    counts["missed_alert"] += not v["capacity_alert"] and v["realized_all_overloaded"]
    for tracks in summary.values():
        for variants in tracks.values():
            for counts in variants.values():
                counts["harm_rate_among_issued"] = counts["realized_harm"]/counts["common"] if counts["common"] else None
    return summary


def timing_changes(cases):
    result = {}
    for h in cases:
        first = h["clocks"]["0"]
        for delay,rows in h["clocks"].items():
            if delay=="0":
                continue
            tally = result.setdefault(delay,Counter())
            initial = bool(first["realized_admissible"])
            later = bool(rows["realized_admissible"])
            tally["histories"] += 1
            tally["realized_lost_all"] += initial and not later
            tally["realized_gained_option"] += later and not initial
            for before,after in zip(first["cells"],rows["cells"],strict=True):
                for a,x in before["arms"].items():
                    y = after["arms"][a]
                    tally["paired_actions"] += 1
                    tally["pass_to_fail"] += x["passes"] and not y["passes"]
                    tally["fail_to_pass"] += y["passes"] and not x["passes"]
    return result


def fixed_control(cases):
    by_clock = {}
    for h in cases:
        for delay,rows in h["clocks"].items():
            bucket = by_clock.setdefault(delay,dict(action=rows["fixed_action"],issued=0,harmful=0))
            bucket["issued"] += 1
            bucket["harmful"] += rows["fixed_outcome"]["harmful"]
    for bucket in by_clock.values():
        bucket["harm_rate_among_issued"] = bucket["harmful"]/bucket["issued"]
    return by_clock


def paired_effects(cases):
    effects = {}
    for history_row in cases:
        for delay,row in history_row["clocks"].items():
            for cell in row["cells"]:
                for action,arm in cell["arms"].items():
                    group = effects.setdefault(delay,{}).setdefault(action,{
                        "pairs":0,"active":0,"joint_pass":0,"active_strict":0,"ranges":{}})
                    group["pairs"] += 1
                    group["active"] += arm["active"]
                    group["joint_pass"] += arm["passes"]
                    group["active_strict"] += arm["strict"]
                    metrics = {k:v for k,v in arm.items() if type(v) in (int,float)}
                    if "plaza_peak" in arm:
                        metrics["plaza_peak_change"] = arm["plaza_peak"][1]-arm["plaza_peak"][0]
                        metrics["terminal_remaining_usual"],metrics["terminal_remaining_action"] = arm["terminal_remaining"]
                    if "entrance_peaks" in arm:
                        metrics["max_entrance_queue"] = max(arm["entrance_peaks"].values(),default=0)
                    for key,value in metrics.items():
                        lo,hi = group["ranges"].get(key,[value,value])
                        group["ranges"][key] = [min(lo,value),max(hi,value)]
    return effects


def fixed_side_menu(cases):
    """Secondary station contrast under a fixed-side operating rule at the primary clocks."""
    sides = {"open_east","open_west"}
    tables = {}
    reversals = 0
    for h in cases:
        cutoff = h["clocks"]["0"]["cells"]
        per_order = [[c for c in cutoff if c["order"]==r] for r in {c["order"] for c in cutoff}]
        reversal = any(not any(all(c["arms"][a]["passes"] for c in group) for a in sides)
                       and any(c["arms"][a]["passes"] for c in group for a in sides) for group in per_order)
        reversals += reversal
        for delay,row in h["clocks"].items():
            for track,variants in row["tracks"].items():
                table = tables.setdefault(delay,{}).setdefault(track,{})
                for name,v in variants.items():
                    counts = table.setdefault(name,Counter())
                    solved = bool(sides.intersection(v["common"]))
                    patterns = [bool(sides.intersection(p)) for p in v["common_sets_over_attainable_packets"]]
                    counts["histories"] += 1
                    counts["common"] += solved
                    counts["strict"] += bool(sides.intersection(v["strict"]))
                    counts["solved_reversals"] += reversal and solved
                    counts["any_packet"] += any(patterns)
                    counts["every_packet"] += all(patterns)
                    counts["gained_over_original"] += solved and not sides.intersection(variants["original_single"]["common"])
    return dict(controls=sorted(sides),reversal_histories=reversals,clocks=tables)


def score_split(root,store,spec,base,templates,split,draws,design):
    completion = read(store/split/"acquired.json")
    if completion["registration"] != design:
        raise ValueError("Native acquisition belongs to another design")
    results = {}
    for site,items in draws[split].items():
        cases = [history(root,store,spec,base,templates[site],split,site,h,draw,completion["orders"],
                         completion["clocks"][site],design) for h,draw in enumerate(items,1)]
        rev = [c for c in cases if c["cutoff_reversal_orders"]]
        results[site] = dict(histories=len(cases),reversal_histories=len(rev),all=summarize(cases),
                             reversals=summarize(rev),timing=timing_changes(cases),fixed_control=fixed_control(cases),
                             paired_effects=paired_effects(cases))
        if site=="station":
            results[site]["fixed_side_menu"] = fixed_side_menu(cases)
        freeze(store/split/(site+"_cases.json"),cases)
    payload = dict(design=design,rules=rule_hashes(root),native=completion,sites=results)
    freeze(store/split/"score.json",payload)
    return payload


def choose(spec, development):
    clocks = {}
    for site,results in development["sites"].items():
        def rank(delay):
            v = results["all"][str(delay)]["0.15"][spec["selected_variant"]]
            return (v["incremental_strict"],v["incremental_common"],v["strict"],v["common"],-delay)
        clocks[site] = max(spec["delays_s"],key=rank)
    return clocks


def selected_clocks(root,store,spec,design):
    selection = read(store/"qualification/selection.json")
    development = read(store/"development/score.json")
    if (selection["registration"]!=design or selection["rules"]!=rule_hashes(root)
            or selection["development"]!=sha(store/"development/score.json") or selection["clocks"]!=choose(spec,development)):
        raise ValueError("Development timing selection or independent scoring rules changed")
    return {site:sorted({0,20,delay}) for site,delay in selection["clocks"].items()}


def evaluate(args,store,spec,base,templates,draws,design):
    root = args.workspace.resolve()
    if args.stage=="diagnose":
        from .inspection_replay import diagnose
        return diagnose(root,store,spec,base,templates)
    if args.stage=="qualify":
        with exclusive(store/"qualification"):
            dev = score_split(root,store,spec,base,templates,"development",draws,design)
            decision = dict(registration=design,development=sha(store/"development/score.json"),
                            rules=rule_hashes(root),clocks=choose(spec,dev))
            freeze(store/"qualification/selection.json",decision)
            return decision
    if args.stage=="verify":
        clocks = selected_clocks(root,store,spec,design)
        checked = 0
        counts = {}
        native_index = {}
        for split in ("development","test"):
            acquired = read(store/split/"acquired.json")
            counts[split] = Counter()
            for site,rows in draws[split].items():
                controls = base["sites"][site]["controls"]
                dbname = "waterfront" if site=="bund_waterfront" else site
                groups = product(range(1,len(rows)+1), acquired["orders"],
                                 range(len(spec["sites"][site]["states"])), acquired["clocks"][site])
                for h,r,w,delay in groups:
                    ordinary = branch_folder(store,split,site,h,r,w,0,controls[0])
                    stop = templates[site]["cut"]+delay
                    expected = pedestrian_prefix(ordinary,dbname,stop)
                    for action in controls if delay==0 else controls[1:]:
                        loc = branch_folder(store,split,site,h,r,w,delay,action)
                        verify_branch(loc,design,full=True)
                        log, = loc.glob("*RunLog.txt")
                        if "maximum of 16 thread" not in log.read_text(errors="replace"):
                            raise ValueError(f"Missing native engine thread attestation at {loc}")
                        if read(loc/"seal.json")["prefix"]!=expected or pedestrian_prefix(loc,dbname,stop)!=expected:
                            raise ValueError(f"Different ordinary and controlled native frames before deployment at {loc}")
                        native_index[loc.relative_to(store).as_posix()] = sha(loc/"seal.json")
                        checked += 1
                        counts[split][site] += 1
            if acquired["registration"]!=design or split=="test" and acquired["clocks"]!=clocks:
                raise ValueError("Inconsistent acquisition seal")
        receipt = dict(registration=design,selection=sha(store/"qualification/selection.json"),native_branches=checked,
                       branches_by_split_site=counts,log_thread_limit=16,branch_index_digest=digest(native_index))
        if checked != sum(read(store/s/"acquired.json")["branches"] for s in ("development","test")):
            raise ValueError("Native branch count differs from completed acquisition")
        with exclusive(store/"verification"):
            freeze(store/"verification/native_index.json",native_index)
            freeze(store/"verification/receipt.json",receipt)
        return receipt
    if args.stage in ("report","strata-report"):
        selected_clocks(root,store,spec,design)
        with exclusive(store/"publication"):
            test = score_split(root,store,spec,base,templates,"test",draws,design)
            dev = read(store/"development/score.json")
            old = read(store/"retrospective/cases.json")
            release = dict(id=spec["id"], design=design, clocks=choose(spec,dev), development=dev["sites"],test=test["sites"],
                           dev_score=sha(store/"development/score.json"),test_score=sha(store/"test/score.json"),
                           selection=sha(store/"qualification/selection.json"),verification=read(store/"verification/receipt.json"),
                           original_17=dict(source=old["source"],counts=old["counts"],receipt=sha(store/"retrospective/cases.json")))
            if args.stage=="strata-report":
                from crowd_control_agent.orchestration.inspection_field import publish
                release["public_input"] = publish(root,store,spec,base,templates,draws,read(store/"qualification/selection.json"))
                freeze(store/"publication/release.json",release)
                write(root/spec["record"],release)
            return dict(clocks=release["clocks"],test={s:x["reversal_histories"] for s,x in test["sites"].items()},
                        record=spec["record"] if args.stage=="strata-report" else None)
    raise ValueError("Use plan, register, run, diagnose, qualify, evaluate, verify or strata-report")
