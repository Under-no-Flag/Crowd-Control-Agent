"""Run one MassMotionConsole job and verify its durable receipt before reuse."""
import os
from pathlib import Path
import subprocess

from crowd_control_agent.provenance import digest, read, sha, write
from crowd_control_agent.orchestration.native_capacity import MAX_WORKERS, THREADS, launch_console

INSTALL = Path(os.environ.get("MASSMOTION_HOME", "C:/Program Files/Oasys/MassMotion 11.0"))
CONSOLE = INSTALL / "MassMotionConsole.exe"
CONFIGURED_WORKERS = {"BUND_WATERFRONT_JOB", "STATION_JOB", "GORGE_JOB", "FESTIVAL_STREET_JOB"}


def run_native_job(folder,job,products,worker,environment_key,before_launch=None):
    folder.mkdir(parents=True,exist_ok=True)
    mode = job["mode"]
    jobfile = folder/(mode+"_job.json")
    receipt = folder/(mode+"_receipt.json")
    seal = folder/(mode+"_files.json")
    if seal.exists():
        expected = read(seal)
        archived = read(jobfile) if jobfile.is_file() else None
        if (mode=="run" and environment_key in CONFIGURED_WORKERS and
                archived and "simulation_threads" not in job["config"] and
                "simulation_threads" in archived["config"]):
            job={**job,"config":{**job["config"],"simulation_threads":archived["config"]["simulation_threads"]}}
        if (set(expected)!={*products,receipt.name} or digest(archived)!=digest(job) or not receipt.exists() or
                any(not (folder/k).is_file() or sha(folder/k)!=v for k,v in expected.items())):
            raise ValueError(f"Changed archived {mode} outputs in {folder}")
        return read(receipt)
    if mode=="run" and environment_key in CONFIGURED_WORKERS:
        if job["config"].get("simulation_threads", THREADS) != THREADS:
            raise ValueError(f"A new native branch needs a registered {THREADS}-thread history")
        job={**job,"config":{**job["config"],"simulation_threads":THREADS}}
    if mode in {"run", "gate0", "gate1"} and job.get("simulation_threads", THREADS) != THREADS:
        raise ValueError(f"A new native branch needs a registered {THREADS}-thread history")
    # Retain any interrupted attempts before the engine writes a new DB.
    process_record = folder / (mode+"_process.json")
    prior = [folder/k for k in [*products,jobfile.name,receipt.name,mode+".log",process_record.name] if (folder/k).exists()]
    if mode in {"run", "gate0", "gate1"}:
        prior.extend(folder.glob("*.mmdb-*"))
    if prior:
        from tempfile import mkdtemp
        interrupted = Path(mkdtemp(prefix="interrupted_"+mode+"_",dir=folder))
        for p in prior:
            p.replace(interrupted/p.name)
    write(jobfile,job)
    args = [str(CONSOLE),"--project",str(INSTALL/"Examples/Journey_Simple.mm"),"--scriptfile",str(worker),
            "--threads",str(THREADS)]
    with (folder/(mode+".log")).open("wb") as log:
        code = launch_console(args, env={**os.environ,environment_key:str(jobfile)},
                              stdout=log, stderr=subprocess.STDOUT, before_launch=before_launch,
                              on_exit=lambda record: write(process_record, {**record, "threads": THREADS,
                                                                            "host_slot_limit": MAX_WORKERS}))
    result = read(receipt) if receipt.is_file() else {}
    if code or not result.get("success") or not all((folder/f).is_file() for f in products):
        raise RuntimeError(f"{mode} in {folder} ({code}) {result}")
    if mode in {"run", "gate0", "gate1"} and result.get("simulation_threads", THREADS) != THREADS:
        raise ValueError(f"The native process in {folder} did not use {THREADS} threads")
    if mode=="audit" and result["different"]:
        raise ValueError(f"Recorded camera observations differ in {folder}")
    write(seal,{k:sha(folder/k) for k in [*products,receipt.name]})
    return result
