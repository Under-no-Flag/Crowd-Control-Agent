"""Exercise a sealed participant transaction and commission the complete native benchmark."""
from argparse import Namespace
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys

from crowd_control_agent.evaluation.conditional_test import score
from crowd_control_agent.provenance import digest, freeze, read, sha
from .conditional_benchmark import command, prepare
from .conditional_queries import access
from .native_capacity import reserve_workers


def station_trial(bank):
    trial = {"trial":"qualification_station_inspection"}
    directory = bank.store/"participants"/trial["trial"]
    access(bank,"register",dict(trial,site="station",history=1,split="test",budget=12,sensor_error=0.15))
    if not (directory/"decision.json").exists():
        request = dict(trial,past_load={"precut_hall_arrivals_per_s":2},
                       state={"platform_stock":3,"pulse_duration_s":5,"west_percent":47},control="open_east",
                       delay_s=0)
        for rep in (0,1):
            response = access(bank,"query",dict(request,replicate=rep))
            if access(bank,"query",dict(request,replicate=rep))!=response:
                raise ValueError("An identical native probe was charged twice")
        report = access(bank,"inspect",trial)
        counts = {row[2]:row[3] for row in report["at_inspection"]}
        action = "open_west" if counts["west"]>counts["east"] else "open_east"
        access(bank,"submit",dict(trial,decision=action))
    decision = read(directory/"decision.json")
    result = score(bank,trial["trial"])
    if decision["native_calls"]!=2 or decision["delay_s"]!=20 or not result["world_replicates"]:
        raise ValueError("Live inspection, charging or conditional scoring failed")
    freeze(bank.store/"acceptance/station_interface.json",
           dict(charged_calls=2,delay_s=decision["delay_s"],scored_world_replicates=result["world_replicates"],
                score=digest(result),decision=digest(decision)))


def verify(bank,args,workers):
    def stage(name):
        return command(Namespace(**{**vars(args),"stage":name,
            "reference":args.reference if name=="evaluate" else None}))
    stage("qualify")
    prepare(bank)
    freeze(bank.store/"acceptance/registration.json",dict(site="station",history=1,split="test",
           calls=2,inspection_delay_s=20,method="open the busier reported exit; east on a tie",
           code=sha(Path(__file__)),test_schedule=read(bank.store/"curator/test_commitment.json")["schedule"]))
    jobs = [(n,h) for n in bank.design["sites"] for h in range(1,bank.histories("development",n)+1)]

    def run(job):
        with reserve_workers(1,1):
            if job is None:
                station_trial(bank)
                print("Held-out inspection transaction verified",file=sys.stderr,flush=True)
                return
            site,h = job
            task = bank.task("development",site,h)
            row,path = bank.branch("development",site,h,task["states"][0],bank.base["sites"][site]["controls"][0])
            freeze(bank.store/"history_index/development"/site/f"h{h:02}.json",dict(
                site=site,history=h,database=row["database"],prefix=digest(read(path/"observations.json")["0"]),
                source=path.relative_to(bank.store.parent).as_posix()))
            print(f"Verified public history {site}/h{h:02}",file=sys.stderr,flush=True)

    with ThreadPoolExecutor(workers) as pool:
        list(pool.map(run,[None,*jobs]))
    for name in ("strata-report","stratify","strata-report","evaluate"):
        stage(name)
    return stage("strata-report")
