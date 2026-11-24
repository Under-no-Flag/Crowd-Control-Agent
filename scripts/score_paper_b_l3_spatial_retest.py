"""Threshold-specific scoring of paired native L3 outcomes and fallback actions."""
from collections import Counter
from pathlib import Path
from statistics import mean

from audit_paper_b_l3_q1 import control_audit, diagnostics, order_realization, paired_changes
from evaluate_paper_b_l3_full import A, BAND, F, FULL, LIMIT, METHODS, OUT, PANEL, PROTO, W, load, reference_prefix
from score_paper_b_branch_families import assess_worlds


def gold_menu(matrix, worlds, limit):
    names = ["baseline", *A[1:]]
    m = {w: {alias: matrix[w][a] for alias, a in zip(names, A, strict=True)} for w in worlds}
    result = assess_worlds(m, "regret_compromise", names, limit, BAND)
    disjoint = assess_worlds(m, "blind_cohort", names, limit, BAND)["signature"]
    common = [A[0] if a == "baseline" else a for a in result["common_acceptable"]]
    return dict(common=common, disjoint=disjoint, compromise=result["signature"],
                mean_split=result["strict_mean_minimax_split"])


def panel_score(inventory, choices, limit, pairs):
    joint = {h: {w: matrix[w] for w in W} for h, matrix in inventory.items()}
    mechanisms = {name: {h: gold_menu(m, worlds, limit) for h, m in inventory.items()} for name, worlds in pairs.items()}
    measured = {k: diagnostics(inventory, worlds, limit) for k, worlds in pairs.items()}
    rules = [dict(history=r["history"], method=r["method"], budget="Q1",
                  decision=dict(action=r["action"], menu=r["menu"], status="controlled_comparison")) for r in choices["q1"]]
    groups = {}
    for r in [*choices["decisions"], *rules]:
        h, d = r["history"], r["decision"]
        if h not in joint:
            continue
        issued = d["action"]
        if d.get("conditions") and issued is not None:
            raise ValueError("Conditional action executed without a new verification message")
        action = issued or A[0]
        gold = set(mechanisms["joint"][h]["common"])
        menu = set(d["menu"])
        outcomes = {}
        for w, matrix in joint[h].items():
            delta = matrix[action]["total_J"] - matrix[A[0]]["total_J"]
            peak = max(matrix[action]["peaks"])
            outcomes[w] = dict(delta=delta, peak=peak, spatial=peak>limit, service=delta>BAND, harm=peak>limit or delta>BAND)
        groups.setdefault(r["budget"] + "/" + r["method"], []).append(dict(
            history=h, issued=issued, actual=action, status=d["status"], menu=len(menu), false_accept=len(menu-gold),
            missed=len(gold-menu), outcomes=outcomes, calls=r["calls"]["total"] if "calls" in r else 0))
    summary = {}
    for name, rows in groups.items():
        obs = [v for r in rows for v in r["outcomes"].values()]
        new = [v for r in rows if r["issued"] not in (None, A[0]) for v in r["outcomes"].values()]
        direct = [v for r in rows if r["issued"] is not None for v in r["outcomes"].values()]
        summary[name] = dict(histories=len(rows), worlds=len(obs), issued=sum(r["issued"] is not None for r in rows),
            new_histories=len(new)//len(W), statuses=dict(Counter(r["status"] for r in rows)),
            new_harms=sum(v["harm"] for v in new), new_den=len(new),
            direct_harms=sum(v["harm"] for v in direct), direct_den=len(direct),
            density_exceed=sum(v["spatial"] for v in obs), service_exceed=sum(v["service"] for v in obs),
            all_harms=sum(v["harm"] for v in obs), mean_delta=mean(v["delta"] for v in obs),
            admitted_menu=sum(r["menu"] for r in rows), missed=sum(r["missed"] for r in rows),
            false_accept=sum(r["false_accept"] for r in rows), calls=sum(r["calls"] for r in rows))
    flat = [c for m in inventory.values() for actions in m.values() for c in actions.values()]
    base = [m[w][A[0]] for m in joint.values() for w in W]
    return dict(branches=len(flat), spatial_pass=sum(max(c["peaks"])<=limit for c in flat),
                default_pass=sum(max(c["peaks"])<=limit for c in base), default_den=len(base),
                mechanisms=mechanisms, q1=measured, changes=paired_changes(joint, limit), summary=summary, details=groups)


def verify_queries(choices, out, limit, original, digest):
    cost, spatial = {}, {}
    checked = set()
    for r in choices["decisions"]:
        trace = out / r["trace"]
        if trace in checked:
            continue
        if digest(trace) != r["digest"]:
            raise ValueError("Changed policy query trace")
        checked.add(trace)
        if r["method"] != "residual":
            continue
        for row in load(trace)["search"]["trace"]:
            key = row["world"], row["action"], row["seed"]
            cell, coarse = original[key]
            expected = [p - limit for p in cell["peaks"]]
            coarse_g = [g + (LIMIT-limit) for g in coarse["g"]]
            expected_residual = [p - g - LIMIT for p, g in zip(cell["peaks"], coarse["g"], strict=True)]
            if (row["g"] != expected or row["coarse_g"] != coarse_g
                    or any(abs(x-y) > 1e-8 for x, y in zip(expected_residual, row["residual_g"], strict=True))
                    or abs(row["dJ"]-row["coarse_dJ"]-row["residual_dJ"]) > 1e-8):
                raise ValueError("Incorrect physical or microscopic residual")
            cost[key] = row["residual_dJ"]
            spatial[key] = row["residual_g"]
    sg = [v for pair in spatial.values() for v in pair]
    return dict(distinct_native_queries=len(cost), spatial_residual_people=[min(sg), max(sg)],
                service_residual_person_s=[min(cost.values()), max(cost.values())])


