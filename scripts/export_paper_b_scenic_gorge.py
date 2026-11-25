"""Deliver the paired native stills, complete branch data and relocatable MassMotion replays."""
import argparse
import csv
from pathlib import Path
import shutil
import sqlite3

from PIL import Image

from export_paper_b_station_results import playback
from run_paper_b_scenic_gorge import ROOT, branch, read, sha


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out",type=Path,required=True)
    args = cli.parse_args()
    root = args.out.resolve()
    records = ROOT/"doc/record/assets"
    archives = ROOT/"artifacts/scenic_gorge_delivery"
    for path in (records,archives):
        path.mkdir(parents=True,exist_ok=True)
    registered = read(root/"registration.json")["effective_config"]
    shot = registered["capture"]
    frame = shot["second"]*registered["fps"]
    for control in ("two_way","loop"):
        folder = branch(root,(shot["seed"],shot["arrival"],shot["dwell"],control))
        proof = read(folder/"capture_receipt.json")
        with sqlite3.connect((folder/"gorge.mmdb").as_uri()+"?mode=ro",uri=True) as db:
            population = db.execute("select PopulationCount from Population where FrameNumber=?",(frame,)).fetchone()[0]
        if not proof["success"] or proof["frame"]!=frame or proof["population"]!=population:
            raise ValueError("Export frame differs from database evidence")
        for camera in ("gorge","bridge"):
            image = folder/(camera+".png")
            with Image.open(image) as im:
                if im.size!=(1920,1080):
                    raise ValueError("Unexpected native screenshot dimensions")
                im.verify()
            if sha(image)!=read(folder/"capture_files.json")[image.name]:
                raise ValueError("Native screenshot changed after capture")
            if camera=="gorge" and control=="two_way":
                continue
            name = "overview" if camera=="gorge" else "bridge_"+control
            shutil.copyfile(image,records/("2026-11-25_gorge_"+name+".png"))
        playback(folder,archives/("2026-11-25_gorge_"+control+".zip"),"gorge","GorgeRun","GorgePlayback")
    returns = {(seed,arrival,dwell,control):v for seed,arrival,dwell,control,v in read(root/"return_scores.json")}
    rows = read(root/"scores.json")
    if len(returns)!=len(rows):
        raise ValueError("Incomplete return-route panel")
    for row in rows:
        key = tuple(row[k] for k in ("seed","arrival","dwell","control"))
        values = returns[key]
        if values["db_sha256"]!=row["db_sha256"] or values["samples_sha256"]!=sha(branch(root,key)/"return_samples.csv"):
            raise ValueError("Different database or return samples")
        for name,peak in values["peak_people"].items():
            row["local_"+name+"_peak_people"] = peak
            row["local_"+name+"_seconds_ge_primary"] = values["seconds_ge_primary"][name]
        for i,side in enumerate(("deck","plaza")):
            row[side+"_stair_foot_peak_people_16m2"] = values["foot_peaks_deck_plaza"][i]
            row[side+"_stair_foot_longest_ge_primary_s"] = values["foot_longest_ge_deck_plaza"][i]
    with (records/"2026-11-25_gorge_results.csv").open("w",encoding="utf8",newline="") as f:
        writer = csv.DictWriter(f,fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


if __name__=="__main__":
    main()
