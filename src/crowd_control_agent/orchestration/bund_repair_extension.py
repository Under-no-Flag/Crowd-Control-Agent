"""Append unseen histories to the independently scored repair and reopening series."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from crowd_control_agent.evaluation.bund_common import score
from crowd_control_agent.experiments.bund_common import prepare, screen
from crowd_control_agent.provenance import exclusive, freeze, read, sha


def command(args, preset):
    if (args.stage not in ("plan","evaluate","score","report") or args.workers not in (None,1) or
            any((args.config,args.initializer,args.assessment,args.policy,args.bank_dir))):
        raise ValueError("Use the registered reopening extension")
    root = args.workspace.resolve()
    storage = (args.out or root/"artifacts/unified").resolve()
    source = read(root/preset["source"])
    original = storage/source["id"]
    out = storage/preset["id"]
    before = read(root/source["reference"])
    after = read(root/preset["reference"])
    n = len(before["histories"])
    histories = after["histories"]
    reps = after["repeats"]
    orders = [first+r for _,first in histories for r in range(reps)]
    if (histories[:n]!=before["histories"] or len(histories)<=n or reps!=before["repeats"] or
            len({s for s,_ in histories})!=len(histories) or len(set(orders))!=len(orders)):
        raise ValueError("Reopening histories and independent future orders must be append-only and unique")
    if args.stage in ("evaluate","score") and read(args.reference)!=after:
        raise ValueError("Wrong extended reopening schedule")
    previous = read(original/"release.json")
    design = read(original/"design.json")
    execution = read(root/"config/experiments/protocols/trc_execution16.json")
    if (previous["design"]!=sha(original/"design.json") or design["spec"]!=source or
            sha(original/"release.json")!=execution["original_reopening_release_sha256"]):
        raise ValueError("Parent reopening experiment or native release changed")
    spec = dict(source, id=preset["id"], reference=preset["reference"], simulation_threads=16,
                retained_four_thread_histories=[source["development"][0],*[s for s,_ in histories[:n]]])
    parent = read(root/spec["parent"])
    with exclusive(out/"registration"):
        prepare(root,out,spec,parent)
        if read(out/"design.json")["models"]!=design["models"]:
            raise ValueError("Reopening extension changed physical geometry or gate clocks")
        freeze(out/"registration/extension.json",dict(parent_release=sha(original/"release.json"),
               original_histories=n,all_histories=len(histories),source=sha(Path(__file__)),config=preset))
        for relative in previous["screens"]:
            freeze(out/relative/"summary.json",read(original/relative/"summary.json"))
    dev = read(out/"development/repair/h11r0/summary.json")
    if dev["useful_common"]!=["early"]:
        raise ValueError("Development did not qualify the early reopening")
    if args.stage=="score":
        return score(args,spec)
    def evaluate(job):
        i,rep,seed,order = job
        folder = out/"independent/repair"/f"h{i:02}r{rep}"
        with exclusive(folder):
            screen(root,out,spec,parent,"repair",folder,seed,order,["early"])
    if args.stage=="evaluate":
        jobs = [(i,r,seed,first+r) for i,(seed,first) in enumerate(histories[n:],n+1) for r in range(reps)]
        with exclusive(out/"evaluate"), ThreadPoolExecutor(1) as pool:
            list(pool.map(evaluate,jobs))
    return dict(registered_histories=len(histories),orders_per_history=reps,
                completed_orders=len(list((out/"independent/repair").glob("h*r*/summary.json"))))
