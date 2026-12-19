"""Read-only projection for historical multi-order banks and signed paid queries.

The transport calls these functions inside the existing archive checkout.
No engine, cache fill, validation truth or held-out scenes are called.
"""

import json
import lzma
from pathlib import Path
from tempfile import TemporaryDirectory
from crowd_control_agent.provenance import read, sha, digest
from crowd_control_agent.experiments.track_a import itaewon, phase3_core as core
from crowd_control_agent.methods.assessment.paper_b_v2 import adapters as ad
from crowd_control_agent.analysis import paper_b_v2_multi_order as multi


def compact(y):
    # Keep the complete registered channel inventory, including event flags at zero excess.
    rows = [
        [
            r["facility"],
            r["metric"],
            r["value"],
            r["threshold"],
            r["exceedance"],
            r["max_continuous_s"],
            r["cumulative_s"],
            r["grid_complete"],
            r.get("below", r["metric"] == "low_speed_m_s"),
        ]
        for r in y.facility_summaries
    ]
    return [y.margin, y.J, y.effective, dict(y.facility_margins), rows]


def write_projection(dest, package):
    raw = json.dumps(core.plain(package), ensure_ascii=False, allow_nan=False, separators=(",", ":")).encode()
    with dest.open("xb") as f:
        f.write(lzma.compress(raw, preset=2))
    return dest.name, dest.stat().st_size, sha(dest)


def development(root, name):
    if name == "bund_wctp5_vdi":
        adapter = ad.BundSceneAdapter()
        with TemporaryDirectory() as d:
            for sub in ("wctp", "wctp1", "wctp3", "wctp4", "wctp5"):
                (Path(d) / sub).symlink_to((root / sub).resolve())
            hist, manifest = multi.load_bund_multi_order_bank(Path(d), adapter, bank=name)
            manifest["path"] = str(root)
    elif name == "fzm_6r5o_vdi":
        hist, manifest = multi.load_fuzimiao_multi_order_bank(root, ad.FuzimiaoSceneAdapter(), bank=name)
    elif name == "fzm_p2_dev":
        hist, manifest = multi.load_fuzimiao_track_a_multi_order_bank(root, bank=name)
    elif name in ("i21_p2_dev", "itw21_m5_vdi"):
        adapter = ad.ItaewonSceneAdapter(scene_id=ad.V21)
        hist, manifest = multi.load_multi_order_bank(
            root, adapter, task_loader=ad.load_itaewon_task_from_bank, bank=name
        )
    else:
        raise ValueError(name)
    return dict(
        name=name,
        source=manifest,
        parts=[
            dict(
                tasks=h.order_tasks or (h.task,),
                seeds=h.native_seeds,
                track=h.track,
                orders=[
                    [[compact(row[w.world_id][a]) for a in h.task.actions] for w in h.task.pool]
                    for row in h.outcomes
                ],
            )
            for h in hist
        ],
    )


def formal(root, scene, split, tags=("n15", "n00"), budget=32):
    if scene not in ("itw", "fzm") or split not in ("val", "cal"):
        raise ValueError("Only retrospective panels allowed")
    name = scene + "_ta_" + split
    preset = read(Path("config/experiments/presets") / (name + ".json"))
    protocol = read(preset["protocol"])
    definition = read(preset["scene_config"])
    doc = read(preset["histories_file"])
    if scene == "itw":
        adapter = ad.ItaewonSceneAdapter(scene_id=ad.V21)
        hs = itaewon.enroll(doc, protocol)["splits"]
        rows = hs["calibration" if split == "cal" else "validation"]
        build = itaewon.build_itaewon_benchmark_task
    else:
        adapter = ad.FuzimiaoSceneAdapter(scene_id=ad.FUZIMIAO_TRACK_A)
        rows = doc["histories"]
        build = core.build_benchmark_task
    histories = {h["id"]: h for h in rows}
    folder = root / name
    path = folder / "track_a_evaluation.json"
    index = read(path)
    if sha(path) != read(folder / (path.name + ".sha256")):
        raise ValueError("Index changed")

    def checked_read(p):
        if sha(p) != index["files"][p.relative_to(folder).as_posix()]:
            raise ValueError(str(p))
        return read(p)

    def task(hid, tag):
        d = checked_read(folder / "pools" / (hid + ".json"))
        return build(
            d,
            histories[hid],
            definition,
            protocol,
            adapter,
            noise=0.15 if tag == "n15" else 0.0,
            budget=budget,
        )

    archive = dict(name=name, index=sha(path), parts=[])
    if split == "cal":
        if index["seed_stream"] != "search" or index["orders"] != 1:
            raise ValueError(name)
        for hid in sorted(index["results"]):
            t = task(hid, "n15")
            panel = []
            for w in t.pool:
                rec = checked_read(folder / "scores" / hid / "o0" / f"w{w.world_id}.json")
                if (
                    rec["seed"] != t.search_seeds[0]
                    or rec["state"] != dict(w.features)
                    or rec["split"] != "calibration"
                ):
                    raise ValueError(hid)
                panel.append([compact(core.outcome(rec, a)) for a in t.actions])
            archive["parts"].append(dict(tasks=[t], seeds=[t.search_seeds[0]], orders=[panel], track="A"))
    else:
        search = root / (name + "_search")
        registration = digest(read(search / "cache_registration.json"))
        archive["seals"] = {}
        for tag in tags:
            seal = core.checked(read(search / "seals" / tag / "Ours-v3-hier.seal.json"), "seal_sha256")
            if (
                seal["freeze_sha256"] != core.EXPECTED
                or tag != seal["noise_tag"]
                or seal["label"] != "Ours-v3-hier"
            ):
                raise ValueError("Wrong method binding")
            archive["seals"][tag] = seal["seal_sha256"]
            for item in seal["decisions"]:
                if item["budget"] != budget:
                    continue
                hid = item["history_id"]
                t = task(hid, tag)
                keys = item["paid_keys"]
                log = []
                for (wi, a, s), h in zip(keys, item["cell_hashes"], strict=True):
                    key = (tag, hid, wi, a, s)
                    r = core.checked(read(core.cell_path(search, key)), "cell_sha256")
                    if (
                        r["cell_sha256"] != h
                        or r["registration"] != registration
                        or any(r[k] != v for k, v in core.cell_dict(key).items())
                        or s not in t.search_seeds
                    ):
                        raise ValueError(key)
                    log.append([wi, a, s, compact(core.cache_result(r))])
                count = item["decision"]["diagnostics"]["search_queries"]
                if len(log) != item["queries_used"] or not all(
                    (i < count) == (r[2] == t.search_seeds[0]) for i, r in enumerate(log)
                ):
                    raise ValueError("Stream mismatch")
                archive["parts"].append(
                    dict(
                        tasks=[t],
                        tag=tag,
                        paid=log,
                        n_search=count,
                        decision=item["decision"]["conditional_thresholds"],
                        action=item["decision"]["action"],
                    )
                )
    return archive
