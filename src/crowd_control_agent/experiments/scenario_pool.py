"""Construct history-conditioned inputs. No performance outcome enters enrollment."""
from collections import Counter
from itertools import product
import json
import math
from pathlib import Path
import random
from tempfile import NamedTemporaryFile
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from ..provenance import digest, freeze, read, sha
from crowd_control_agent.csv_output import csv_rows
from ..observations.scenario_flows import counts as transect_counts, verify_counts
from ..simulation.comparison import camera_history
from ..simulation.scenario_outages import new_outages, verify_outage_prefix
from ..simulation.scenario_prefix import native_folder
from .scenario_cell import arrivals, control_schedule, hidden_groups


def domain(settings, forecast):
    """Interpolate stock and clustering envelopes from the published demand forecast."""
    lo,hi = settings["lower_load_forecast"],settings["upper_load_forecast"]
    weight = max(0,min(1,(forecast-lo)/(hi-lo)))
    bounds = {}
    for name,(a,b) in settings["features"].items():
        x,y = settings["lower_load_bounds"].get(name,[a,b])
        bounds[name] = [x+weight*(a-x),y+weight*(b-y)]
    return bounds


def state(coords, bounds, integers):
    result = {}
    for (name,(lo,hi)),unit in zip(bounds.items(),coords,strict=True):
        if name in integers:
            start,end = math.ceil(lo),math.floor(hi)
            result[name] = min(end,start+int(unit*(end-start+1)))
        else:
            result[name] = round(lo+unit*(hi-lo),6)
    return result


def pool(settings, bounds, size, seed):
    """Latin hypercube interior plus matched high/low one-factor boundary pairs."""
    rng = random.Random(seed)
    dims = len(bounds)
    interior = size-2*dims
    if interior<=0:
        raise ValueError("Pool too small for registered boundaries")
    cols = []
    for _ in bounds:
        col = [(i+rng.random())/interior for i in range(interior)]
        rng.shuffle(col)
        cols.append(col)
    coords = list(zip(*cols,strict=True))
    for index in range(dims):
        for endpoint in (0,1):
            point = [0.5]*dims
            point[index] = endpoint
            coords.append(point)
    rows = [state(values,bounds,settings["integer_features"]) for values in coords]
    if len({digest(row) for row in rows})!=size:
        raise ValueError("Colliding physical candidates")
    return rows


def packets(samples, issue, biases):
    if any(int(t)>int(available) or int(available)>issue or int(count)<0 for t,available,_,count in samples):
        raise ValueError("Invalid public observation")
    # Keep one physical history, expose alternative observation channels separately.
    # The local positive pulse lasts two sampling times at the busiest camera.
    sensor = max(sorted({r[2] for r in samples}),key=lambda s:sum(r[3] for r in samples if r[2]==s))
    center = max((r for r in samples if r[2]==sensor),key=lambda r:r[3])[0]
    def perturb(value,bias):
        return math.floor(value*(1+bias)+.5)
    variants = {f"bias_{bias:+.2f}":[perturb(r[3],bias) for r in samples] for bias in biases}
    variants["local_positive_pulse"] = [
        perturb(n,.15) if s==sensor and center-2<=t<=center else n for t,_,s,n in samples]
    return dict(columns=["observed_s","available_s","camera","people"],clean=samples,
                observed_people=variants,pulse_camera=sensor,pulse_peak_s=center)


def validation(protocol, reference):
    if protocol["pool_size"]!=96 or protocol["evaluation_orders"]!=5:
        raise ValueError("Unexpected paper protocol size")
    if protocol["sample_period_s"]!=2 or set(protocol["sites"])!={"station","gorge","bund_waterfront"}:
        raise ValueError("Unregistered camera interval or site")
    ids, seeds, orders = set(),set(),set()
    groups = {}
    for i,(site,spec) in enumerate(protocol["sites"].items()):
        pairs = [spec["target_pair"],*spec.get("additional_pairs",[])]
        alternatives = {action["id"] for action in spec["actions"] if action["id"]!="u0"}
        if spec["crossing_axis"] not in spec["features"] or any(
                len(pair)!=2 or len(set(pair))!=2 or not set(pair)<=alternatives for pair in pairs):
            raise ValueError("Invalid pair of alternative measures")
        if [a["id"] for a in spec["actions"]] != [f"u{n}" for n in range(6)]:
            raise ValueError("Expected six registered, ordered control IDs")
        counts = Counter((r[1],r[2]) for r in spec["cases"])
        if (not 2<=counts["calibration","0"]<=3 or counts["test","0"]!=4 or counts["test","III"]!=4 or
                counts["diagnostic","grid"]!=int(site in protocol["grid"]["sites"])):
            raise ValueError("Missing supplement histories")
        for j,(tag,split,_,_,_) in enumerate(spec["cases"]):
            h = reference["history_seed_base"]+i*100+j
            base = reference["evaluation_order_base"] if split=="test" else reference["calibration_order_base"]
            reps = set(range(base+i*200+j*10,base+i*200+j*10+protocol["evaluation_orders"]))
            if tag in ids or h in seeds or reps & orders:
                raise ValueError("Duplicate history or random stream")
            ids.add(tag)
            seeds.add(h)
            orders.update(reps)
        groups[site] = {"/".join(k):v for k,v in counts.items()}
    for _,h,seed,base,_ in new_outages(reference):
        reps = set(range(base,base+5))
        if h[0] in ids or seed in seeds or reps & orders:
            raise ValueError("Overlapping OOD enrollment")
        ids.add(h[0])
        seeds.add(seed)
        orders.update(reps)
    if seeds & orders:
        raise ValueError("History and future seeds overlap")
    return groups


