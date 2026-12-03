"""Independent field signature from the official MassMotion SDK, for offline frame scoring."""
import hashlib
import json
import os
from pathlib import Path
import struct
import traceback


def signatures(branch):
    import massmotion_11_0 as mm
    db = mm.Database.open(branch["database"])
    try:
        result = {}
        for frame in branch["sample_frames"]:
            rows = []
            for agent in db.get_frame_data(frame):
                p = agent.get_position()
                rows.append((agent.get_agent_id(), p.get_x(), p.get_y(), p.get_z(), agent.get_speed()))
            result[str(frame)] = hashlib.sha256(b"".join(struct.pack("<i4f", *r) for r in sorted(rows))).hexdigest()
        return result
    finally:
        db.close()


if __name__ == "__main__":
    path = Path(os.environ["DECISION_SDK_FRAMES"])
    try:
        job = json.loads(path.read_bytes())
        result = {b["sha"]: signatures(b) for b in job["branches"]}
        (path.parent/"frames.json").write_text(json.dumps(result), "utf8")
        receipt = {"success":True}
    except Exception:
        receipt = {"success":False,"error":traceback.format_exc()}
    (path.parent/"probe_receipt.json").write_text(json.dumps(receipt), "utf8")
