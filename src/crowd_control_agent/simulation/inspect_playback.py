"""Open unpacked native replay projects from their own directory in MassMotion 11."""
import json
import os
from pathlib import Path
import traceback


def check(job):
    import massmotion_11_0 as mm
    counts = []
    for filename in job["models"]:
        model = Path(filename)
        os.chdir(model.parent)
        project = mm.Project.open(str(model))
        try:
            run = project.get_simulation_run(job["playback"])
            dbname = Path(run.get_database_file_name())
            if not run.is_connected() or dbname.resolve() != model.with_suffix(".mmdb").resolve():
                raise ValueError("Project is not connected to the database beside it")
            db = mm.Database.open(str(dbname.resolve()))
            try:
                hz = db.get_frame_rate()
                frame = hz*job["cut_s"]-1
                population = len(db.get_frame_data(frame))
                if hz != project.get_frame_rate() or db.get_last_frame() <= frame or population == 0:
                    raise ValueError("The native replay does not span the occupied issue frame")
                counts.append(dict(hz=hz, last_frame=db.get_last_frame(), issue_population=population))
            finally:
                db.close()
        finally:
            project.close()
    return counts


if __name__ == "__main__":
    work = Path(os.environ["SUPPLEMENT_PLAYBACK_JOB"]).resolve()
    try:
        results = check(json.loads(work.read_bytes()))
        (work.parent/"checked.json").write_text(json.dumps(results), encoding="utf8")
        receipt = {"success": True}
    except Exception:
        receipt = {"success": False, "error": traceback.format_exc()}
    (work.parent/"probe_receipt.json").write_text(json.dumps(receipt), encoding="utf8")
