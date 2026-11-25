"""Prospective comparison on two new pre-decision histories with the same mobile post."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import shutil

from run_paper_b_station_receivers import MODEL, PRESET, ROOT, folder, read, register, run_console, score, sha, validate, write

EXTENSION = ROOT/"config/paper_b_station_sustained.json"


def freeze(path, data):
    if path.exists():
        if read(path)!=data:
            raise ValueError(f"Frozen inputs changed at {path}")
    else:
        write(path,data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--workers",type=int,default=3)
    args = parser.parse_args()
    root = args.out.resolve()
    root.mkdir(parents=True,exist_ok=True)
    base, follow = read(PRESET), read(EXTENSION)
    validate(base)
    if (follow["actions"]!=["usual","field_dispatch","sustained_dispatch"] or
        set(follow["design"]["seeds"]) & set(follow["reference"]["seeds"]) or
        set(base["reference"]["seeds"]) & set(follow["reference"]["seeds"])):
        raise ValueError("Invalid follow-up panel")
    freeze(root/"protocol.json",{"preset":follow,"base":sha(PRESET),"script":sha(Path(__file__)),"extension":sha(EXTENSION),
                                 "model":sha(MODEL),"screen":base["screen"]})
    configs = {}
    for hist in follow["histories"]:
        h = root/hist["id"]
        h.mkdir(exist_ok=True)
        if not (h/"station.mm").exists():
            shutil.copyfile(MODEL,h/"station.mm")
        if sha(h/"station.mm")!=sha(MODEL):
            raise ValueError("Station geometry changed")
        cfg = {**base,**{k:follow[k] for k in ("actions","design","reference")},
               "id":follow["id"]+"_"+hist["id"],"history_seed":hist["history_seed"],"native_seed":hist["native_seed"]}
        register(h,cfg)
        configs[hist["id"]] = cfg
    for phase in ("design","reference"):
        tasks = [(name,seed,p,a) for name,cfg in configs.items() for seed in cfg[phase]["seeds"]
                 for p in cfg[phase]["west_probabilities"] for a in cfg["actions"]]
        def run(task):
            name,seed,p,action = task
            h = root/name
            directory = folder(h,phase,seed,p,action)
            run_console(h,configs[name],directory,"run",seed=seed,west_probability=p,action=action)
            return task
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            for cell in pool.map(run,tasks):
                print(phase,*cell,flush=True)
        summaries = {name:score(root/name,cfg,phase) for name,cfg in configs.items()}
        if len({s["public_sha256"] for s in summaries.values()})!=len(configs):
            raise ValueError("Expected distinct camera histories")
        if phase=="design":
            freeze(root/"decisions.json",{n:{"common":s["common"],"public":s["public_sha256"],
                                            "scores":sha(root/n/"design_scores.json")} for n,s in summaries.items()})
        else:
            sealed = read(root/"decisions.json")
            if any(s["public_sha256"]!=sealed[n]["public"] or sha(root/n/"design_scores.json")!=sealed[n]["scores"] for n,s in summaries.items()):
                raise ValueError("Reference history or sealed design changed")
    def verify(cell):
        directory = cell.parent
        name = directory.relative_to(root).parts[0]
        return {"cell":str(directory.relative_to(root)),**run_console(root/name,configs[name],directory,"sensors")}
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        checks = list(pool.map(verify,sorted(root.glob("*/**/run_native.json"))))
    write(root/"sensors.json",checks)


if __name__=="__main__":
    main()
