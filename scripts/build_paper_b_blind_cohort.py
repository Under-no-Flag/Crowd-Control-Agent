"""Run matched bookings with an unobserved group directed to either anonymous receiver."""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

from build_paper_b_residual_bank import measure, publish
from experiment_paper_b_baselines import load
from paper_b_pilot import CONSOLE, ROOT, dump, sha
from probe_paper_b_history_transfer import features
from run_paper_b_advance_commitments import native
from run_paper_b_service_allocation import branch, validate
from run_paper_b_residual_validation import physical_grid
from summarize_paper_b_bund_direction import command


OUT = ROOT / "artifacts/paper_b_baselines/branch_blind_cohort_20261123_v1"
BASE = ROOT / "artifacts/paper_b_baselines/residual_bank_20261123_v1/design.json"
NATIVE = Path("E:/PHDResearch/Crowd-Control-Agent/paper_b_baselines")/OUT.name
HELPER = ROOT/"scripts/paper_b_blind_cohort_order.py"
WORLDS = {"left":0,"right":1}
SPEC = ROOT/"config/paper_b_blind_cohort.json"


def frozen_sdk():
    path = ROOT/"scripts/paper_b_service_allocation_sdk.py"
    if sha(path) != load(BASE)["native_sources"][path.name]:
        raise ValueError("Anonymous native kernel differs from its frozen source")
    src = path.read_text(encoding="utf8")
    original = '                random.Random(cfg["postcutoff_order_seed"]).shuffle(remaining)'
    if src.count(original) != 1:
        raise ValueError("Missing post-cutoff order hook")
    hook = ('                sys.path.insert(0, str(out.parent.parent))\n'
            '                from paper_b_blind_cohort_order import order_at_cutoff\n'
            '                order_at_cutoff(remaining, visitors, cfg, world, out)')
    return src.replace(original,hook)


def config(history, order, duration, hidden_rate, bookings):
    rates = {w:[n+(hidden_rate if j==side else 0) for j,n in enumerate(bookings)] for w,side in WORLDS.items()}
    cfg = dict(load(BASE)["physical_config"], seed=history, postcutoff_order_seed=order,
               internal_request_window_s=duration, world_requests_per_s=rates,
               remaining_dwell_s=dict.fromkeys(WORLDS,0))
    validate(cfg)
    return cfg


def run_batch(folder, cfg, cohort, workers):
    folder.mkdir(parents=True,exist_ok=True)
    registration = dict(config=cfg,cohort=cohort,sdk_sha256=hashlib.sha256(frozen_sdk().encode()).hexdigest(),
                        helper_sha256=sha(HELPER))
    publish(folder/"registration.json",registration)
    support = folder/"paper_b_service_allocation_sdk.py"
    if not (folder/"manifest.json").exists():
        dump(folder/"effective_config.json",cfg)
        dump(folder/"cohort.json",cohort)
        support.write_bytes(frozen_sdk().encode())
        shutil.copy2(HELPER,folder/HELPER.name)
        version = subprocess.check_output(["powershell","-NoProfile","-Command",
            "(Get-Item '"+str(CONSOLE)+"').VersionInfo.ProductVersion"],text=True).strip()
        dump(folder/"manifest.json",dict(version_output=version,frozen_sha256={
            n:sha(folder/n) for n in ("registration.json","effective_config.json","cohort.json",support.name,HELPER.name)}))
    manifest=load(folder/"manifest.json")
    if any(sha(folder/n)!=v for n,v in manifest["frozen_sha256"].items()):
        raise ValueError("Changed native batch input")
    actions = list(cfg["admission_capacity_per_s"])
    matrix = [(w,a) for w in WORLDS for a in actions]
    def calculate(pair):
        w,a=pair
        receipt=folder/w/a/"branch_receipt.json"
        if receipt.is_file():
            return load(receipt)
        if receipt.parent.exists():
            # A prior interrupted process has no complete branch receipt; preserve its files.
            failed=receipt.parent.resolve()
            if failed.parent != (folder/w).resolve():
                raise ValueError("Unexpected interrupted branch path")
            stamp=datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%f")
            failed.rename(failed.with_name(failed.name+".incomplete."+stamp))
        row=branch(folder,cfg,pair)
        publish(receipt,row)
        print(folder.name,w,a,row["peak_queue"],flush=True)
        return row
    # The first simulation makes the base project; later calls open it read-only.
    rows=[calculate(matrix[0])]
    with ThreadPoolExecutor(max_workers=workers) as executor:
        rows.extend(executor.map(calculate,matrix[1:]))
    publish(folder/"summary.json",rows)
    if not (folder/"replay_verification.json").exists():
        command([CONSOLE,"--project",CONSOLE.parent/"Examples/Journey_Simple.mm","--scriptfile",
                 ROOT/"scripts/verify_paper_b_service_replays_sdk.py"],folder/"reopen.log",
                dict(os.environ,PAPER_B_ALLOCATION_AUDIT=str(folder)))
    replay=load(folder/"replay_verification.json")
    if not replay["success"] or len(replay["branches"])!=len(matrix):
        raise ValueError("Native replay connection failed")
    h=replay["branches"][0]["public_archive_sha256"]
    if len({r["public_archive_sha256"] for r in replay["branches"]})!=1 or len({r["full_history_sha256"] for r in rows})!=1:
        raise ValueError("Action or latent destination changed the common history")
    groups = [load(folder/w/a/"cohort_ids.json") for w,a in matrix]
    if any(g["agents"]!=groups[0]["agents"] or g["booked_source_sha256"]!=groups[0]["booked_source_sha256"] for g in groups):
        raise ValueError("Different source people across paired worlds/actions")
    if any(len(g["agents"])!=cfg["internal_request_window_s"]*cohort["hidden_rate"] or
           any(abs(x)<=cohort["camera_half_width_m"] for _,x,_ in g["agents"]) or g["destination"]!=WORLDS[w]
           for (w,_),g in zip(matrix,groups)):
        raise ValueError("Unverified camera-blind cohort")
    return h


