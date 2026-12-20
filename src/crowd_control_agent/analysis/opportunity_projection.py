"""Read only two development cache trees. This projection does not call any simulator."""

import hashlib
import json
import lzma
from pathlib import Path


def extract(root, seeds):
    from crowd_control_agent.provenance import digest, read

    def checked(path, field):
        doc = read(path)
        key = doc.pop(field)
        if digest(doc) != key:
            raise ValueError(f"Changed input {path}")
        return doc, key

    projected = {}
    for scene in ("fzm", "itw"):
        folder = Path(root) / f"{scene}_ta_val_search"
        identity = digest(read(folder / "cache_registration.json"))
        truthpath = folder.parent / f"{scene}_ta_val_truth/truth_evaluation.json"
        truth = read(truthpath)
        truth_hashes = {
            h: truth["results"][h]["truth_state_sha256"] for h in seeds[scene]
        }
        data = projected[scene] = dict(
            registration=identity,
            truth_index=hashlib.sha256(truthpath.read_bytes()).hexdigest(),
            truth_hashes=truth_hashes,
            mode=truth["truth_state_mode"],
            seals={},
            cells={},
        )
        for track in ("n15", "n00"):
            track_seals = data["seals"][track] = {}
            for label in (
                "u0",
                "B1",
                "B2",
                "B3",
                "B4",
                "B6",
                "B7",
                "Ours-v2.2",
                "Ours-v3-hier",
            ):
                seal, checksum = checked(
                    folder / "seals" / track / f"{label}.seal.json", "seal_sha256"
                )
                if seal["label"] != label or seal["noise_tag"] != track:
                    raise ValueError(label)
                items = []
                for r in seal["decisions"]:
                    q = r["queries_used"]
                    if (
                        q != len(r["paid_keys"])
                        or q > r["budget"]
                        or r["eval_order_leaks"]
                        or r["cert_order_leaks"]
                    ):
                        raise ValueError("Bad billing")
                    items.append([r["history_id"], r["budget"], q])
                track_seals[label] = [checksum, items]
            cells = data["cells"][track] = {}
            for h, streams in seeds[scene].items():
                cells[h] = []
                for i, seed in enumerate(streams):
                    for p in sorted(
                        (folder / "cache" / track / h / f"s{seed}").glob("w*.json")
                    ):
                        x, _ = checked(p, "cell_sha256")
                        if (
                            x["history_id"],
                            x["noise_tag"],
                            x["seed"],
                            x["registration"],
                            x["simulation_threads"],
                        ) != (h, track, seed, identity, 1):
                            raise ValueError("Wrong cell")
                        w, a = x["world_index"], x["action"]
                        if p.name != f"w{w}_{a}.json":
                            raise ValueError("Wrong cell label")
                        channels = [
                            [
                                row[k]
                                for k in (
                                    "facility",
                                    "metric",
                                    "value",
                                    "threshold",
                                    "exceedance",
                                    "max_continuous_s",
                                    "cumulative_s",
                                    "grid_complete",
                                )
                            ]
                            + [row.get("below", row["metric"] == "low_speed_m_s")]
                            for row in x["facility_summaries"]
                        ]
                        cells[h].append(
                            [
                                i,
                                w,
                                a,
                                [
                                    x["signed_margin"],
                                    x["score"]["J"],
                                    a != "u0" and bool(x["score"]["effective"]),
                                    x["facility_margins"],
                                    channels,
                                ],
                            ]
                        )
    return projected


def project_bytes(root, seeds):
    blob = lzma.compress(
        json.dumps(
            extract(root, seeds), separators=(",", ":"), allow_nan=False
        ).encode(),
        preset=3,
    )
    return blob, hashlib.sha256(blob).hexdigest()
