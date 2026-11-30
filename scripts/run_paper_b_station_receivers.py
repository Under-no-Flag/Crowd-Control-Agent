"""Run and audit the anonymous two-ended station with the local MassMotion console."""
import argparse
import csv
import hashlib
import json
import os
import sqlite3
import subprocess
import shutil
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from paper_b_station_policy import acceptable

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT/"scripts"
PRESET = ROOT/"config/paper_b_station_receivers.json"
INSTALL = Path(os.environ.get("MASSMOTION_HOME", "C:/Program Files/Oasys/MassMotion 11.0"))
ACTIONS = ["usual","open_west","open_east","field_dispatch"]
MODEL = ROOT/"models/anonymous_station/station.mm"


def write(path, data):
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding="utf8")


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()


def validate(cfg):
    required = set("id cutoff_s measurement_end_s duration_s native_hz native_seed history_seed precut_hall_arrivals_per_s "
                   "pulse_starts_after_cut_s pulse_duration_s alighters_per_second car_centres_x_m door_offsets_x_m "
                   "policy actions design reference screen screenshots".split())
    if set(cfg)!=required or cfg["actions"]!=ACTIONS:
        raise ValueError("Unexpected station inputs or actions")
    if (cfg["native_hz"]!=1 or cfg["alighters_per_second"]!=2*len(cfg["car_centres_x_m"])*len(cfg["door_offsets_x_m"])
        or not 0<cfg["cutoff_s"]<cfg["measurement_end_s"]<=cfg["duration_s"]):
        raise ValueError("Invalid station clock or train door geometry")
    for phase in ("design","reference"):
        panel = cfg[phase]
        if set(panel)!={"seeds","west_probabilities"} or not panel["seeds"] or not panel["west_probabilities"] or any(
            not 0<=p<=1 for p in panel["west_probabilities"]
        ):
            raise ValueError("Invalid private station panel")
    if set(cfg["design"]["seeds"]) & set(cfg["reference"]["seeds"]):
        raise ValueError("The reference needs separate arrival orders")
    if set(cfg["policy"])!=set("inspection_period_s report_lag_s staff_walk_s min_approach_people min_side_difference".split()) or any(
        type(v)!=int or v<=0 for v in cfg["policy"].values()
    ):
        raise ValueError("Invalid public staff policy")


def run_console(root, cfg, directory, mode, **cell):
    directory.mkdir(exist_ok=True,parents=True)
    job = dict(folder=str(directory),mode=mode,model=str(root/"station.mm"),scripts=str(SCRIPTS),config=cfg,**cell)
    job["source_sha256"] = {n:sha(SCRIPTS/n) for n in ("paper_b_station_native_sdk.py","paper_b_station_policy.py","build_paper_b_station_sdk.py")}
    jobfile = directory/(mode+"_job.json")
    receipt = directory/(mode+"_native.json")
    products = {"build":[root/"station.mm"],"run":[directory/"station.mmdb",directory/"frames.csv",directory/"playback.mm"],
                "sensors":[],"capture":[directory/(s+".png") for s in ("overview","gate","platform")]}
    if receipt.exists() and read(receipt).get("success") and read(jobfile)==job and all(p.is_file() for p in products[mode]):
        return read(receipt)
    if mode=="sensors":
        # The embedded SDK interpreter ships SQLite without its RTree extension.
        # Extract floor membership here and independently read positions inside the SDK.
        with sqlite3.connect((directory/"station.mmdb").as_uri()+"?mode=ro",uri=True) as db:
            sql = """select F.AgentID,F.FirstFrame,F.LastFrame,O.ObjectName from CurrentFloorStatesRTree F
                     join ObjectDB O on O.ObjectID=F.CurrentFloor where O.ObjectName in ('WestTicketHall','EastTicketHall')"""
            intervals = [[int(a),int(first),int(last),int(n.startswith("East"))] for a,first,last,n in db.execute(sql)]
        write(directory/"camera_intervals.json",intervals)
    write(jobfile,job)
    command = [str(INSTALL/"MassMotionConsole.exe"),"--project",str(INSTALL/"Examples/Journey_Simple.mm"),
               "--scriptfile",str(SCRIPTS/"paper_b_station_native_sdk.py")]
    with (directory/(mode+".log")).open("wb") as stream:
        process = subprocess.run(command,env={**os.environ,"STATION_JOB":str(jobfile)},stdout=stream,stderr=subprocess.STDOUT)
    if not receipt.exists() or not read(receipt).get("success"):
        raise RuntimeError(f"{directory} {mode} ({process.returncode}): "+(str(read(receipt)) if receipt.exists() else "See console log"))
    if process.returncode:
        raise RuntimeError(f"{mode} console exited with code {process.returncode}: {directory}")
    return read(receipt)


def folder(root, phase, seed, probability, action):
    return root/phase/str(seed)/f"w{round(probability*100):03}"/action


