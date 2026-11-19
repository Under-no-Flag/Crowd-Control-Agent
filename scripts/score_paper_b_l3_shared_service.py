"""Seal L3 service decisions from public camera packets and paid development replays."""
import argparse
from pathlib import Path

from experiment_paper_b_bund_o3_transfer import gate, summarize
from experiment_paper_b_bund_restore_update import counts
from paper_b_pilot import ROOT, dump
from publish_paper_b_bund_feedback import export, publish
from run_paper_b_bund_direction import load, sha
from run_paper_b_l3_shared_service import CONFIG, paths, unchanged
from verify_paper_b_observation_contract import verify


TIMINGS = ("original", "early")
MODELS = ("point", "standard", "boundary")


def service_choice(histories, method, budget, query, material):
    """Query only eligible work cells. No reference data enter the decision."""
    if method == "point":
        histories = histories[:1]
    if not histories:
        return dict(action="original", status="empty", log=[])
    if method == "boundary":
        # With two times per history, complete the first timing difference before expanding.
        order = [(h, t) for h in histories for t in TIMINGS]
    else:
        order = [(h, t) for t in TIMINGS for h in histories]
    log = [[h, t, query(h, t)] for h, t in order[:budget]]
    if len(log) != len(order):
        return dict(action="original", status="budget", log=log)
    costs = {(h, t): value for h, t, value in log}
    allowed = ["original"]
    if all(costs[h, "early"] < costs[h, "original"] - material for h in histories):
        allowed.append("early")
    regret = {t: max(costs[h, t] - min(costs[h, s] for s in TIMINGS) for h in histories) for t in allowed}
    return dict(action=min(allowed, key=regret.get), status="direct", log=log, regret=regret)


def update_features(first, last):
    return {k: last[k] - first[k] for k in first.keys() & last.keys()}


def feedback_gate(train, test):
    common = train.keys() & test.keys()
    residual = max((abs(test[c] - train[c]) / max(1, abs(train[c])) for c in common), default=float("inf"))
    mismatch = len(train.keys() ^ test.keys())
    return bool(common) and not mismatch and residual <= 1, mismatch, residual


def work_inputs(cfg):
    dev = ROOT / cfg["work"]
    work_cfg = load(dev / "registration.json")
    original = ROOT / work_cfg["source"] / "independent_archive_score.json"
    values = load(original)
    pairs = load(dev / "paired_scores.json")
    gate_config = load(ROOT / cfg["observation_gate"])
    inputs = {}
    fixed_costs = {}
    for h in cfg["work_histories"]:
        packet = ROOT / cfg["work_initial"] / h / "reference/two_way/observation_bundle.json"
        inputs[h] = summarize(load(packet), gate_config["block_s"], gate_config["blocks"])
        for pair in (r for r in pairs if r["history"] == h):
            start = pair["index"]
            initial = values[h][pair["initial"]]["burden"]
            fixed_costs[h, start, "original"] = initial
            fixed_costs[h, start, "early"] = initial + pair["early_minus_continue"]
    return inputs, fixed_costs, gate_config


def feedback_inputs(directory, h, index, cfg, signatures):
    packs = [directory / "public" / h / f"p{index}" / f"{offset}.json" for offset in (0, cfg["offset_s"])]
    for offset, p in zip((0, cfg["offset_s"]), packs, strict=True):
        assert sha(p) == signatures[h, index, offset]
        bundle = load(p)
        assert bundle["issue_time"] == bundle["state_time"] + cfg["publication_s"]
        assert all(row["observed_at"] <= row["available_at"] == bundle["issue_time"] for row in bundle["records"])
    assert load(packs[1])["state_time"] - load(packs[0])["state_time"] == cfg["offset_s"]
    receipt = load(packs[1])["issue_time"]
    return [counts(p, receipt) for p in packs]


def signatures(directory):
    return {(r["history"],r["policy"],r["offset"]):r["sha256"] for r in load(directory / "audit.json")["windows"]}


