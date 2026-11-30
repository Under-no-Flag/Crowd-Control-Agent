"""Curator-only conditional solvability on the originally registered reversal histories."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from crowd_control_agent.evaluation.benchmark import comparison
from crowd_control_agent.evaluation.conditional_operations import prefix
from crowd_control_agent.evaluation.conditional_test import compatible
from crowd_control_agent.experiments import bund_inspection_clock
from crowd_control_agent.experiments.bund_common import frame_prefix
from crowd_control_agent.experiments.benchmark_revision import RevisedBenchmark
from crowd_control_agent.experiments.benchmark_threads import thread_count
from crowd_control_agent.orchestration.conditional_benchmark import prepare
from crowd_control_agent.orchestration.conditional_queries import public_draw
from crowd_control_agent.orchestration.native_capacity import queued_worker
from crowd_control_agent.provenance import digest, exclusive, freeze, read, sha


REVERSAL = "no_common_alternative_with_reversal"


def inspect_case(bank, site, h, out):
    task = bank.task("test", site, h)
    usual, *actions = bank.base["sites"][site]["controls"]
    tracks = [str(e) for e in bank.base["relative_sensor_errors"]]
    delay = bank.design["delay_s"]
    cut = bank.templates[site]["cut"]
    states = task["states"]
    realized = public_draw(bank, {"split":"test", "site":site, "history":h})
    selected = states.index(realized)
    base_row, anchor = bank.branch("test", site, h, realized, usual, 0)
    ordering_store=getattr(bank,"ordering_store",bank.store)
    original=read(ordering_store/"oracle/test"/site/f"h{h:02}/r0.json")
    if original.get("clean_prefix") and digest(read(anchor/"observations.json")["0"])!=original["clean_prefix"]:
        raise ValueError("Reference execution does not reproduce the registered observation at issue")
    packets = read(anchor/"inspection.json")
    if any(not rows or any(observed > available or available != cut+delay
                           for observed,available,_,_ in rows) for rows in packets.values()):
        raise ValueError("Inspection packet is empty or belongs to another clock")
    # Test a single deployable action across both future orders. A negative certificate
    # only needs one compatible failure for each action. A positive exhausts the support.
    survivors = {track:list(actions) for track in tracks}
    evidence, seen = [], []
    worlds = [(w,r) for r in bank.test["replicates"] for w in range(len(states))]
    cutoff_cells = {(w,r) for r in bank.test["replicates"] for w,a in
                    read(ordering_store/"oracle/test"/site/f"h{h:02}"/f"r{r}.json")["acquired"] if a==usual}
    def priority(cell):
        w,rep = cell
        return (cell!=(selected,0), cell not in cutoff_cells, w not in (0,len(states)-1), w, rep)
    for w,rep in sorted(worlds, key=priority):
        b, ref = bank.branch("test",site,h,states[w],usual,rep)
        if b["public"] != base_row["public"]:
            raise ValueError("Realized and candidate histories differ at issue")
        clean = read(ref/"inspection.json")["0"]
        matched = [k for k in tracks if compatible(packets[k], clean, float(k))]
        seen.append(dict(world=w, order=rep, clean=clean, compatible=matched, database=b["database"]))
        for action in actions:
            testing = [k for k in matched if action in survivors[k]]
            if not testing:
                continue
            if site=="bund_waterfront":
                row,folder=bund_inspection_clock.delayed_branch(bank,out,site,h,states[w],action,rep)
                if frame_prefix(folder,cut+delay)!=frame_prefix(ref,cut+delay):
                    raise ValueError(f"Waterfront pedestrian positions changed before deployment at {folder}")
            else:
                row, folder = bank.branch("test",site,h,states[w],action,rep,delay)
            if (prefix(folder,site,cut+delay) != prefix(ref,site,cut+delay) or
                    read(folder/"inspection.json") != read(ref/"inspection.json")):
                raise ValueError(f"Delayed action changed the inspection at {folder}")
            physical = (read(folder/"capacity.json")["passes"] if site=="station" else
                        max(row["streak"])<10 if site=="gorge" else row["spatial_pass"])
            pair = comparison(site,row,b)
            passed = physical and pair["passes"]
            evidence.append(dict(world=w,order=rep,action=action,tracks=testing,passes=passed,
                                 physical=physical,comparison=pair,database=row["database"]))
            if not passed:
                for k in testing:
                    survivors[k].remove(action)
        if not any(survivors.values()):
            break
    return dict(site=site,history=h,realized_world=selected,realized_order=0,source=base_row["database"],
                at_inspection=packets,decision_s=cut+delay,common=survivors,world_orders=len(worlds),
                examined=seen,exhaustive=len(seen)==len(worlds),paired_evidence=evidence)


def command(args, spec):
    if (args.stage not in ("plan","evaluate","report") or args.workers not in (None,1) or
            any((args.config,args.policy,args.initializer,args.assessment,args.bank_dir))):
        raise ValueError("Select the complete pre-baseline inspection diagnostic")
    root = args.workspace.resolve()
    bank = RevisedBenchmark(root,args.out,read(root/spec["revision"]))
    if args.stage=="evaluate" and read(args.reference)!=bank.test:
        raise ValueError("Wrong held-out manifest")
    from crowd_control_agent.experiments.serial_benchmark import SerialBenchmark, frozen_source
    profile=frozen_source(bank)
    source=bank
    bank=SerialBenchmark(source,spec["serial_execution"])
    prepare(bank)
    if spec["delay_s"] != bank.design["delay_s"]:
        raise ValueError("Use the registered inspection clock")
    out = source.store/spec["id"]
    models=bund_inspection_clock.build_models(bank.store/"models/0/both.mm",
               bank.store/f"models/{spec['delay_s']}/split.mm",out/"models")
    final = source.store/"disposition/final.json"
    dispositions = read(final)
    if dispositions["schedule"]!=sha(bank.store/"curator/test_schedule.json"):
        raise ValueError("Wrong parent history assignment")
    cases = {}
    for case, d in dispositions["histories"].items():
        if d["status"]=="classified":
            site, history = case.split("/")
            for order,record in d["orders"].items():
                f = source.store/"oracle/test"/case/("r"+order+".json")
                if sha(f)!=record["sha256"] or read(f)["category"]!=record["category"]:
                    raise ValueError(f"Changed cutoff certificate at {f}")
            orders = [int(r) for r,row in d["orders"].items() if row["category"]==REVERSAL]
            if orders:
                cases[case] = orders
        elif d["status"]!="undefined_original_support":
            raise ValueError("Conditioning cohort has unfinished cutoff histories")
    prior=source.store/profile["original_inspection"]
    prior_design=sha(prior/"registration/design.json")
    prior_cases=read(prior/"registration/design.json")["cases"]
    if prior_cases!=cases:
        raise ValueError("Reboot changed the inspection cohort")
    with exclusive(out/"registration"):
        freeze(out/"registration/native_roots.json",dict(serial=bank.store.name,prior=prior.name))
        freeze(out/"registration/design.json",dict(preset=spec,disposition=sha(final),cases=cases,
               schedule=dispositions["schedule"],implementation=sha(Path(__file__)),
               prior_inspection=prior_design,native_design=sha(bank.store/"design/registration.json"),
               rules=sha(bank.store/"evaluation_design/v2/registration.json"),models=models,
               gate_adapter=sha(Path(bund_inspection_clock.__file__))))
    def finish(case):
        site,history = case.split("/")
        h = int(history[1:])
        dest = out/case
        with exclusive(dest):
            if not (dest/"seal.json").exists():
                old=prior/case
                if (old/"seal.json").exists():
                    if read(old/"seal.json")!={"result":sha(old/"result.json"),"design":prior_design}:
                        raise ValueError("Changed pre-reboot completed inspection")
                    row=read(old/"result.json")
                    freeze(dest/"inherited.json",{"source":prior.name,"seal":sha(old/"seal.json")})
                else:
                    with queued_worker(16):
                        row=inspect_case(bank,site,h,out)
                freeze(dest/"result.json",row)
                freeze(dest/"seal.json",{"result":sha(dest/"result.json"),"design":sha(out/"registration/design.json")})
    if args.stage=="evaluate":
        with exclusive(out/"evaluation"), ThreadPoolExecutor(1) as pool:
            list(pool.map(finish,sorted(cases,key=lambda case:(not (prior/case/"seal.json").exists(),
                          case.startswith("bund_waterfront"),case))))
    details = {}
    for case,orders in cases.items():
        dest=out/case
        if (dest/"seal.json").exists():
            seal=read(dest/"seal.json")
            if seal!={"result":sha(dest/"result.json"),"design":sha(out/"registration/design.json")}:
                raise ValueError("Inspection outcome or registration changed")
            row=read(dest/"result.json")
            details[case]=dict(reversal_orders=orders,common=row["common"],receipt=seal["result"],
                               examined=len(row["examined"]),world_orders=row["world_orders"])
    result=dict(registered=len(cases),completed=len(details),cases=details,
                selection="reversal at cutoff in either registered future order; union of distinct histories",
                open_control_order=0, recommendation="one alternative valid for every compatible world and order")
    if args.stage=="evaluate":
        if len(details)!=len(cases):
            raise ValueError("Incomplete inspection cohort")
        freeze(out/"final.json",result)
    return result
