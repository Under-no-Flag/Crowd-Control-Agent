"""Recount visitor positions on the mountain return route and the lookout from saved replays."""
import csv
import hashlib
import json
import os
from pathlib import Path


def local_cells(x,y,z):
    """Return cell IDs. Each category has its own horizontal area in square metres."""
    if 7.5<=y<=8.7 and -43<=x<32 and 24<=z<28:
        yield "ridge",int((x+43)//5)*2+int((z-24)//2)
    for i,centre in enumerate((26.6,-39.4)):
        if centre-1.6<=x<centre+1.6:
            if 4<=y<8.3 and 12.5<=z<22.5:
                yield "stairs",2*i+int((z-12.5)//5)
            if 3.5<=y<4.8 and 7<=z<12:
                yield "feet",i
    if 3.5<=y<4.8 and 18<=x<33 and -4<=z<11:
        yield "deck",int((x-18)//5)*3+int((z+4)//5)


AREAS = {"ridge":(30,10),"stairs":(4,16),"feet":(2,16),"deck":(9,25)}


def recount(job):
    import massmotion_11_0 as mm
    directory = Path(job["folder"])
    db = mm.Database.open(str(directory/"gorge.mmdb"))
    cfg = job["config"]
    peaks = {k:0 for k in AREAS}
    seconds_ge = dict(peaks)
    foot_peaks = [0,0]
    foot_seconds = [0,0]
    foot_run = [0,0]
    foot_longest = [0,0]
    history = []
    try:
        if db.get_frame_rate()!=cfg["fps"] or db.get_last_frame()+1!=cfg["fps"]*cfg["duration_s"]:
            raise ValueError("Different native clock")
        for second in range(cfg["cutoff_s"]+1,cfg["duration_s"]+1):
            frame = db.get_frame_data(second*cfg["fps"]-1)
            heads = {k:[0]*spec[0] for k,spec in AREAS.items()}
            for person in frame:
                p = person.get_position()
                for k,i in local_cells(p.get_x(),p.get_y(),p.get_z()):
                    heads[k][i] += 1
            row = [second]
            for k,(_,area) in AREAS.items():
                peak = max(heads[k])
                peaks[k] = max(peaks[k],peak)
                seconds_ge[k] += int(peak>=area*cfg["evaluation"]["primary_density_people_m2"])
                row.append(peak)
            for i,n in enumerate(heads["feet"]):
                foot_peaks[i] = max(foot_peaks[i],n)
                above = n>=AREAS["feet"][1]*cfg["evaluation"]["primary_density_people_m2"]
                foot_seconds[i] += int(above)
                foot_run[i] = foot_run[i]+1 if above else 0
                foot_longest[i] = max(foot_longest[i],foot_run[i])
                row.append(n)
            history.append(row)
    finally:
        db.close()
    with (directory/"return_samples.csv").open("w",newline="",encoding="utf8") as out:
        writer = csv.writer(out)
        writer.writerow(["second",*AREAS,"deck_stair_foot","plaza_stair_foot"])
        writer.writerows(history)
    return {"peak_people":peaks,"seconds_ge_primary":seconds_ge,"sample_seconds":len(history),
            "foot_peaks_deck_plaza":foot_peaks,"foot_seconds_ge_deck_plaza":foot_seconds,
            "foot_longest_ge_deck_plaza":foot_longest}


def main():
    import argparse
    from concurrent.futures import ThreadPoolExecutor
    import subprocess
    from run_paper_b_scenic_gorge import CONSOLE, INSTALL, branch, cells, exclusive, read, sha, write
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out",required=True,type=Path)
    cli.add_argument("--workers",type=int,default=4)
    args = cli.parse_args()
    root = args.out.resolve()
    cfg = read(root/"registration.json")["effective_config"]
    source = Path(__file__).resolve()
    code = sha(source)

    def check(cell):
        path = branch(root,cell)
        archive = read(path/"run_files.json")["gorge.mmdb"]
        if sha(path/"gorge.mmdb")!=archive:
            raise ValueError("The native DB differs from its receipt")
        job = dict(config=cfg,folder=str(path),db_sha256=archive,reader_sha256=code)
        receipt = path/"return_check.json"
        if receipt.exists() and (path/"return_samples.csv").is_file():
            old = read(receipt)
            if (old.get("db_sha256"),old.get("reader_sha256"),old.get("samples_sha256"))==(archive,code,sha(path/"return_samples.csv")):
                return [*cell,old]
        jobfile = path/"return_job.json"
        write(jobfile,job)
        with (path/"return.log").open("wb") as stream:
            result = subprocess.run([str(CONSOLE),"--project",str(INSTALL/"Examples/Journey_Simple.mm"),
                                     "--scriptfile",str(source)],env={**os.environ,"GORGE_RETURN_JOB":str(jobfile)},
                                    stdout=stream,stderr=subprocess.STDOUT)
        if result.returncode or not receipt.exists():
            raise RuntimeError(f"Could not read the return route in {path}")
        result = read(receipt)
        if result.get("reader_sha256")!=code or result.get("db_sha256")!=archive or "error" in result:
            raise ValueError(f"{path}: {result}")
        return [*cell,result]

    with exclusive(root), ThreadPoolExecutor(max_workers=args.workers) as pool:
        rows = list(pool.map(check,cells(cfg)))
        write(root/"return_scores.json",rows)
        print("Reopened native return routes:",len(rows))


if "GORGE_RETURN_JOB" in os.environ:
    job = json.loads(Path(os.environ["GORGE_RETURN_JOB"]).read_text(encoding="utf8"))
    root = Path(job["folder"])
    result = {k:job[k] for k in ("db_sha256","reader_sha256")}
    try:
        result.update(recount(job))
        result["samples_sha256"] = hashlib.sha256((root/"return_samples.csv").read_bytes()).hexdigest()
    except Exception:
        import traceback
        result["error"] = traceback.format_exc()
    tmp = root/"return_check.part"
    tmp.write_text(json.dumps(result,indent=2),encoding="utf8")
    tmp.replace(root/"return_check.json")
elif __name__=="__main__":
    main()
