"""Export the station's native PNGs, branch table and one portable MassMotion playback."""
import argparse
import csv
import io
from pathlib import Path
import shutil
import xml.etree.ElementTree as ET
from zipfile import ZIP_DEFLATED, ZipFile

from PIL import Image

from run_paper_b_station_receivers import PRESET, ROOT, folder, read, sha


def table_row(history, phase, delay, seed, west, action, row, usual, passed):
    decision = row["decision"] or {}
    lanes = row["lane_entries"]
    return {"history":history,"phase":phase,"order_seed":seed,"private_west_probability":west,
            "action":action,"order_to_open_s":delay,"dispatched_to":decision.get("side"),
            "ordered_at_s":decision.get("ordered_at"),"opened_at_s":decision.get("opens_at"),
            "west_approach_peak":row["peak"][0],"east_approach_peak":row["peak"][1],
            "west_stair_peak":row["stair_peak"][0],"east_stair_peak":row["stair_peak"][1],
            "approach_person_s":row["approach_person_s"],"paired_reduction_pct":round(100*(1-row["approach_person_s"]/usual["approach_person_s"]),3),
            "station_person_s":row["station_person_s"],"completed_at_175":row["completed"],
            "extra_completed_at_175":row["completed"]-usual["completed"],"created":row["created"],
            "completed_at_850":row["final_completed"],"all_exited_at_s":row["cleared_at"],"complete_platform_routes":row["full_routes"],
            "west_reserve_passages":lanes.get("WestReserveLane",0),"east_reserve_passages":lanes.get("EastReserveLane",0),
            "passes_paired_screen":passed if action!="usual" else "","public_sha256":row["public_sha256"],"database_sha256":row["db_sha256"]}


def add_playback(archive, directory, stem, run_name, playback_name, prefix=""):
    tree = ET.parse(directory/"playback.mm")
    objects = tree.find("Objects")
    objects.remove(objects.find(run_name))
    objects.find(playback_name+"/.//AttrSimulationRunDatabaseFileName/Data").set("v",stem+".mmdb")
    tree.find(".//AttrSettingsFileName/Data").set("v",stem+".mm")
    tree.find(".//AttrSettingsWorkingPath/Data").set("v",".")
    xml = io.BytesIO()
    tree.write(xml,encoding="UTF-8",xml_declaration=True)
    launcher = [
        "@echo off", "setlocal",
        'if not defined MASSMOTION_HOME set "MASSMOTION_HOME=%ProgramFiles%\\Oasys\\MassMotion 11.0"',
        f'start "" /D "%~dp0." "%MASSMOTION_HOME%\\MassMotion.exe" "%~dp0{stem}.mm"'
    ]
    archive.writestr(prefix+stem+".mm",xml.getvalue())
    archive.write(directory/(stem+".mmdb"),prefix+stem+".mmdb")
    archive.writestr(prefix+"OpenPlayback.cmd","\r\n".join(launcher)+"\r\n")


def playback(directory, filename, stem="station", run_name="StationRun", playback_name="StationPlayback"):
    with ZipFile(filename,"w",ZIP_DEFLATED) as archive:
        add_playback(archive,directory,stem,run_name,playback_name)
    with ZipFile(filename) as archive:
        if archive.testzip():
            raise ValueError("Incomplete playback archive")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("base","followup","travel"):
        parser.add_argument("--"+key,required=True,type=Path)
    args = parser.parse_args()
    report_assets = ROOT/"doc/record/assets"
    tables, baselines = [],{}
    for history,root in [("H1",args.base),("H2",args.followup/"H2"),("H3",args.followup/"H3")]:
        for phase in ("design","reference"):
            for cell in read(root/(phase+"_scores.json"))["cells"]:
                seed,p = cell["seed"],cell["west_probability"]
                usual = cell["actions"]["usual"]
                baselines[history,phase,seed,p] = usual
                for action, row in cell["actions"].items():
                    tables.append(table_row(history,phase,8,seed,p,action,row,usual,action in cell["passed"]))
    delay = read(args.travel/"registration.json")["travel_plus_switch_s"]
    for r in read(args.travel/"scores.json"):
        h,s,p = r["history"],r["seed"],r["west_probability"]
        tables.append(table_row(h,"reference",delay,s,p,r["action"],r["slow"],baselines[h,"reference",s,p],r["passed"]))
    report_assets.mkdir(exist_ok=True,parents=True)
    with (report_assets/"2026-11-25_station_results.csv").open("w",encoding="utf-8-sig",newline="") as stream:
        w = csv.DictWriter(stream,fieldnames=tables[0])
        w.writeheader()
        w.writerows(tables)
    shot = read(PRESET)["screenshots"]
    directory = folder(args.base,shot["phase"],shot["seed"],shot["west_probability"],shot["action"])
    receipt = read(directory/"capture_native.json")
    if not receipt["success"] or receipt["frame"]!=shot["second"]:
        raise ValueError("Native capture frame mismatch")
    for name in receipt["cameras"]:
        image = directory/(name+".png")
        with Image.open(image) as im:
            if im.size!=(1920,1080):
                raise ValueError("Wrong native image resolution")
            im.verify()
        published = report_assets/("2026-11-25_station_"+name+".png")
        shutil.copyfile(image,published)
        if sha(published)!=sha(image):
            raise ValueError("Changed native image")
    delivery = ROOT/"artifacts/station_receivers_delivery"
    delivery.mkdir(exist_ok=True,parents=True)
    playback(directory,delivery/"2026-11-25_station_playback.zip")


if __name__=="__main__":
    main()
