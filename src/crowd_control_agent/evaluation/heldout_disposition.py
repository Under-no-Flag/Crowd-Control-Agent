"""Complete the registered strata and account explicitly for undefined native histories."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from crowd_control_agent.evaluation.bund_dwell_support import enrollment
from crowd_control_agent.experiments.benchmark_revision import RevisedBenchmark
from crowd_control_agent.experiments.benchmark_threads import thread_count
from crowd_control_agent.orchestration.conditional_benchmark import classify, prepare
from crowd_control_agent.orchestration.native_capacity import queued_worker
from crowd_control_agent.provenance import exclusive, freeze, read, sha, write


def disposition(bank, site, h):
    directory = bank.store/"oracle/test"/site/f"h{h:02}"
    orders = {}
    for rep in bank.test["replicates"]:
        path = directory/f"r{rep}.json"
        if path.is_file():
            row = read(path)
            if (row["site"],row["split"],row["history"],row["replicate"]) != (site,"test",h,rep):
                raise ValueError(f"Mismatched score at {path}")
            orders[str(rep)] = dict(category=row["category"],cells=row["measured_cells"],sha256=sha(path))
    if len(orders)==len(bank.test["replicates"]) and all(r["category"]!="unresolved" for r in orders.values()):
        return dict(status="classified",orders=orders)
    err = bank.store/"attempt_errors/test"/site/f"h{h:02}.json"
    if site=="bund_waterfront" and err.is_file() and "Age outside the support of an ongoing visit" in read(err)["error"]:
        evidence = enrollment(bank,h)
        receipt = read(bank.store/evidence["source"]/"run_receipt.json")
        if receipt.get("success") is False and evidence["excluded"]:
            return dict(status="undefined_original_support",orders=orders,cut=evidence["cut"],
                        eligible=evidence["eligible"],excluded=evidence["excluded"],files=evidence["files"])
    return dict(status="pending",orders=orders)


def command(args,preset):
    if args.stage not in ("report","evaluate") or args.workers not in (None,1,2) or any((
            args.config,args.assessment,args.initializer,args.policy,args.bank_dir)):
        raise ValueError("Use evaluate or report with up to two workers for the complete held-out disposition")
    revision = read(args.workspace/preset["revision"])
    bank = RevisedBenchmark(args.workspace,args.out,revision)
    if args.stage=="evaluate" and read(args.reference)!=bank.test:
        raise ValueError("Unexpected independent schedule")
    prepare(bank)
    output = bank.store/"disposition"
    cases = [(s,h) for h in range(1,bank.test["histories_per_site"]+1) for s in bank.design["sites"]]
    with exclusive(output):
        rows = {f"{s}/h{h:02}":disposition(bank,s,h) for s,h in cases}
        def save():
            result = dict(schedule=read(bank.store/"curator/test_commitment.json")["schedule"],
                          scorer=sha(Path(__file__)),registered=len(cases),counts=dict(Counter(
                              r["status"] for r in rows.values())),histories=rows)
            write(output/"progress.json",result)
            return result
        result = save()
        if args.stage=="evaluate":
            def finish(s,h):
                key = f"{s}/h{h:02}"
                threads = thread_count(bank.thread_policy,bank.design["id"],"test",s,h)
                with queued_worker(threads):
                    try:
                        for rep in bank.test["replicates"]:
                            classify(bank,"test",s,h,rep)
                    except RuntimeError as exc:
                        if s!="bund_waterfront" or "Age outside the support of an ongoing visit" not in str(exc):
                            raise
                        write(bank.store/"attempt_errors/test"/s/f"h{h:02}.json",dict(stage="evaluate",error=str(exc)))
                row = disposition(bank,s,h)
                if row["status"]=="pending":
                    raise ValueError(f"Missing native evidence for {key}")
                return key,row
            pending = [(s,h) for s,h in cases if rows[f"{s}/h{h:02}"]["status"]=="pending"]
            with ThreadPoolExecutor(max_workers=args.workers or 1) as pool:
                futures = [pool.submit(finish,s,h) for s,h in pending]
                for future in as_completed(futures):
                    key,row = future.result()
                    rows[key] = row
                    result = save()
            freeze(output/"final.json",result)
        return {k:v for k,v in result.items() if k!="histories"}
