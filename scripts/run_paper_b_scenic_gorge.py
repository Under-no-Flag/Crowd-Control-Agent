"""Build, run and reopen the native scenic gorge panel. Each output directory is resumable."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from itertools import product
import json
import os
from pathlib import Path
import shutil
import subprocess

from paper_b_scenic_gorge import validate
from run_paper_b_station_receivers import INSTALL, ROOT, SCRIPTS, read, sha

PRESET = ROOT/"config/paper_b_scenic_gorge.json"
MODEL = ROOT/"models/scenic_gorge/gorge.mm"
CONSOLE = INSTALL/"MassMotionConsole.exe"
WORKER = SCRIPTS/"paper_b_scenic_gorge_native_sdk.py"
SOURCES = [WORKER, SCRIPTS/"paper_b_scenic_gorge.py", SCRIPTS/"build_paper_b_scenic_gorge_sdk.py",
           SCRIPTS/"build_paper_b_station_sdk.py", SCRIPTS/"reference_camera_sdk.py", SCRIPTS/"reference_network_sdk.py"]


def write(path, obj):
    temporary = path.with_suffix(".part")
    temporary.write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding="utf8")
    temporary.replace(path)


@contextmanager
def exclusive(root):
    import msvcrt
    with (root/"experiment.lock").open("a+b") as f:
        f.seek(0)
        msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
        yield


def native(root, cfg, folder, mode, **cell):
    job = dict(mode=mode,folder=str(folder),model=str(root/"gorge.mm"),scripts=str(SCRIPTS),config=cfg,**cell)
    products = {"build":["gorge.mm"], "run":["gorge.mmdb","playback.mm","frames.csv","visitors.csv","population.csv"],
                "audit":["archive_counts.csv"],"capture":[c["name"]+".png" for c in cfg["cameras"]]}[mode]
    return run_native_job(folder,job,products,WORKER,"GORGE_JOB")


def run_native_job(folder,job,products,worker,environment_key):
    folder.mkdir(parents=True,exist_ok=True)
    mode = job["mode"]
    jobfile = folder/(mode+"_job.json")
    receipt = folder/(mode+"_receipt.json")
    seal = folder/(mode+"_files.json")
    if seal.exists():
        expected = read(seal)
        if (set(expected)!={*products,receipt.name} or not jobfile.exists() or read(jobfile)!=job or not receipt.exists() or
                any(not (folder/k).is_file() or sha(folder/k)!=v for k,v in expected.items())):
            raise ValueError(f"Changed archived {mode} outputs in {folder}")
        return read(receipt)
    # Retain any interrupted attempts before the engine writes a new DB.
    prior = [folder/k for k in [*products,jobfile.name,receipt.name,mode+".log"] if (folder/k).exists()]
    if mode=="run":
        prior.extend(folder.glob("*.mmdb-*"))
    if prior:
        from tempfile import mkdtemp
        interrupted = Path(mkdtemp(prefix="interrupted_"+mode+"_",dir=folder))
        for p in prior:
            p.replace(interrupted/p.name)
    write(jobfile,job)
    args = [str(CONSOLE),"--project",str(INSTALL/"Examples/Journey_Simple.mm"),"--scriptfile",str(worker)]
    with (folder/(mode+".log")).open("wb") as log:
        code = subprocess.run(args,env={**os.environ,environment_key:str(jobfile)},stdout=log,stderr=subprocess.STDOUT).returncode
    result = read(receipt) if receipt.is_file() else {}
    if code or not result.get("success") or not all((folder/f).is_file() for f in products):
        raise RuntimeError(f"{mode} in {folder} ({code}) {result}")
    if mode=="audit" and result["different"]:
        raise ValueError(f"Recorded camera observations differ in {folder}")
    write(seal,{k:sha(folder/k) for k in [*products,receipt.name]})
    return result


def cells(cfg):
    return product(cfg["seeds"],cfg["arrival_patterns"],cfg["dwell_s"],cfg["controls"])


def branch(root, cell):
    return root.joinpath(*(str(v) for v in cell))


def registration(root,cfg):
    model = root/"gorge.mm"
    if not model.exists():
        default = read(PRESET)
        authored = ("duration_s","fps","seeds","post_arrivals","convoy_starts_s_after_cutoff",
                    "convoy_duration_s","cutoff_s","cameras")
        if MODEL.is_file() and all(cfg[k]==default[k] for k in authored):
            shutil.copyfile(MODEL,model)
        else:
            native(root,cfg,root,"build")
    reg = {"effective_config":cfg,"model_sha256":sha(model),"console_sha256":sha(CONSOLE),
           "native_sources":{p.name:sha(p) for p in SOURCES},
           "measurement":"end of every second, five 10 m2 bridge cells and three 20 m2 approach cells",
           "experimental_unit":"same visitor roster and motion seed across four operating modes"}
    path = root/"registration.json"
    if path.exists() and read(path)!=reg:
        raise ValueError("Registered native model, config or implementation differs")
    if not path.exists():
        write(path,reg)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("stage",choices=["build","run","score","capture","all"])
    cli.add_argument("--out",type=Path,required=True)
    cli.add_argument("--preset",type=Path,default=PRESET)
    cli.add_argument("--workers",type=int,default=4)
    args = cli.parse_args()
    cfg = read(args.preset)
    validate(cfg)
    shot = cfg["capture"]
    if (cfg["duration_s"]<300 or cfg["cutoff_s"]+cfg["post_arrivals"]>cfg["duration_s"] or
            cfg["cutoff_s"]+cfg["convoy_starts_s_after_cutoff"][-1]+cfg["convoy_duration_s"]>cfg["duration_s"]):
        cli.error("The experiment must include all scheduled arrivals and the 300-second exit measure")
    if (not cfg["seeds"] or shot["seed"] not in cfg["seeds"] or shot["arrival"] not in cfg["arrival_patterns"]
            or shot["dwell"] not in cfg["dwell_s"] or not 0<=shot["second"]<cfg["duration_s"]):
        cli.error("The capture must refer to a registered visitor panel and time")
    root = args.out.resolve()
    root.mkdir(parents=True,exist_ok=True)
    if args.workers<1:
        cli.error("--workers must be positive")
    with exclusive(root):
        if args.stage=="build":
            if (root/"registration.json").exists():
                raise ValueError("A registered experiment already occupies this directory")
            native(root,cfg,root,"build")
            return
        registration(root,cfg)
        if args.stage in ("run","all"):
            def simulate(cell):
                seed,arrival,dwell,control = cell
                inputs = dict(seed=seed,arrival=arrival,dwell=dwell,control=control)
                folder = branch(root,cell)
                native(root,cfg,folder,"run",**inputs)
                native(root,cfg,folder,"audit",**inputs)
                return cell
            with ThreadPoolExecutor(max_workers=args.workers) as pool:
                for done in pool.map(simulate,cells(cfg)):
                    print(*done,flush=True)
        if args.stage in ("score","all"):
            from score_paper_b_scenic_gorge import score
            score(root,cfg)
        if args.stage in ("capture","all"):
            shot = cfg["capture"]
            for control in ("two_way","loop"):
                cell = (shot["seed"],shot["arrival"],shot["dwell"],control)
                native(root,cfg,branch(root,cell),"capture",seed=cell[0],arrival=cell[1],dwell=cell[2],control=control)


if __name__=="__main__":
    main()