def archived_repair(archive, root, reference, site):
    release = archive/reference["repair_release"]
    if sha(release)!=reference["repair_release_sha256"]:
        raise ValueError("Different archived repair release")
    screens = read(release)["screens"]
    histories = read(root/reference["repair_parent"])["histories"]
    for i,(seed,order) in enumerate(histories,1):
        screen = f"independent/repair/h{i:02}r0"
        rec = screens[screen]["early"]["outcomes"][0]
        rows = read(release.parent/screen/"summary.json")["measured"]["early"]
        row, = [r for r in rows if r["world"]==rec["world"]]
        folder = Path(row["baseline_folder"])
        if not folder.exists():
            folder = archive/"bund_common_control_20261130_v1"/screen/f"w{rec['world']:02}"/"routine"
        if (sha(folder/"waterfront.mmdb")!=rec["baseline_database"] or
                sha(folder/"archive_counts.csv")!=read(folder/"audit_files.json")["archive_counts.csv"]):
            raise ValueError("Different archived repair prefix")
        case = dict(cut=site["issue_s"],lag=site["lag_s"],visible=site["visible"])
        tag = f"br{i:02}"
        yield [tag,"ood","repair",0.4,320],seed,order,folder,dict(
            samples=camera_history(folder/"archive_counts.csv",case,2),
            receipt=dict(site="bund_waterfront",history=tag,database_sha256=rec["baseline_database"],
                         samples_sha256=sha(folder/"archive_counts.csv"),archived_screen=screen))


def write_bank(path, entries):
    path.parent.mkdir(parents=True,exist_ok=True)
    with NamedTemporaryFile(dir=path.parent,delete=False) as file:
        temporary = Path(file.name)
    try:
        with ZipFile(temporary,"w") as archive:
            for key,value in sorted(entries.items()):
                entry = ZipInfo(key+".json",date_time=(2026,12,3,0,0,0))
                archive.writestr(entry,json.dumps(value,ensure_ascii=False,separators=(",",":"),allow_nan=False),
                                 compress_type=ZIP_DEFLATED)
        if path.exists() and sha(path)!=sha(temporary):
            raise ValueError(f"Different registered bank at {path}")
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def validate_inputs(public, private):
    checked = grid_controls = 0
    for task,packet in public.items():
        site = packet["site"]
        for w in [*packet["candidates"],private[task]["reference_world"]]:
            bins = arrivals(site,packet,w,0)
            total = round(packet["forecast"]["count"]*w["arrival_multiplier"])*(3 if site=="station" else 1)
            if sum(n for _,n in bins)!=total or any(t<packet["issue_s"] or n<0 for t,n in bins):
                raise ValueError("Lost boundary demand in "+task)
            hidden = hidden_groups(site,w)
            if site=="bund_waterfront":
                upper = sum(hidden["upper_queues"].values())
                if (sum(hidden["free_platform"].values())+upper!=hidden["platform_total"] or
                    sum(hidden["lower_queues"].values())+upper!=hidden["queue56_total"]):
                    raise ValueError("Hidden queue counted twice")
            checked += 1
        for cell in packet.get("parameter_grid",{}).get("treatments",[]):
            schedule = control_schedule(cell,packet["issue_s"],packet["evaluation_end_s"])
            if sum(schedule["max_admissions_by_second"])!=cell["rate_people_min"]*cell["duration_s"]//60:
                raise ValueError("Rate-duration grid does not conserve admission quotas")
            grid_controls += 1
    return dict(demand_and_initialization_inputs=checked,grid_treatments=grid_controls)


