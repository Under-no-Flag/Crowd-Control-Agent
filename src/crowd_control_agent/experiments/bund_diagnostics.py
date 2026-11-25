"""Development-only isolation checks for the waterfront model and archived scoring."""
from concurrent.futures import ThreadPoolExecutor
import csv

from crowd_control_agent.analysis.bund_legacy import legacy_scores
from crowd_control_agent.provenance import exclusive, freeze, sha
from crowd_control_agent.simulation.bund import archive_states
from crowd_control_agent.simulation.massmotion import run_native_job


def diagnose(workflow):
    if workflow.task.scene != "bund_waterfront":
        raise ValueError("The registered mechanism checks use the Bund scene")
    runner = workflow.runner
    root = workflow.root/"mechanism_checks"
    base = runner.cfg
    checks = {}
    for duration in (12,42):
        cfg = dict(base, view_durations_s={"ordinary":[duration,duration],"long":[duration,duration]})
        visit = {"at":0,"origin":"upper","floor":"MainPlatform","xyz":[75,3.108,249],
                 "view":"BC_P_246","final":"BC_P_250","duration_u":0.5,"residual_u":0.5}
        checks["free_view_"+str(duration)] = (cfg, "two_way", {"visitors":[visit]})
    for control in ("two_way","closed"):
        checks["native_"+control] = (base,control,{})
        checks["assigned_"+control] = (base,control,{"routing_comparison":"departure_assignment"})
    checks["boundary_pressure"] = (dict(base,arrival_slots_per_s=32),"two_way",{})
    def execute(name):
        cfg, control, additions = checks[name]
        directory = root/name
        job = dict(src=str(runner.root/"src"), model=str(runner.root/cfg["model"]),
                   layout=str(runner.root/cfg["layout"]), config=cfg, world="balanced_ordinary",
                   control=control, seed=25112602, **additions)
        run_native_job(directory, dict(job,mode="run"), runner.products["run"], runner.worker, "BUND_WATERFRONT_JOB")
        freeze(directory/"archive_states.json", archive_states(directory))
        audited = run_native_job(directory, dict(job,mode="audit",run_files_sha256=sha(directory/"run_files.json"),
                                 archive_states_sha256=sha(directory/"archive_states.json")),
                                 runner.products["audit"], runner.worker, "BUND_WATERFRONT_JOB")
        with (directory/"archive_counts.csv").open(newline="") as f:
            rows = list(csv.DictReader(f))
        return name, dict(audited, whole_run_view_person_s=sum(int(r["viewing"]) for r in rows),
                          whole_run_blocked_person_s=sum(int(r["blocked"]) for r in rows),
                          peak_population=max(int(r["live"]) for r in rows))
    with exclusive(root):
        freeze(root/"registration.json",{"checks":checks,"engine":runner.identity(),
                                         "sources":workflow.registration()["sources"]})
        freeze(root/"legacy_rescore.json",legacy_scores(runner.root))
        with ThreadPoolExecutor(workflow.exp.workers) as pool:
            results = dict(pool.map(execute, checks))
        a,b = [results["free_view_"+str(t)] for t in (12,42)]
        if (b["whole_run_view_person_s"]-a["whole_run_view_person_s"] != 30 or
                a["whole_run_blocked_person_s"] or b["whole_run_blocked_person_s"] or a["exits"] != 1 or b["exits"] != 1):
            raise ValueError("Isolated sightseeing changed entrance waiting or completion")
        histories = {results[k]["history_sha256"] for k in checks if k.startswith(("native_","assigned_"))}
        if len(histories) != 1:
            raise ValueError("Routing comparison changed the pre-control history")
        freeze(root/"results.json",results)
        return {"checked":list(results), "path":str(root/"results.json")}
