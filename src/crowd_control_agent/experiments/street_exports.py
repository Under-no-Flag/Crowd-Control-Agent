"""Historical score and export commands for the original 45 street branches."""
from collections import defaultdict
import csv
import shutil
import sqlite3
from zipfile import ZipFile, ZIP_DEFLATED

from .street_panel import ROOT, folder, panel_cells, read, sha, write
from crowd_control_agent.analysis.streets import (
    camera_metrics, expected_path, gate_audit, native_metrics, score_archive, shop_intervals,
)


def score_branch(root, cfg, cell):
    return score_archive(folder(root, cell), cfg, cell)


def score(root,cfg):
    programme = read(root/"registration.json").get("programme")
    rows = [score_branch(root,cfg,cell) for cell in panel_cells(cfg,programme)]
    histories,rosters = defaultdict(set),defaultdict(set)
    for r in rows:
        histories[r["scene"],r["seed"]].add(r["public_sha256"])
        rosters[r["scene"],r["seed"],r["arrival"]].add(r["demand_sha256"])
    if any(len(v)!=1 for v in [*histories.values(),*rosters.values()]):
        raise ValueError("Decision histories or paired demand rosters differ")
    write(root/"scores.json",rows)
    columns = list(dict.fromkeys(k for r in rows for k in r))
    with (root/"scores.csv").open("w",encoding="utf8",newline="") as f:
        w = csv.DictWriter(f,fieldnames=columns)
        w.writeheader()
        w.writerows(rows)
    return rows


def export(root,cfg):
    from PIL import Image
    from crowd_control_agent.simulation.playback import add_playback
    assets = ROOT/"doc/record/assets"
    delivery = ROOT/"artifacts/festival_streets_delivery"
    for d in (assets,delivery):
        d.mkdir(parents=True,exist_ok=True)
    scores = score(root,cfg)
    programme = read(root/"registration.json").get("programme")
    if len(scores)!=len(list(panel_cells(cfg,programme))):
        raise ValueError("Incomplete delivery panel")
    panel_name = programme["id"] if programme else "festival_streets"
    shutil.copyfile(root/"scores.csv",assets/("2026-11-25_"+panel_name+"_results.csv"))
    shot = cfg["screens"]
    for key,s in cfg["scenes"].items():
        if programme and key!=programme["scene"]:
            continue
        label = programme["id"] if programme else key
        name = delivery/("2026-11-25_"+label+"_playbacks.zip")
        tmp = name.with_suffix(".part")
        with ZipFile(tmp,"w",ZIP_DEFLATED) as archive:
            for control in s["controls"]:
                cell = key,shot["seed"],shot["arrival"],control
                d = folder(root,cell)
                seal = read(d/"capture_files.json")
                if any(sha(d/k)!=v for k,v in seal.items()):
                    raise ValueError("Capture files differ from receipt")
                receipt = read(d/"capture_receipt.json")
                with sqlite3.connect((d/(key+".mmdb")).as_uri()+"?mode=ro",uri=True) as db:
                    count = db.execute("select PopulationCount from Population where FrameNumber=?",(receipt["frame"],)).fetchone()[0]
                if not receipt["success"] or receipt["frame"]!=shot["second"]*cfg["fps"] or receipt["population"]!=count:
                    raise ValueError("Wrong frame in the export")
                for camera in (["overview","detail"] if control=="usual" else ["detail"]):
                    picture = d/(camera+".png")
                    with Image.open(picture) as im:
                        if im.size!=(1920,1080):
                            raise ValueError("Native still is incomplete")
                        im.verify()
                    suffix = camera if camera=="overview" else control
                    shutil.copyfile(picture,assets/("2026-11-25_"+label+"_"+suffix+".png"))
                add_playback(archive,d,key,"StreetRun","StreetPlayback",control+"/")
        with ZipFile(tmp) as archive:
            if archive.testzip():
                raise ValueError("Invalid native archive package")
        tmp.replace(name)