def make_decisions(rolling):
    cfg, out, native = paths()
    if rolling:
        verify_fixed()
    train, costs, gates = work_inputs(cfg)
    if rolling:
        dev_packets = ROOT / cfg["work_public"]
        dev_signatures = signatures(dev_packets)
        current_packets = native / "packets"
        current_signatures = signatures(current_packets)
    rows = []
    for item in cfg["histories"]:
        h = item["id"]
        packet = native / "public" / h / "reference/two_way/observation_bundle.json"
        bundle = load(packet)
        assert verify(packet)["passed"] and bundle["issue_time"] == bundle["state_time"]
        features = summarize(bundle, gates["block_s"], gates["blocks"])
        checks = {w: gate(v, features, gates) for w, v in train.items()}
        for index in (1, 2):
            distances = {w: (r["mask_mismatch"], r["largest_scaled_error"] if r["observed"] else float("inf")) for w,r in checks.items()}
            allowed = {w for w,r in checks.items() if r["accepted"]}
            trend = "original"
            receipt_hashes = []
            if rolling:
                first, last = feedback_inputs(current_packets, h, index, cfg, current_signatures)
                receipt_hashes = [current_signatures[h,index,t] for t in (0,cfg["offset_s"])]
                change = update_features(first, last)
                common = [c for c in change if all(row[0] is not None for row in features[c][-2:])]
                disagree = sum(change[c] * (features[c][-1][0] - features[c][-2][0]) < 0 for c in common)
                trend = "early" if not common or 2 * disagree > len(common) else "original"
                for w in checks:
                    old = update_features(*feedback_inputs(dev_packets, w, index, cfg, dev_signatures))
                    passes, mismatch, residual = feedback_gate(old, change)
                    if not passes:
                        allowed.discard(w)
                    pre_mask, pre_residual = distances[w]
                    distances[w] = pre_mask + mismatch, max(pre_residual, residual)
            closest = sorted(train, key=lambda w: (*distances[w], w))
            for budget in cfg["budgets"]:
                result = {"default":dict(action="original",status="direct",log=[]),
                          "trend":dict(action=trend,status="direct",log=[])}
                for method in MODELS:
                    worlds = closest if method == "point" else [w for w in closest if w in allowed]
                    result[method] = service_choice(worlds,method,budget,lambda w,t: costs[w,index,t],cfg["material_person_s"])
                rows.append(dict(history=h,start=index,budget=budget,initial_sha=sha(packet),feedback_sha=receipt_hashes,
                                 eligible=sorted(allowed),decisions=result))
    phase = "rolling" if rolling else "fixed"
    unchanged(out / f"{phase}.json", rows)
    unchanged(out / f"{phase}_seal.json", seal_data(phase))


def seal_data(phase):
    cfg, out, native = paths()
    dev = ROOT / cfg["work"]
    original = ROOT / load(dev / "registration.json")["source"] / "independent_archive_score.json"
    inputs = [CONFIG, Path(__file__), out / "native_registration.json", out / f"{phase}.json", original,
              ROOT / cfg["observation_gate"], dev / "paired_scores.json",
              ROOT / "scripts/experiment_paper_b_bund_o3_transfer.py", ROOT / "scripts/experiment_paper_b_bund_restore_update.py"]
    for h in cfg["work_histories"]:
        inputs.append(ROOT / cfg["work_initial"] / h / "reference/two_way/observation_bundle.json")
    inputs += [native / "public" / h["id"] / "reference/two_way/observation_bundle.json" for h in cfg["histories"]]
    if phase == "rolling":
        inputs += [out / "fixed_seal.json", native / "packets/audit.json", ROOT / cfg["work_public"] / "audit.json"]
    return {str(p.relative_to(ROOT)): sha(p) for p in inputs}


def verify_fixed():
    _, out, _ = paths()
    assert load(out / "fixed_seal.json") == seal_data("fixed")


def verify_decisions():
    _, out, _ = paths()
    verify_fixed()
    assert load(out / "rolling_seal.json") == seal_data("rolling")


def receipt_packets():
    cfg, out, native = paths()
    verify_fixed()
    source = native / "packet_inputs"
    for item in cfg["histories"]:
        h = item["id"]
        base = native / "public" / h
        alt = native / "original" / h
        branches = [load(base / "manifest.json")["branches"][0], *load(alt / "manifest.json")["branches"][1:]]
        unchanged(source / h / "manifest.json", {"branches": branches})
        unchanged(source / h / "effective_config.json", load(base / "effective_config.json"))
    spec = dict(source=str(source.relative_to(ROOT)), histories=[h["id"] for h in cfg["histories"]],
                observed_offsets_s=[0,cfg["offset_s"]], history_s=cfg["clip_s"], publish_lag_s=cfg["publication_s"])
    export(native / "packets", spec)
    publish(native / "packets")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("stage", choices=["fixed", "packets", "rolling", "verify"])
    stage = p.parse_args().stage
    if stage == "packets":
        receipt_packets()
    elif stage == "verify":
        verify_decisions()
    else:
        make_decisions(stage == "rolling")
