"""Build in a fresh repository-local bank, or finish auditing an existing build."""
import argparse
import os
from pathlib import Path
import subprocess
import sys

from package_paper_b_scene_bank import package, read
from paper_b_pilot import CONSOLE, ROOT
from summarize_paper_b_bund_direction import command, restore_camera_rounding


def run(base, field_python, blender, audit_only):
    scripts=ROOT/"scripts"
    if not audit_only:
        base.mkdir(parents=True,exist_ok=False)
        for level,runner,preset in [
            ("L0","build_paper_b_analytic_scenes.py","analytic"),
            ("L1","run_paper_b_service_allocation.py","l1"),
            ("L2","run_paper_b_service_allocation.py","l2"),
            ("L3","run_paper_b_bund_direction.py","bund"),
            ("L4","build_paper_b_field_days.py","field")]:
            cfg=ROOT/"config"/("paper_b_scene_bank_"+preset+".json")
            args=[cfg,base/level] if level in ("L0","L4") else [base/level,"--config",cfg]
            subprocess.run([field_python if level=="L4" else sys.executable,scripts/runner,*args],check=True,cwd=ROOT)
    bootstrap=CONSOLE.parent/"Examples/Journey_Simple.mm"
    for level in ("L1","L2"):
        d=base/level
        cmd=[CONSOLE,"--project",bootstrap,"--scriptfile",scripts/"verify_paper_b_service_replays_sdk.py"]
        audit=read(d/"replay_verification.json") if (d/"replay_verification.json").is_file() else {}
        if not audit.get("success") or not all("public_archive_sha256" in row for row in audit["branches"]):
            command(cmd,d/"replay_check.log",dict(os.environ,PAPER_B_ALLOCATION_AUDIT=str(d)))
    d=base/"L3"
    cfg=read(d/"effective_config.json")
    if not (d/"visibility/report.json").is_file() or read(d/"visibility/report.json")["status"]!="complete":
        command([blender,"--background","--threads","4","--python-exit-code","1","--python",
                 scripts/"paper_b_visibility_blender.py","--","--experiment",d],d/"visibility.log")
    restore_camera_rounding(d,[Path(p).parent for p in read(d/"manifest.json")["branches"]],cfg)
    command([CONSOLE,"--project",bootstrap,"--scriptfile",scripts/"verify_paper_b_replays_sdk.py"],
            d/"replay_check.log",dict(os.environ,BUND_REPO=str(ROOT),PAPER_B_EXPERIMENT=str(d)))
    package(base)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("bank",type=Path)
    p.add_argument("--audit-existing",action="store_true",help="Audit completed native runs without rerunning them")
    p.add_argument("--field-python",default="D:/CrowdSTForecast/.venv/Scripts/python.exe")
    p.add_argument("--blender",default="G:/Blender/blender.exe")
    a=p.parse_args()
    run(a.bank.resolve(),a.field_python,a.blender,a.audit_existing)
