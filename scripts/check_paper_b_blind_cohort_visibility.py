"""Check the selected cohort against the predecision camera in archived MassMotion frames."""
import json
import os
from pathlib import Path


def camera_history(request):
    import massmotion_11_0 as mm
    path=Path(os.environ["PAPER_B_BLIND_VISIBILITY_REQUEST"])
    result={}
    for history, source in request.items():
        db=mm.Database.open(source["database"])
        try:
            covered=set()
            active_at_issue=set()
            for frame in range(source["cutoff_s"]):
                for person in db.get_frame_data(frame):
                    if abs(person.get_position().get_x()) <= 20:
                        covered.add(person.get_agent_id())
                    if frame==source["cutoff_s"]-1:
                        active_at_issue.add(person.get_agent_id())
        finally:
            db.close()
        result[history]={"observed_agent_ids":sorted(covered),"active_at_issue":sorted(active_at_issue)}
    path.with_suffix(".response.json").write_text(json.dumps(result),encoding="utf8")


def verify(phase):
    from build_paper_b_blind_cohort import OUT, NATIVE
    from build_paper_b_residual_bank import publish
    from paper_b_pilot import ROOT, CONSOLE, sha
    from experiment_paper_b_baselines import load
    from summarize_paper_b_bund_direction import command
    study=load(OUT/"study.json")
    events={e:dict(history_seed=v["history_seed"],order_seeds=v["orders"],
                   role="anchor" if study["public_history_role"][e]=="anchor" else "new") for e,v in study["events"].items()}
    publish(OUT/"reference_events.json",dict(study_sha256=sha(OUT/"study.json"),reference_events=events))
    if phase=="events":
        return
    rows=[]
    for role in ("search","confirmation","reference"):
        rows.extend(load(OUT/(role+".json"))["rows"])
    task={}
    for r in rows:
        key=r["full_history_sha256"]
        task.setdefault(key,dict(database=r["database"],cutoff_s=load(Path(r["config_path"]))["cutoff_s"]))
    path=NATIVE/"predecision_camera_audit.json"
    publish(path, task)
    if not path.with_suffix(".response.json").is_file():
        command([CONSOLE,"--project",CONSOLE.parent/"Examples/Journey_Simple.mm","--scriptfile",Path(__file__).resolve()],
                path.with_suffix(".log"),dict(os.environ,PAPER_B_BLIND_VISIBILITY_REQUEST=str(path)))
    response=load(path.with_suffix(".response.json"))
    checks=[]
    for r in rows:
        ledger=Path(r["cohort_ledger"])
        if sha(ledger)!=r["cohort_sha256"]:
            raise ValueError("Changed cohort identity ledger")
        ids={entry[0] for entry in load(ledger)["agents"]}
        history=response[r["full_history_sha256"]]
        if not ids<=set(history["active_at_issue"]):
            raise ValueError("Blind visitor absent at issue")
        checks.append(dict(event=r.get("event"),role=r["role"],world=r["world"],action=r["action"],order=r["order_seed"],
                           selected=len(ids),observed_before_issue=len(ids.intersection(history["observed_agent_ids"]))))
    publish(OUT/"cohort_visibility.json",dict(reader_sha256=sha(Path(__file__)),native_frames=[1,81],
        distinct_full_histories=len(task),cells=checks,
        max_visible_in_cohort=max(r["observed_before_issue"] for r in checks),source=sha(path.with_suffix(".response.json"))))
    print("Population trajectories checked",len(rows),max(r["observed_before_issue"] for r in checks),flush=True)


if "PAPER_B_BLIND_VISIBILITY_REQUEST" in os.environ:
    camera_history(json.loads(Path(os.environ["PAPER_B_BLIND_VISIBILITY_REQUEST"]).read_text(encoding="utf8")))
elif __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=["events","visibility"])
    verify(parser.parse_args().phase)