def pilot(duration, rate):
    spec=load(SPEC)
    cohort=dict(booked=spec["booked"],hidden_rate=rate,camera_half_width_m=20,destination=WORLDS)
    cfg=config(spec["pilot_history"],spec["pilot_order"],duration,rate,cohort["booked"])
    folder=NATIVE/"development"/f"d{duration}_r{rate}"
    public=run_batch(folder,cfg,cohort,4)
    rows=measure(folder,cfg,"pilot",0,{"public":public},False)
    dump(folder/"measured.json",rows)
    for row in rows:
        print(row["world"],row["action"],row["peaks"],row["J"]+10*row["pending_at_end"],flush=True)


def register():
    OUT.mkdir(parents=True,exist_ok=True)
    spec=load(SPEC)
    cfg=config(spec["work_history"],spec["search_orders"][0],spec["duration_s"],spec["hidden_rate"],spec["booked"])
    if cfg["history_rates_per_side"] != [spec["history_rates_per_side"]]*(cfg["cutoff_s"]-1):
        raise ValueError("The prospective work history does not match the frozen native template")
    common=load(BASE)
    reference_orders=[o for event in spec["events"].values() for o in event["orders"]]
    orders=[spec["pilot_order"],*spec["search_orders"],*spec["confirmation_orders"],*reference_orders]
    if len(orders)!=len(set(orders)):
        raise ValueError("Training, confirmation, development and evaluation require distinct postcutoff orders")
    cohort=dict(booked=spec["booked"],hidden_rate=spec["hidden_rate"],camera_half_width_m=20,destination=WORLDS)
    study=dict(**spec, cohort=cohort, native_sdk="11.0.12.0", builder_sha256=sha(Path(__file__)),
               order_module_sha256=sha(HELPER),base_design_sha256=sha(BASE),
               transformed_sdk_sha256=hashlib.sha256(frozen_sdk().encode()).hexdigest(),
               public_history_role={"C00":"anchor", "C01":"new_history", "C02":"new_history"},
               native_root=str(NATIVE), booked_unit="requests/s for the 60-second internal public booking interval",
               hidden_people=spec["hidden_rate"]*spec["duration_s"], objective_terminal_weight_s=10,
               origin="The background external arrivals are identical; bookings refer to public internal cohort trips.")
    publish(OUT/"study.json",study)
    design=dict(worlds={w:dict(rates=spec["booked"],dwell_s=0,hidden_destination=j) for w,j in WORLDS.items()},
                actions=list(cfg["admission_capacity_per_s"]), physical_config=cfg,public_features=common["public_features"],
                issue_s=cfg["cutoff_s"], available_at_s=cfg["cutoff_s"],predecision_history_sha256=common["predecision_history_sha256"],
                search_seeds=spec["search_orders"],confirmation_seeds=spec["confirmation_orders"],study_sha256=sha(OUT/"study.json"))
    publish(OUT/"design.json",design)
    trend,_=physical_grid(design,10)
    publish(OUT/"coarse.json",trend)
    return spec,cohort,design