def register(root,store,preset,protocol,reference,stage):
    counts = validation(protocol,reference)
    grid = protocol["grid"]
    treatments = [dict(rate_people_min=c,duration_s=t) for c,t in product(grid["rate_people_min"],grid["duration_s"])]
    if len({tuple(cell.values()) for cell in treatments})!=35:
        raise ValueError("Incomplete control grid")
    plan = dict(id=preset["id"],histories=counts,candidates=protocol["pool_size"],grid_per_site=len(treatments),
                repair_tasks=len(reference["new_repair_histories"])+len(read(root/reference["repair_parent"])["histories"]),
                station_outages=len(reference["station_outages"]))
    if stage=="plan":
        return plan
    geometry = read(store/"models/identity.json")
    if any(sha(store/"models"/(name+".mm"))!=val for name,val in geometry.items()):
        raise ValueError("Changed OOD geometry")
    cases = []
    for i,(site,settings) in enumerate(protocol["sites"].items()):
        for j,row in enumerate(settings["cases"]):
            seq = reference["evaluation_order_base"] if row[1]=="test" else reference["calibration_order_base"]
            cases.append((site,row,reference["history_seed_base"]+100*i+j,seq+200*i+10*j,
                          read(native_folder(store,settings,row[0])/"prefix.json"),None))
    for site,row,seed,order,model in new_outages(reference):
        cases.append((site,row,seed,order,read(store/"native"/row[0]/"prefix.json"),model))
    old_folders = {}
    for row,seed,order,folder,packet in archived_repair(store.parent,root,reference,protocol["sites"]["bund_waterfront"]):
        old_folders[row[0]] = folder
        cases.append(("bund_waterfront",row,seed,order,packet,"bund_routine"))
    public,private,geometries = {},{},{}
    for i,(site,row,seed,order,record,model) in enumerate(cases):
        tag,split,target,load,forecast = row
        settings = protocol["sites"][site]
        receipt = record["receipt"]
        if receipt["history"]!=tag or receipt["site"]!=site:
            raise ValueError("Mislinked public prefix")
        bounds = domain(settings,forecast)
        bank = pool(settings,bounds,protocol["pool_size"],reference["pool_seed_base"]+i)
        draw = random.Random(reference["hidden_draw_seed_base"]+i)
        truth = state([draw.random() for _ in bounds],bounds,settings["integer_features"])
        if truth in bank:
            raise ValueError("Truth draw overlaps search pool")
        key = f"{split}/{site}/{tag}"
        packet = packets(record["samples"],settings["issue_s"],protocol["sensor_bias"])
        folder = old_folders.get(tag,native_folder(store,settings,tag))
        native = read(folder/"run_job.json")["config"]
        if native["history_seed"]!=seed:
            raise ValueError("Independent history seed differs from the native job")
        camera_file = folder/("archive_counts.csv" if site=="bund_waterfront" else "frames.csv")
        case = dict(cut=settings["issue_s"],lag=settings["lag_s"],visible=settings["visible"])
        if (sha(camera_file)!=receipt["samples_sha256"] or
                camera_history(camera_file,case,protocol["sample_period_s"])!=record["samples"]):
            raise ValueError("Published camera counts differ from the sealed source")
        verify_counts(folder,site,receipt,record["samples"])
        if model:
            receipt = {**receipt,"network_check":verify_outage_prefix(folder,model,reference["station_outages"],seed)}
        packet["directional_flow"] = transect_counts(folder,site,
            {v[0] for v in record["samples"]},settings["lag_s"],protocol["sample_period_s"])
        actions = settings["actions"]
        if target=="repair":
            actions = [dict(id=k,model_sha256=geometry["bund_"+k],permission_s=120,
                            stair6_first_open_s=300 if k=="routine" else 120,
                            ramp7="up_only" if k=="early_directional" else "two_way",
                            direction_window_s=[120,210] if k=="early_directional" else None)
                       for k in ("routine","early","early_directional")]
        public[key] = dict(history_id=tag,site=site,issue_s=settings["issue_s"],evaluation_end_s=settings["end_s"],
                           observations=packet,forecast={"count":forecast,"unit":settings["forecast_unit"]},
                           candidate_bounds=bounds,candidates=bank,actions=actions)
        if target=="grid":
            public[key]["parameter_grid"] = dict(facility="EntryGate" if site=="gorge" else "ramp7",
                                                 rates_as="people_per_minute",
                                                 quota_scope="inbound" if site=="gorge" else "both_directions_combined",
                                                 queue_discipline="first_arrival_then_agent_id",
                                                 start_s=settings["issue_s"],
                                                 treatments=treatments,baseline_action="u0")
        if model:
            public[key]["network_change"] = model
            geometries[tag] = model
        private[key] = dict(target_stratum=target,classification="pending_native_qualification",
                            history_seed=seed,reference_orders=list(range(order,order+5)),native_prefix=receipt,
                            reference_world=truth,prefix_load=native[settings["history_load"]],public_sha256=digest(public[key]))
        if target=="III":
            private[key].update(target_pair=settings["target_pair"],crossing_axis=settings["crossing_axis"])
            if "additional_pairs" in settings:
                private[key]["additional_pairs"] = settings["additional_pairs"]
            axis = list(bounds).index(settings["crossing_axis"])
            private[key]["matched_boundary_candidates"] = [len(bank)-2*len(bounds)+2*axis+d for d in (0,1)]
        if model and site=="station":
            side,width,_,_ = next(v for v in reference["station_outages"] if v[2]==seed)
            public[key]["network_change"] = dict(model=model,model_sha256=geometry[model],
                affected_native_object=side.title()+"Stair",width_m=width,nominal_mesh_width_m=5,
                effective_from_s=0)
            private[key]["public_sha256"] = digest(public[key])
        if receipt.get("archived_screen"):
            private[key]["historical_evidence"] = dict(release_sha256=reference["repair_release_sha256"],
                                                       orders=[order,order+1],menu=["routine","early"],
                                                       scope="archived eight worlds only")
    if len({e["native_prefix"]["database_sha256"] for e in private.values()})!=len(private):
        raise ValueError("A physical history was repeated")
    all_orders = [v for e in private.values() for v in e["reference_orders"]]
    history_seeds = {e["history_seed"] for e in private.values()}
    if len(set(all_orders))!=len(all_orders) or len(history_seeds)!=len(cases) or history_seeds & set(all_orders):
        raise ValueError("Reference orders overlap")
    checks = validate_inputs(public,private)
    unique_observations = {}
    for site in protocol["sites"]:
        groups = {split:{digest(p["observations"]["clean"]) for k,p in public.items()
                         if k.startswith(f"{split}/{site}/")} for split in ("calibration","test")}
        unique_observations[site] = dict(calibration=len(groups["calibration"]),test=len(groups["test"]),
                                         shared=len(groups["calibration"] & groups["test"]))
    out = store/"registration"
    write_bank(out/"public.zip",public)
    write_bank(out/"reference.zip",private)
    index = []
    for key,p in public.items():
        split,site,history = key.split("/")
        observation = p["observations"]
        native_counts = [r[3] for r in observation["clean"]]
        noisy = observation["observed_people"]
        index.append(dict(split=split,site=site,history=history,design_target=private[key]["target_stratum"],
                          qualification=private[key]["classification"],issue_s=p["issue_s"],
                          latest_observed_s=max(r[0] for r in observation["clean"]),camera_counts=len(native_counts),
                          fields_changed_positive15=sum(a!=b for a,b in zip(native_counts,noisy["bias_+0.15"],strict=True)),
                          fields_changed_pulse=sum(a!=b for a,b in zip(native_counts,noisy["local_positive_pulse"],strict=True)),
                          candidates=len(p["candidates"]),menu_size=len(p["actions"]),database_sha256=private[key]["native_prefix"]["database_sha256"]))
    csv_rows(out/"index.csv", index)
    manifest = dict(**plan,physical_histories=len(cases),candidate_rows=sum(len(v["candidates"]) for v in public.values()),
                    public_sha256=sha(out/"public.zip"),reference_sha256=sha(out/"reference.zip"),
                    case_index_sha256=sha(out/"index.csv"),
                    model_sha256=geometry,network_changes=geometries,distinct_count_prefixes=unique_observations,
                    input_checks=checks,
                    inputs={p:digest(read(root/p)) for p in (preset["protocol"],preset["holdout"],
                            reference["repair_parent"],protocol["parent_protocol"])},
                    input_digest="SHA-256 of canonical JSON",paper_revision="3ba8634",
                    source_sha256={p:sha(root/"src/crowd_control_agent"/p) for p in (
                        "experiments/scenario_supplement.py","experiments/scenario_pool.py",
                        "experiments/scenario_cell.py","simulation/scenario_outages.py",
                        "simulation/scenario_prefix.py","observations/scenario_flows.py")},
                    results="input_registration_only")
    freeze(out/"manifest.json",manifest)
    return dict(histories=len(cases),output=str(out),public_sha256=manifest["public_sha256"])
