"""Resume interrupted native branches and verify only the registered T07–T09 studies."""
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path

from paper_b_pilot import ROOT, dump
from run_paper_b_bund_direction import load, run_one, sha
from run_paper_b_l3_blind_and_delivery import CONFIG as MECHANISM_CONFIG
from run_paper_b_l3_demand_action_cross import CONFIG as DEMAND_CONFIG


def jobs(config, phase, attempt):
    spec = load(config)
    out = ROOT/spec["output"]
    seal = load(out/"seal.json")
    assert sha(config)==seal["design" if phase=="demand" else "config"]
    dirs = ([out/"native"/seed for seed in seal["models"]] if phase=="demand" else
            [out/"native"/variant/seed for variant in seal["variants"] for seed in seal["models"]])
    all_branches = []
    pending = []
    for directory in dirs:
        report = load(directory/"manifest.json")
        assert report["effective_protocol"]==load(directory/"effective_config.json")
        assert all(sha(ROOT/k)==v for k,v in report["input_hashes"].items())
        for name in report["branches"]:
            path = Path(name)
            assert path.is_relative_to(directory)
            all_branches.append(path.parent)
            terminal = path.parent/"process_report.json"
            if terminal.is_file() and load(terminal)["exit_code"]==0 and load(path.parent/"run_report.json")["success"]:
                continue
            remainder = [p for p in path.parent.iterdir() if p!=path]
            if remainder:
                archive = directory/"interrupted"/attempt/path.parent.name
                archive.mkdir(parents=True,exist_ok=False)
                for partial in remainder:
                    shutil.move(partial,archive/partial.name)
            pending.append((directory,path))
    return out, all_branches, pending


def main():
    attempt = datetime.now().strftime("%Y%m%d_%H%M%S")
    configs = {"demand":DEMAND_CONFIG,"mechanisms":MECHANISM_CONFIG}
    specs = {phase:jobs(cfg,phase,attempt) for phase,cfg in configs.items()}
    out = specs["mechanisms"][0]
    totals = {phase:len(v[1]) for phase,v in specs.items()}
    complete = {phase:len(v[1])-len(v[2]) for phase,v in specs.items()}
    state = dict(attempt=attempt, phase="native", totals=totals, completed=complete)
    try:
        dump(out/"execution_status.json",state)
        with ThreadPoolExecutor(max_workers=9) as pool:
            pending={pool.submit(run_one,*job):phase for phase,v in specs.items() for job in v[2]}
            for future in as_completed(pending):
                future.result()
                complete[pending[future]]+=1
                dump(out/"execution_status.json",state)
        assert complete==totals
        for phase,(folder,_,_) in specs.items():
            state["phase"]="readback_"+phase
            dump(out/"execution_status.json",state)
            with (folder/("readback_"+attempt+".log")).open("w",encoding="utf-8") as log:
                subprocess.run([sys.executable,ROOT/"scripts/score_paper_b_l3_remaining_mechanisms.py",phase],
                               cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,check=True)
        state["phase"]="complete"
    except BaseException as error:
        state.update(phase="failed",error=repr(error))
        raise
    finally:
        dump(out/"execution_status.json",state)


if __name__=="__main__":
    main()
