"""Build, compare and export two native cultural retail street simulations."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import shutil

from paper_b_festival_streets import cells, validate
from run_paper_b_scenic_gorge import CONSOLE, ROOT, SCRIPTS, exclusive, read, run_native_job, sha, write

PRESET = ROOT/"config/paper_b_festival_streets.json"
MODELS = ROOT/"models/festival_streets"
WORKER = SCRIPTS/"paper_b_festival_streets_native_sdk.py"
SOURCES = [WORKER,SCRIPTS/"paper_b_festival_streets.py",SCRIPTS/"build_paper_b_festival_streets_sdk.py",
           SCRIPTS/"build_paper_b_scenic_gorge_sdk.py",SCRIPTS/"build_paper_b_station_sdk.py",
           SCRIPTS/"reference_camera_sdk.py",SCRIPTS/"reference_network_sdk.py"]


def folder(root,cell):
    return root.joinpath(*(str(v) for v in cell))


def native(root,cfg,key,mode,cell=None):
    stem = cfg["scenes"][key]["stem"]
    model = root/key/(stem+".mm")
    out = folder(root,cell) if cell else model.parent
    job = dict(mode=mode,scene=key,folder=str(out),model=str(model),scripts=str(SCRIPTS),config=cfg)
    if cell:
        _,job["seed"],job["arrival"],job["control"] = cell
    files = {"build":[stem+".mm"],"run":[stem+".mmdb","playback.mm","frames.csv","visitors.csv","population.csv"],
             "audit":["archive_counts.csv","shop_checks.csv"],"capture":["overview.png","detail.png"]}
    return run_native_job(out,job,files[mode],WORKER,"FESTIVAL_STREET_JOB")


def panel_cells(cfg,programme=None):
    for cell in cells(cfg):
        if programme is None or (cell[0],cell[2])==(programme["scene"],programme["arrival"]):
            yield cell


def prepare(root,cfg,programme=None):
    models = {}
    selected = [programme["scene"]] if programme else cfg["scenes"]
    for key in selected:
        directory = root/key
        directory.mkdir(exist_ok=True)
        model = directory/(key+".mm")
        if not model.is_file():
            if (programme or cfg==read(PRESET)) and (MODELS/model.name).is_file():
                shutil.copyfile(MODELS/model.name,model)
            else:
                native(root,cfg,key,"build")
        models[key] = sha(model)
    reg = dict(effective_config=cfg,models_sha256=models,native_sources={f.name:sha(f) for f in SOURCES},
               console_sha256=sha(CONSOLE),design="same per-person inputs and native seed within each operating comparison")
    if programme:
        reg["programme"] = programme
    path = root/"registration.json"
    if path.exists() and read(path)!=reg:
        raise ValueError("The registered street model, controls or native implementation differs. Use a new run directory.")
    if not path.is_file():
        write(path,reg)


def capture_panel(root,cfg,programme=None):
    shot = cfg["screens"]
    for key,s in cfg["scenes"].items():
        if programme and key!=programme["scene"]:
            continue
        for control in s["controls"]:
            cell = key,shot["seed"],shot["arrival"],control
            native(root,cfg,key,"capture",cell)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("stage",choices=["build","run","score","capture","all","export"])
    cli.add_argument("--out",type=Path,required=True)
    cli.add_argument("--preset",type=Path,default=PRESET)
    cli.add_argument("--programme",type=Path,help="Named attendance variant of the shipped street model")
    cli.add_argument("--workers",type=int,default=4)
    args = cli.parse_args()
    cfg = read(args.preset)
    programme = read(args.programme) if args.programme else None
    if programme:
        import re
        keys = {"id","base_id","scene","arrival","visitors_per_group_per_hall"}
        if (cfg!=read(PRESET) or set(programme)!=keys or not re.fullmatch(r"[a-z0-9_]+",programme["id"])
                or programme["base_id"]!=cfg["id"] or programme["scene"]!="quays" or programme["arrival"]!="grouped"
                or type(programme["visitors_per_group_per_hall"]) is not int or programme["visitors_per_group_per_hall"]<1):
            cli.error("Invalid attendance programme for the shipped quay district")
        cfg["post_per_origin"] = len(cfg["batch_starts_after_open_s"])*programme["visitors_per_group_per_hall"]
    validate(cfg)
    if args.workers<1:
        cli.error("Worker count must be positive")
    root = args.out.resolve()
    root.mkdir(parents=True,exist_ok=True)
    with exclusive(root):
        if args.stage=="build":
            if programme or (root/"registration.json").exists():
                raise ValueError("Build the base geometry in a separate unregistered directory")
            for key in cfg["scenes"]:
                native(root,cfg,key,"build")
            return
        prepare(root,cfg,programme)
        if args.stage in ("run","all"):
            def work(cell):
                native(root,cfg,cell[0],"run",cell)
                native(root,cfg,cell[0],"audit",cell)
                return cell
            with ThreadPoolExecutor(max_workers=args.workers) as pool:
                for completed in pool.map(work,panel_cells(cfg,programme)):
                    print(*completed,flush=True)
        if args.stage in ("score","all"):
            from score_paper_b_festival_streets import score
            score(root,cfg)
        if args.stage in ("capture","all"):
            capture_panel(root,cfg,programme)
        if args.stage=="export":
            from score_paper_b_festival_streets import export
            export(root,cfg)


if __name__=="__main__":
    main()
