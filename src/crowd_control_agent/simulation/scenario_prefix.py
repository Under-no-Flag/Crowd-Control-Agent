"""Materialize only the visible, pre-decision part of a new Paper B history."""
from datetime import timedelta
import sqlite3
from types import SimpleNamespace
import xml.etree.ElementTree as ET

from ..contracts import Branch
from ..provenance import freeze, read, sha
from .bund import BundRunner, archive_states
from .comparison import camera_history
from .massmotion import run_native_job
from ..orchestration.native_capacity import THREADS, queued_worker


def prefix_model(source, target, seconds):
    tree = ET.parse(source)
    end, = tree.findall(".//BoundedEndTime")
    end.set("v",str(timedelta(seconds=seconds)).zfill(8))
    target.parent.mkdir(parents=True,exist_ok=True)
    tree.write(target,encoding="utf-8",xml_declaration=True)


def native_folder(store, settings, tag):
    return store/settings.get("prefix_cohort","native")/tag


def capture(root, folder, site, settings, history, seed, templates, parent, override=None):
    cut = settings["issue_s"]
    template = templates[site]
    cfg = read(root/template["model"])
    cfg.update({settings["history_load"]:history[3]},simulation_threads=THREADS,history_seed=seed)
    case = dict(cut=cut,lag=settings["lag_s"],visible=settings["visible"])
    with queued_worker(THREADS):
        if site == "bund_waterfront":
            model = override or root/cfg["model"]
            if override:
                cfg["model"] = str(model)
            city = parent["sites"][site]
            cfg.update(end_s=cut,arrivals_until_s=cut,activity_portals=city["activity_portals"],
                       south_od=city["south_od"],local_exits=city["north_exits"])
            runner = BundRunner(SimpleNamespace(native_config=cfg,workspace=root))
            if override:
                runner.worker = root/"src/crowd_control_agent/experiments/bund_event_worker.py"
            branch = Branch("balanced_ordinary","two_way",seed)
            for mode,products in runner.products.items():
                if mode == "audit":
                    freeze(folder/"archive_states.json",archive_states(folder))
                run_native_job(folder,runner.job(mode,branch,folder),products,runner.worker,"BUND_WATERFRONT_JOB")
            frames, database = "archive_counts.csv", "waterfront.mmdb"
        else:
            is_station = site == "station"
            source = override or root/("models/anonymous_station/station.mm" if is_station else "models/scenic_gorge/gorge.mm")
            model = folder.parent/("prefix_"+(source.stem if override else site)+".mm")
            prefix_model(source,model,cut)
            cfg.update(cutoff_s=cut,duration_s=cut)
            options = dict(model=str(model),folder=str(folder),scripts=str(root/"scripts"),config=cfg,seed=seed)
            if is_station:
                cfg.update(native_seed=seed,measurement_end_s=cut,alighters_per_second=0)
                options.update(unified=True,west_probability=0.5,action="usual")
                driver,env = "paper_b_station_native_sdk.py","STATION_JOB"
                products = ["station.mmdb","playback.mm","frames.csv","run_native.json"]
            else:
                cfg["warm_arrivals"] += settings.get("background_warm_arrivals",0)
                cfg.update(initial_viewers=24,post_arrivals=0)
                options.update(history_seed=seed,engine_seed=seed,arrival="even",dwell="short",control="two_way")
                driver,env = "paper_b_scenic_gorge_native_sdk.py","GORGE_JOB"
                products = ["gorge.mmdb","playback.mm","frames.csv","visitors.csv","population.csv"]
            run_native_job(folder,dict(options,mode="run"),products,root/"scripts"/driver,env)
            if not is_station:
                run_native_job(folder,dict(options,mode="audit"),["archive_counts.csv"],root/"scripts"/driver,env)
            frames = "frames.csv"  # Gorge audit reopens the database and verifies these live counts.
            database = site+".mmdb"
        if read(folder/"run_receipt.json")["simulation_threads"] != THREADS:
            raise ValueError("Native thread receipt differs from registration")
        with sqlite3.connect((folder/database).as_uri()+"?mode=ro",uri=True) as db:
            if db.execute("SELECT count(*) FROM Frames").fetchone()[0] < cut:
                raise ValueError("Missing native prefix")
        samples = camera_history(folder/frames,case,2)
        if any(t+settings["lag_s"]!=a or a>cut for t,a,_,_ in samples):
            raise ValueError("A camera sample is unavailable at the decision time")
        receipt = dict(history=history[0],site=site,model_sha256=sha(model),
                       database_sha256=read(folder/"run_files.json")[database],
                       samples_sha256=sha(folder/frames),simulation_threads=THREADS,until_s=cut)
        freeze(folder/"prefix.json",dict(receipt=receipt,samples=samples))
        return receipt,samples
