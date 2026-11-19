"""Stage independently controlled T07 and T09 twins using the archived MassMotion model."""
import argparse
import random
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from shapely.geometry import box, shape
from scipy.spatial import cKDTree

from paper_b_observations import project
from paper_b_pilot import ROOT, dump
from run_paper_b_bund_direction import load, prepare, run_one, seed_floor, sha
from run_paper_b_l3_shared_service import unchanged


CONFIG = ROOT/"config/paper_b_l3_blind_and_delivery.json"


def blind_mask(cameras, points):
    mask = np.ones(len(points),dtype=bool)
    for camera in cameras:
        for height in (1.,1.65):
            for dx,dz in ((0,0),(.5,0),(-.5,0),(0,.5),(0,-.5)):
                mask &= ~project(camera,points+[dx,height,dz])[1]
    return mask


def relocate(run, model, count):
    visitors_path = run/"geometry/visitors.json"
    layout = load(run/"geometry/behavior_layout.json")
    visitors = load(visitors_path)
    xyz = np.array([v[1] for v in visitors])
    floor = next(f for f in layout["network"]["floors"] if f["name"]=="MainPlatform")
    bounds = shape(load(run/"geometry/research_areas.json")["areas"][0]["geometry"]).bounds
    region = box(-1e5,bounds[1],1e5,bounds[3])
    candidates = np.array(seed_floor(floor,region,dict(model,grid_spacing_m=.72,initial_per_level=8000),
                                     random.Random(model["seed"]+11)))
    cameras = load(ROOT/model["camera_config"])["cameras"]
    width = model["initial_per_level"]
    existing = cKDTree(xyz[width:][:,[0,2]])
    candidates = candidates[(existing.query(candidates[:,[0,2]])[0] >= .70) & blind_mask(cameras,candidates)]
    warm = model["warmup_requests"]["duration_s"]*model["warmup_requests"]["per_level_per_s"]
    eligible = np.flatnonzero(blind_mask(cameras,xyz[width+warm:]))+width+warm
    assert min(len(eligible),len(candidates))>=count
    # The fixed cuts do not use service outcomes. Swap mass between disjoint
    # end thirds of the available blind support at the decision history.
    split = np.median(candidates[:,2])
    sources = sorted((i for i in eligible if xyz[i,2] < split),key=lambda i:(xyz[i,2],i))[:count]
    targets = sorted((tuple(v) for v in candidates if v[2] > split),key=lambda p:(-p[2],p[0]))[:count]
    assert len(sources)==len(targets)==count
    approaches = {ch:layout["portals"][layout["events"]["channel_"+str(ch)]["high"]]["position"] for ch in model["channels"]}
    moves = []
    for i,new in zip(sources,targets,strict=True):
        old = visitors[i]
        ranked = sorted(approaches,key=lambda ch:(new[0]-approaches[ch][0])**2+(new[2]-approaches[ch][2])**2)
        moves.append(dict(index=int(i),before=old[1],after=list(new)))
        visitors[i] = [old[0],list(new),ranked,old[3]]
    return visitors, moves


def runtime_variant(source, variant, delay):
    text = source.read_text(encoding="utf-8")
    if variant=="response":
        old = "ready_at = max(t,cutoff+dwell) if offset>=0 else t"
        new = f"ready_at = max(t,cutoff+dwell) if offset>=0 else t\n                        if offset >= 0 and selected != preferred:\n                            ready_at += {delay}"
        # Install the native waiting-horizon check after task queues have drained.
        assert text.count(old)==1
        return text.replace(old,new)
    assert variant=="receiving"
    old = "waiting_for_dwell[ready_at].append((person,route))"
    assert text.count(old)==1
    text = text.replace(old,"waiting_for_dwell[ready_at].append((person,route,len(via)+1 if offset>=0 else None))")
    old = '''for person,route in waiting_for_dwell.pop(t,[]):
                person.clear_tasks()
                person.add_task_as_active(mm.SeekPortalTask(ports[route[0]], True))
                for name in route[1:]:
                    person.add_task_as_last(mm.SeekPortalTask(ports[name], True))'''
    new = f'''for person,route,landing_index in waiting_for_dwell.pop(t,[]):
                person.clear_tasks()
                person.add_task_as_active(mm.SeekPortalTask(ports[route[0]], True))
                for index,name in enumerate(route[1:], start=1):
                    person.add_task_as_last(mm.SeekPortalTask(ports[name], True))
                    if index == landing_index:
                        person.add_task_as_last(mm.WaitForDurationTask({delay}, mm.WaitStyle.stand_still()))
                        receiving_assigned += 1'''
    assert text.count(old)==1
    return (text.replace(old,new).replace("deferred_requests = 0","deferred_requests = 0\n    receiving_assigned = 0")
            .replace("deferred_requests=deferred_requests,","deferred_requests=deferred_requests, receiving_assigned=receiving_assigned,"))


def bind(run, preset, model, variant, spec):
    seal_path = run/"variant.json"
    if not seal_path.exists():
        prepare(run,preset)
        manifest_path = run/"manifest.json"
        manifest = load(manifest_path)
        if variant=="blind":
            visitors,moves = relocate(run,model,spec["shifted_people"])
            file = run/"geometry/visitors.json"
            dump(file,visitors)
            unchanged(run/"moves.json",moves)
        else:
            file = run/"source_snapshot/paper_b_bund_direction_sdk.py"
            delay = spec["response_delay_s"] if variant=="response" else spec["receiving_wait_s"]
            file.write_text(runtime_variant(file,variant,delay),encoding="utf-8")
        manifest["input_hashes"][str(file.relative_to(ROOT))] = sha(file)
        dump(manifest_path,manifest)
        unchanged(seal_path,dict(variant=variant,manifest=sha(manifest_path)))
    assert load(seal_path)==dict(variant=variant,manifest=sha(run/"manifest.json"))
    manifest = load(run/"manifest.json")
    assert all(sha(ROOT/p)==digest for p,digest in manifest["input_hashes"].items())
    assert model==manifest["effective_protocol"]==load(run/"effective_config.json")
    return [Path(p) for p in manifest["branches"]]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase",choices=["freeze","run"])
    args = parser.parse_args()
    spec = load(CONFIG)
    parent,out = (ROOT/spec[k] for k in ("parent","output"))
    variants=("blind","response","receiving")
    models={}
    for seed in spec["seeds"]:
        model=load(parent/"native"/seed/"ready/effective_config.json")
        assert model.pop("remaining_dwell_at_cutoff_s")=={"reference":0}
        models[seed]=model
    snapshot=dict(config=sha(CONFIG),code=sha(Path(__file__)),parent=sha(parent/"verification.json"),
                  sdk=sha(ROOT/"scripts/paper_b_bund_direction_sdk.py"),models=models,variants=list(variants))
    if args.phase=="freeze":
        assert not (out/"native").exists()
        unchanged(out/"seal.json",snapshot)
        return
    assert load(out/"seal.json")==snapshot
    jobs=[]
    for variant in variants:
        for seed, model in models.items():
            preset=out/"presets"/(seed+".json")
            unchanged(preset,model)
            run=out/"native"/variant/seed
            for path in bind(run,preset,model,variant,spec):
                done=path.parent/"process_report.json"
                if done.is_file():
                    assert load(done)["exit_code"]==0 and load(path.parent/"run_report.json")["success"]
                else:
                    jobs.append((run,path))
    with ThreadPoolExecutor(max_workers=3) as pool:
        for future in [pool.submit(run_one,*job) for job in jobs]:
            future.result()


if __name__=="__main__":
    main()