def probe(record):
    event,s=record
    spec=load(SPEC)
    cfg=config(s["history_seed"],s["orders"][0],spec["duration_s"],spec["hidden_rate"],spec["booked"])
    cfg.update(evaluation_s=1, internal_request_window_s=0, external_arrival_window_s=0,
               world_requests_per_s={"probe":[0,0]},remaining_dwell_s={"probe":0},
               admission_capacity_per_s={"baseline":[4,4]})
    folder=NATIVE/"public"/event
    folder.parent.mkdir(parents=True,exist_ok=True)
    h=native(folder,cfg)
    public=folder/"public_positions.csv.gz"
    return event, dict(history=h, features=features(public),available_at=cfg["cutoff_s"],issue=cfg["cutoff_s"],
        booked=spec["booked"],total=sum(spec["booked"]),public_positions=str(public),public_positions_sha256=sha(public))


def collect_batch(spec,cohort,job,workers):
    role, event, index, history_seed, order_seed=job
    folder=(NATIVE/role/event/f"order{index}") if event else NATIVE/role/f"order{index}"
    cfg=config(history_seed,order_seed,spec["duration_s"],spec["hidden_rate"],spec["booked"])
    h=run_batch(folder,cfg,cohort,workers)
    target=(load(OUT/"public.json")[event]["history"] if event else load(OUT/"design.json")["predecision_history_sha256"])
    if h != target:
        raise ValueError(f"Native appearance history changed in {folder}")
    rows=measure(folder,cfg,role,index,{"public":target},False)
    for r in rows:
        branch_path=Path(r["frames"]).parent
        r.update(cohort_ledger=str(branch_path/"cohort_ids.json"),cohort_sha256=sha(branch_path/"cohort_ids.json"))
        if event:
            r["event"]=event
    return rows


def run_study(phase):
    spec,cohort,design=register()
    if phase=="register":
        return
    if phase=="public":
        with ThreadPoolExecutor(max_workers=3) as pool:
            packets=dict(pool.map(probe,spec["events"].items()))
        publish(OUT/"public.json",packets)
        return
    if phase=="work":
        jobs=[(role,None,i,spec["work_history"],o) for role in ("search","confirmation")
              for i,o in enumerate(spec[role+"_orders"])]
    else:
        signed=OUT/"decision_seal.json"
        seal=load(signed)
        if sha(OUT/"decisions.json")!=seal["decisions"]:
            raise ValueError("Cannot open reference futures until decisions are signed")
        jobs=[("reference",e,i,v["history_seed"],o) for e,v in spec["events"].items() for i,o in enumerate(v["orders"])]
    with ThreadPoolExecutor(max_workers=4) as pool:
        results=list(pool.map(lambda j:collect_batch(spec,cohort,j,1),jobs))
    rows=[r for batch in results for r in batch]
    if phase=="reference":
        publish(OUT/"reference.json",dict(decision_sha256=sha(OUT/"decision_seal.json"),rows=rows))
    else:
        for role in ("search","confirmation"):
            subset=[r for r in rows if r["role"]==role]
            publish(OUT/(role+".json"),dict(role=role,design_sha256=sha(OUT/"design.json"),rows=subset))
        publish(OUT/"audit.json",dict(hashes={f:sha(OUT/f) for f in ("study.json","design.json","coarse.json","search.json","confirmation.json")},
                minimum_population=min(r["minimum_population"] for r in rows),native_branches=len(rows)))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("phase",choices=["pilot","register","public","work","reference"])
    p.add_argument("--duration",type=int,default=60)
    p.add_argument("--rate",type=int,default=8)
    args=p.parse_args()
    if args.phase=="pilot":
        pilot(args.duration,args.rate)
    else:
        import msvcrt
        OUT.mkdir(parents=True,exist_ok=True)
        with (OUT/(args.phase+".lock")).open("a+b") as lock:
            lock.seek(0)
            msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
            run_study(args.phase)