def register(root, cfg):
    sources = [PRESET, SCRIPTS/"paper_b_station_policy.py", SCRIPTS/"paper_b_station_native_sdk.py",
               SCRIPTS/"build_paper_b_station_sdk.py", SCRIPTS/"reference_network_sdk.py", Path(__file__).resolve()]
    registration = {"config":cfg,"source_sha256":{str(p.relative_to(ROOT)):sha(p) for p in sources},
                    "model_sha256":sha(root/"station.mm")}
    path = root/"registration.json"
    if path.is_file() and read(path)!=registration:
        raise RuntimeError("The registered model, configuration or source has changed. Use a separate output directory.")
    if not path.is_file():
        write(path,registration)


def audit(directory, cfg, action):
    native = read(directory/"run_native.json")
    dbfile = directory/"station.mmdb"
    with (directory/"frames.csv").open(encoding="utf8",newline="") as stream:
        rows = [{k:int(v) for k,v in r.items()} for r in csv.DictReader(stream)]
    if [r["second"] for r in rows]!=list(range(1,cfg["duration_s"]+1)):
        raise ValueError(f"Incomplete native clock at {directory}")
    expected = cfg["cutoff_s"]*cfg["precut_hall_arrivals_per_s"] + len(cfg["pulse_starts_after_cut_s"])*cfg["pulse_duration_s"]*cfg["alighters_per_second"]
    expected += cfg.get("platform_stock", 0)
    if rows[-1]["created"]!=expected or any(r["created"]!=r["active"]+r["completed"] for r in rows):
        raise ValueError(f"Native demand or balance mismatch at {directory}")
    decision = native["decision"]
    cut,end = cfg["cutoff_s"],cfg["measurement_end_s"]
    regional_changes = defaultdict(lambda: [0]*(end-cut+1))
    with sqlite3.connect(dbfile.as_uri()+"?mode=ro",uri=True) as db:
        population = dict(db.execute("select FrameNumber,PopulationCount from Population"))
        if any(population.get(i,0)!=r["created"]-(rows[i-1]["completed"] if i else 0) for i,r in enumerate(rows)):
            raise ValueError(f"Database population differs from live records at {directory}")
        sql = """select O.ObjectName, F.AgentID, F.FirstFrame, F.LastFrame
                 from CurrentFloorStatesRTree F join ObjectDB O on O.ObjectID=F.CurrentFloor
                 order by F.AgentID, F.FirstFrame"""
        sequences = {}
        lane_entries = {}
        stair_entries = {}
        for name, agent, first, last in db.execute(sql):
            t = int(first)
            start,stop = max(cut,t),min(end,int(last)+1)
            if stop>start:
                changes = regional_changes[name]
                changes[start-cut] += 1
                changes[stop-cut] -= 1
            seq = sequences.setdefault(int(agent),[])
            if seq and seq[-1]==name:
                continue
            seq.append(name)
            if name.endswith("Lane"):
                lane_entries[name] = lane_entries.get(name,0)+1
                if name.endswith("ReserveLane") and (
                    not decision or not name.lower().startswith(decision["side"]) or t<decision["opens_at"]
                ):
                    raise ValueError(f"Crossed a closed reserve lane at {directory}")
            if name.endswith("Stair"):
                stair_entries[name] = stair_entries.get(name,0)+1
        # Every alighter who reaches a vestibule has physically used the entire walking route.
        full_routes = 0
        from crowd_control_agent.evaluation.station_routes import station_edges
        edges = station_edges()
        for seq in sequences.values():
            if seq[0].endswith("Platform") and seq[-1].endswith("Vestibule"):
                side = seq[-1].removesuffix("ExitVestibule")
                if (seq[-5:-2] != ["DistributionConcourse",side+"Stair",side+"TicketHall"]
                        or seq[-2] not in [side+"MainLane",side+"ReserveLane"]
                        or any(frozenset(edge) not in edges for edge in zip(seq,seq[1:]))):
                    raise ValueError(f"Unexplained path to street {seq}")
                full_routes += 1
        if rows[-1]["completed"]==expected and full_routes!=expected-cfg["cutoff_s"]*cfg["precut_hall_arrivals_per_s"]:
            raise ValueError("Not every alighter crossed the station")
        if not full_routes:
            raise ValueError(f"No complete station route at {directory}")
    totals = [0]*(end-cut)
    regional = {}
    for name, changes in regional_changes.items():
        stock = peak = person_s = 0
        for i,delta in enumerate(changes[:-1]):
            stock += delta
            peak = max(peak,stock)
            person_s += stock
            totals[i] += stock
        regional[name] = {"peak":peak,"person_s":person_s}
    if totals!=[population.get(frame,0) for frame in range(cut,end)]:
        raise ValueError("Regional archive stocks do not sum to the station population")
    window = rows[cut:end]
    return {"approach_person_s":sum(r["west"]+r["east"] for r in window),
            "station_person_s":sum(totals),"regional":regional,
            "peak":[max(r[s] for r in window) for s in ("west","east")],
            "stair_peak":[max(r[s] for r in window) for s in ("west_stair","east_stair")],
            "completed":window[-1]["completed"],"final_completed":rows[-1]["completed"],"created":expected,
            "cleared_at":next((r["second"] for r in rows if r["completed"]==expected),None),
            "full_routes":full_routes,"lane_entries":lane_entries,"stair_entries":stair_entries,"decision":decision,
            "public_sha256":hashlib.sha256(json.dumps([r for r in native["history"] if r["available_at"]<=cut],sort_keys=True).encode()).hexdigest(),
            "pulse_sha256":native["pulse_sha256"],"db_sha256":sha(dbfile)}


