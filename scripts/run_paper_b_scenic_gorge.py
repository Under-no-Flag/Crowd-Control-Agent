"""Build, run and reopen the native scenic gorge panel. Each output directory is resumable."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from itertools import product
from pathlib import Path
import shutil
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from crowd_control_agent.provenance import exclusive, read, sha, write
from crowd_control_agent.simulation.massmotion import CONSOLE, INSTALL, run_native_job

from paper_b_scenic_gorge import validate
from run_paper_b_station_receivers import ROOT, SCRIPTS

PRESET = ROOT/"config/paper_b_scenic_gorge.json"
MODEL = ROOT/"models/scenic_gorge/gorge.mm"
WORKER = SCRIPTS/"paper_b_scenic_gorge_native_sdk.py"
SOURCES = [WORKER, SCRIPTS/"paper_b_scenic_gorge.py", SCRIPTS/"build_paper_b_scenic_gorge_sdk.py",
           SCRIPTS/"build_paper_b_station_sdk.py", SCRIPTS/"reference_camera_sdk.py", SCRIPTS/"reference_network_sdk.py"]


def native(root, cfg, folder, mode, **cell):
    job = dict(mode=mode,folder=str(folder),model=str(root/"gorge.mm"),scripts=str(SCRIPTS),config=cfg,**cell)
    products = {"build":["gorge.mm"], "run":["gorge.mmdb","playback.mm","frames.csv","visitors.csv","population.csv"],
                "audit":["archive_counts.csv"],"capture":[c["name"]+".png" for c in cfg["cameras"]]}[mode]
    return run_native_job(folder,job,products,WORKER,"GORGE_JOB")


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
