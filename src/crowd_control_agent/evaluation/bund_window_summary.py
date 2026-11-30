"""Release complete screen outcomes, including counterexamples and baseline pressure."""
from functools import lru_cache
from itertools import product

from crowd_control_agent.experiments.bund_window import paired_result
from crowd_control_agent.provenance import digest, freeze, read, sha


def registered_orders(preset,reference):
    groups = [("original",[preset["history"]],[0]),
              ("development",range(1,len(preset["development"])+1),[0]),
              ("independent",range(1,len(reference["histories"])+1),reference["orders"])]
    for phase,histories,reps in groups:
        for h in histories:
            for rep in reps:
                yield f"{phase}/h{h:02}/r{rep}"


def status(args,preset):
    if any((args.config,args.initializer,args.policy,args.assessment,args.bank_dir)):
        raise ValueError("Report the enrolled operating windows without overrides")
    store = (args.out or args.workspace/"artifacts/unified")/preset["id"]
    result = {}
    for key in registered_orders(preset,read(args.workspace/preset["reference"])):
        folder = store/key
        path = folder/"pairs.json"
        record = read(path) if path.is_file() else {}
        result[key] = dict(complete=record.get("complete",False),
            measured_pairs={n:len(v) for n,v in record.get("pairs",{}).items()},
            common_durations=record.get("common_durations"),
            new_native_receipts=sum(1 for f in folder.glob("*/*/run_files.json") if f.is_file()))
    return result


def summarize_order(record):
    if not record["complete"]:
        raise ValueError("Window screen is still running")
    total = record["registered_worlds"]
    result = {}
    for duration,rows in record["pairs"].items():
        passed = [i for i,v in rows.items() if v["passes"]]
        failures = [i for i,v in rows.items() if not v["passes"]]
        if (not failures and set(rows)!=set(map(str,range(total)))) or (
                int(duration) in record["common_durations"]) != (not failures):
            raise ValueError("Missing common-control evidence or failure witness")
        result[duration] = dict(common=not failures,worlds_measured=len(rows),worlds_registered=total,
            worlds_passing=len(passed),failure_worlds=failures,
            passing_with_strict_service_gain=sum(rows[i]["exits_change"]>0 or rows[i]["cost_change"]<0 for i in passed),
            passing_with_baseline_spatial_failure=sum(not rows[i]["baseline_spatial_pass"] for i in passed))
    return result


def release(args,preset):
    if any((args.config,args.initializer,args.policy,args.assessment,args.bank_dir)):
        raise ValueError("Score the enrolled operating windows without overrides")
    reference = read(args.workspace/preset["reference"])
    if read(args.reference)!=reference:
        raise ValueError("Unexpected window confirmation schedule")
    store = (args.out or args.workspace/"artifacts/unified")/preset["id"]
    design = read(store/"registration/design.json")
    if design["preset"]!=preset or design["reference"]!=reference:
        raise ValueError("Window design changed")
    parent = store.parent/read(args.workspace/preset["parent_revision"])["id"]
    original = f"h{preset['history']:02}"
    old_states = read(parent/"oracle/development/bund_waterfront"/original/"r0.json")["states"]
    axes = preset["axes"]
    new_states = [dict(zip(axes,values)) for values in product(*axes.values())]

    @lru_cache(maxsize=None)
    def verified(folder,duration,threads):
        row = read(folder/"result.json")
        for mode in ("run","audit"):
            manifest = read(folder/(mode+"_files.json"))
            receipt = mode+"_receipt.json"
            if receipt not in manifest or not read(folder/receipt)["success"] or any(
                    sha(folder/k)!=v for k,v in manifest.items()):
                raise ValueError(f"Changed native {mode} output at {folder}")
            if mode=="run" and manifest["waterfront.mmdb"]!=row["database"]:
                raise ValueError(f"Scored database differs at {folder}")
        cfg = read(folder/"run_job.json")["config"]
        if cfg["control_s"]!=duration or read(folder/"run_receipt.json").get("simulation_threads",1)!=threads:
            raise ValueError(f"Incorrect operating window or native threads at {folder}")
        return row

    result = {}
    for key in registered_orders(preset,reference):
        path = store/key/"pairs.json"
        record = read(path)
        replay = key.startswith("original/")
        states = old_states if replay else new_states
        if record["registered_worlds"]!=len(states) or set(record["pairs"])!={"90",str(preset["duration_s"])}:
            raise ValueError(f"Unexpected world or action support at {path}")
        def source(i,action,duration):
            state = digest(states[int(i)])
            if replay and duration==90:
                folder = parent/"development/bund_waterfront"/original/state/"r0/t0"/action
                if (folder/"inherited.json").is_file():
                    folder = parent.parent/read(folder/"inherited.json")["source"]
            else:
                folder = store/key/state/f"{action}_{duration}"
            row = verified(folder,duration,1 if replay else 4)
            if row["parameters"]!=states[int(i)] or row["control"]!=action:
                raise ValueError(f"Scored different action or world at {folder}")
            return row
        for duration,worlds in record["pairs"].items():
            for i,pair in worlds.items():
                if paired_result(source(i,"split",int(duration)),source(i,"two_way",90))!=pair:
                    raise ValueError(f"Paired outcome differs from archived native results at {path}")
        result[key] = dict(durations=summarize_order(record),pairs_sha256=sha(path))
    output = dict(design_sha256=sha(store/"registration/design.json"),
                  native_archives_verified=verified.cache_info().currsize,
                  peak_timing=read(store/"diagnosis.json"),cases=result)
    freeze(store/"summary.json",output)
    freeze(args.workspace/"doc/record/assets/2026-11-27_TRC外滩分流时长配对核验.json",output)
    return output