def score(reg, out, save, digest):
    work = {key: load(OUT / (key + ".json")) for key in ("search", "confirmation")}
    inventories = {"factorial": load(OUT / "factorial_inventory.json"),
                   "prior": load(OUT / "reference_inventory.json"), "fresh": load(out / "fresh_inventory.json")}
    for name, inv in inventories.items():
        expected = ({h["seed"] for h in load(F / "public.json")["histories"]} if name == "factorial"
                    else set(reg["spec"]["reference_orders_by_history"]))
        worlds = {*W, "timing", "dwell"} if name == "factorial" else set(W)
        if set(inv) != expected or any(set(m) != worlds or any(set(v) != set(A) for v in m.values()) for m in inv.values()):
            raise ValueError(f"Incomplete panel: {name}")
    panels = {**work, **{name: [c for m in inv.values() for acts in m.values() for c in acts.values()]
                         for name, inv in inventories.items()}}
    hashes = set()
    for name, rows in panels.items():
        for c in rows:
            db = Path(c["database"])
            digest_db = digest(db)
            if digest_db != c["sha256"] or digest_db in hashes:
                raise ValueError("Changed or reused native database")
            hashes.add(digest_db)
            cache = (out if name == "fresh" else OUT) / "floor_peaks" / (digest_db + ".json")
            data = load(cache)
            cfg = load(db.parents[2] / "effective_config.json")
            frames = list(range(cfg["cutoff_s"] + FULL["sample_step_s"] - 1, cfg["cutoff_s"] + FULL["horizon_s"], FULL["sample_step_s"]))
            if (data["source"] != digest_db or data["cell_m"] != FULL["cell_m"] or data["minimum"] != c["minimum"]
                    or [r[0] for r in data["rows"]] != frames or c["minimum"] <= 5000
                    or [max(r[j] for r in data["rows"]) for j in (1, 2)] != c["peaks"]
                    or c["J"] + FULL["terminal_s"]*c["pending"] != c["total_J"]):
                raise ValueError(f"Native grid, time or population mismatch: {db}")
    controls = control_audit(panels)
    issue = load(OUT / "issue_spatial_audit.json")
    if any(digest(reference_prefix(h) / "behavior.mmdb") != row["source"] for h, row in issue.items()):
        raise ValueError("Changed issue-time source")
    realization = order_realization(work["search"]+work["confirmation"], inventories["prior"], inventories["fresh"])
    coarse = load(OUT / "coarse.json")["grid"]
    original = {(r["world"], r["action"], r["replicate"]): (r, coarse[r["world"]][r["action"]]) for r in work["search"]}
    summaries = {}
    for limit in reg["limits"]:
        choices = load(out / f"limit_{limit}/policies.json")
        counts = Counter((r["method"], r["budget"]) for r in choices["decisions"])
        expected_counts = {(method, b["name"]): len(inventories["factorial"]) for method in METHODS for b in PROTO["budgets"]}
        if counts != expected_counts:
            raise ValueError("Incomplete decision grid")
        results = {}
        for name, inv in inventories.items():
            pairs = dict(PANEL["pairs"], joint=W) if name == "factorial" else dict(joint=W)
            results[name] = panel_score(inv, choices, limit, pairs)
            if limit == LIMIT and name != "fresh":
                old_file = "factorial_scores.json" if name == "factorial" else "reference_scores.json"
                if results[name]["summary"] != load(OUT / old_file)["summary"]:
                    raise ValueError("The twenty-five-person control failed to reproduce legacy scoring")
        result = dict(limit=limit, issue_exceed=sum(v["maximum_cell_people"]>limit for h, v in issue.items() if h!=FULL["working_template"]),
                      issue_histories=len(issue)-1, work_issue_exceed=issue[FULL["working_template"]]["maximum_cell_people"]>limit,
                      residual=verify_queries(choices, out, limit, original, digest), panels=results)
        path = out / f"limit_{limit}/scores.json"
        save(path, result)
        summaries[str(limit)] = digest(path)
    save(out / "verification.json", dict(registration=digest(out/"registration.json"), decision_seal=digest(out/"decision_seal.json"),
        input_inventories={k: digest(p) for k, p in {"factorial":OUT/"factorial_inventory.json",
            "prior":OUT/"reference_inventory.json", "fresh":out/"fresh_inventory.json", "issue":OUT/"issue_spatial_audit.json"}.items()},
        controls=controls, order_realization=realization, distinct_native_databases=len(hashes),
        native_bytes=sum(Path(c["database"]).stat().st_size for rows in panels.values() for c in rows),
        score_digests=summaries, field_capacity=None))
