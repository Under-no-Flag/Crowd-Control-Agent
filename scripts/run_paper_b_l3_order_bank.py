"""Run paired post-issue application orders in the original Bund microsimulator."""
import argparse
import shutil
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from paper_b_pilot import ROOT,sha
from run_paper_b_bund_direction import load
from run_paper_b_l3_service_factorial import execute
from run_paper_b_l3_shared_service import unchanged


SPEC=ROOT/"config/paper_b_l3_full_validation.json"


def paths():
    full=load(SPEC)
    panel=load(ROOT/full["factorial"])
    return full,panel,ROOT/panel["out"]/"full",Path(panel["native"])/"full"


def native_source():
    # Extend the pinned legacy entry point without modifying its registered bytes.
    path=ROOT/"scripts/paper_b_bund_direction_sdk.py"
    source=path.read_text(encoding="utf8")
    marker='            in_control = 0 <= offset < cfg["control_s"]'
    if source.count(marker)!=1:
        raise ValueError("Legacy SDK entry point changed")
    return source.replace(marker,'''            if offset == 0:
                import random
                order_rng = random.Random(cfg["postcutoff_order"])
                for side in range(2):
                    start = next_request[side]
                    stop = (side+1)*width
                    indices = list(range(start,stop))
                    order_rng.shuffle(indices)
                    agents[start:stop] = [agents[i] for i in indices]
                    seeds[start:stop] = [seeds[i] for i in indices]
'''+marker)


def prepare(phase):
    full,panel,out,raw=paths()
    out.mkdir(parents=True,exist_ok=True)
    parent=ROOT/full["work_panel"]
    src=native_source()
    assets=["geometry/visitors.json","geometry/behavior_layout.json"]
    roles={"search":full["search_orders"],"confirmation":full["confirmation_orders"],"reference":[full["reference_order"]]}
    if len({o for v in roles.values() for o in v})!=sum(map(len,roles.values())):
        raise ValueError("Orders overlap")
    reference=phase=="reference"
    if reference and not (out/"decision_seal.json").is_file():
        raise RuntimeError("Reference opens only after decision freeze")
    histories=full["prospective_histories"] if reference else [full["working_template"]]
    tasks=[]
    periods=["reference"] if reference else ["search","confirmation"]
    for h in histories:
        base=(ROOT/panel["dwell_panel"]/"native"/h/"ready") if reference else parent/h
        for role in periods:
            for order in roles[role]:
                for world in full["worlds"]:
                    folder=raw/role/h/str(order)/world
                    cfg=load(base/"effective_config.json")
                    alt=world=="both"
                    history_cfg=load(ROOT/"config/paper_b_l3_demand_action_cross.json")
                    cfg.update(postcutoff_order=order,world_first_rates_up_down={"reference":history_cfg["alternate_rates" if alt else "baseline_rates"]},
                               remaining_dwell_at_cutoff_s={"reference":30 if alt else 0})
                    unchanged(folder/"effective_config.json",cfg)
                    for name in assets:
                        dest=folder/name
                        dest.parent.mkdir(parents=True,exist_ok=True)
                        if not dest.exists():
                            shutil.copyfile(base/name,dest)
                        if sha(dest)!=sha(base/name):
                            raise ValueError("Changed input "+str(dest))
                    script=folder/"source_snapshot/paper_b_bund_direction_sdk.py"
                    script.parent.mkdir(exist_ok=True)
                    if not script.exists():
                        script.write_text(src,encoding="utf8")
                    if script.read_text(encoding="utf8")!=src:
                        raise ValueError("Native adapter changed")
                    for a in panel["actions"]:
                        path=folder/"reference"/a/"run_config.json"
                        unchanged(path,dict(output_dir=str(path.parent),t0_s=cfg["cutoff_s"],history_s=cfg["history_s"],world="reference",control=a))
                        tasks.append((folder,path))
    return tasks


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("phase",choices=["work","reference"])
    parser.add_argument("--workers",type=int,default=6)
    args=parser.parse_args()
    tasks=prepare(args.phase)
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        list(pool.map(execute,tasks))