def score(root, cfg, phase):
    scenarios = []
    for seed in cfg[phase]["seeds"]:
        for p in cfg[phase]["west_probabilities"]:
            actions = {a:audit(folder(root,phase,seed,p,a),cfg,a) for a in cfg["actions"]}
            if len({a["pulse_sha256"] for a in actions.values()})!=1:
                raise ValueError("Unpaired passenger inputs")
            passed = [a for a in cfg["actions"] if a!="usual" and acceptable(actions[a],actions["usual"],cfg["screen"])]
            scenarios.append({"seed":seed,"west_probability":p,"actions":actions,"passed":passed})
    histories = {a["public_sha256"] for s in scenarios for a in s["actions"].values()}
    if len(histories)!=1:
        raise ValueError("The public histories are distinguishable at the decision cutoff")
    result = {"phase":phase,"public_sha256":histories.pop(),"cells":scenarios,
              "common":sorted(set.intersection(*(set(s["passed"]) for s in scenarios)))}
    write(root/(phase+"_scores.json"),result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage",choices=["build","pilot","all","score","capture","sensors"])
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--workers",type=int,default=3)
    args = parser.parse_args()
    cfg = read(PRESET)
    validate(cfg)
    root = args.out.resolve()
    root.mkdir(exist_ok=True,parents=True)
    if args.stage in ("build","pilot"):
        run_console(root,cfg,root,"build")
    if args.stage=="pilot":
        print(run_console(root,cfg,root/"pilot","run",seed=251100,west_probability=.5,action="usual")["created"],flush=True)
    if args.stage=="all":
        if not (root/"station.mm").exists():
            shutil.copyfile(MODEL,root/"station.mm")
        if sha(MODEL)!=sha(root/"station.mm"):
            raise ValueError("The run must use the distributed station model. Use a clean output directory.")
        register(root,cfg)
        for phase in ("design","reference"):
            cells = [(s,p,a) for s in cfg[phase]["seeds"] for p in cfg[phase]["west_probabilities"] for a in cfg["actions"]]
            def work(cell):
                s,p,a = cell
                run_console(root,cfg,folder(root,phase,s,p,a),"run",seed=s,west_probability=p,action=a)
                return cell
            with ThreadPoolExecutor(max_workers=args.workers) as pool:
                for cell in pool.map(work,cells):
                    print(phase,*cell,flush=True)
            result = score(root,cfg,phase)
            if phase=="design":
                seal = {"registration_sha256":sha(root/"registration.json"),"design_sha256":sha(root/"design_scores.json"),
                        "common":result["common"],"public_sha256":result["public_sha256"]}
                if (root/"decision.json").exists() and read(root/"decision.json")!=seal:
                    raise ValueError("Decision changed on resumption")
                write(root/"decision.json",seal)
            elif result["public_sha256"]!=read(root/"decision.json")["public_sha256"]:
                raise ValueError("The evaluation prefix differs from the sealed decision prefix")
    if args.stage=="score":
        register(root,cfg)
        for phase in ("design","reference"):
            print(phase,score(root,cfg,phase)["common"])
        if sha(root/"design_scores.json")!=read(root/"decision.json")["design_sha256"]:
            raise ValueError("Decision seal mismatch")
    if args.stage=="capture":
        shot = cfg["screenshots"]
        directory = folder(root,shot["phase"],shot["seed"],shot["west_probability"],shot["action"])
        print(run_console(root,cfg,directory,"capture"))
    if args.stage=="sensors":
        dirs = [p.parent for p in root.glob("*/**/run_native.json") if p.relative_to(root).parts[0] in ("design","reference")]
        if len(dirs)!=sum(len(cfg[p]["seeds"])*len(cfg[p]["west_probabilities"])*len(ACTIONS) for p in ("design","reference")):
            raise ValueError("Incomplete station panel")
        def verify(directory):
            return {**run_console(root,cfg,directory,"sensors"),"cell":str(directory.relative_to(root))}
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            summaries = list(pool.map(verify,sorted(dirs)))
        write(root/"sensors.json",summaries)


if __name__=="__main__":
    main()
