"""Held-order scoring for the four selective-intervention ablations."""

from collections import Counter, defaultdict
from statistics import mean
from pathlib import Path

from .constrained_replay import make_panel, score
from .v4_diagnostics import pair_order
from .v4_panels import adapter_for, restore_history
from ..methods.assessment.paper_b_v2.interfaces import feature_hints, ObservationModel
from ..methods.assessment.paper_b_v2.physres_v4 import rectangle
from ..evaluation.open_scene_metrics_v3 import Rule
from ..experiments.v4_replay import save_tables
from ..provenance import sha, freeze

GROUP = ("bank", "n", "confirm", "axis", "level")
KEY = (*GROUP, "history", "search")
TOTAL = (
    "states",
    "possible",
    "c2_only",
    "uncertain",
    "base_ok",
    "base_unknown",
    "no_option",
    "acted",
    "hit",
    "failed",
    "unresolved",
    "c2_hit",
    "c2_unique_hit",
    "unsafe",
    "unknown_harm",
    "wrong_base",
    "wrong_none",
    "bad_choice",
    "miss",
    "contract_fail",
    "hard",
    "direct_hits",
    "cond_hits",
    "cond_acted",
    "conditional",
    "direct",
    "quiet",
    "search_q",
    "confirm_q",
    "queries",
    "dT",
    "dE",
    "valid_E",
    "WES_pp",
    "wes_n",
    "cost0",
    "delta_cost",
    "mixed_opp",
    "mixed_hit",
    "mixed_acts",
    "mixed_harm",
    "mixed",
    "all_ok",
    "missed_no_option",
    "unknown_execution",
)


def project(h, raw, row, cfg):
    rule = Rule(**cfg["thresholds"])
    held = [h.outcomes[i] for i in row["eval_orders"]]
    axis, level = row["axis"], row["level"]
    fzm = (
        make_panel(h, raw, row, cfg, rule, [level if axis == "weighted" else 1])
        if raw
        else None
    )
    options = {}
    for w in (x.world_id for x in h.task.pool):
        cells = {}
        for arm in h.task.actions[1:]:
            q = pair_order(h.task, w, arm, held, cfg["soft"])
            b, y = q.baseline, q.action
            if fzm:
                x = fzm[w][arm]
                v = score(x, axis, level, 1e-9)
                g = ("C2" if y.violated else "C1") if v["ok"] else "-"
                harm, fail = v["harm"], v["missed_contract"]
                c0 = (level if axis == "weighted" else 1) * x["T0"] + x["E0"] + x["P0"]
                dc = (
                    (level if axis == "weighted" else 1) * v["extra_T"]
                    - v["saved_E"]
                    + v["extra_P"]
                )
                dt, de = v["extra_T"], v["saved_E"]
            else:
                if axis != "weighted" or level != 1:
                    raise ValueError("Cannot split archived J on this bank")
                g = q.classify(rule)[0]
                harm, fail = q.harm, False
                c0, dc = b.cost, y.cost - b.cost
                dt = de = None
            cells[arm] = dict(
                grade=g,
                harm=harm,
                fail=fail,
                hard=bool(q.hard),
                base=b.violated,
                base_complete=b.wes is not None,
                cost0=c0,
                dc=dc,
                dt=dt,
                de=de,
                gain=None if b.wes is None or y.wes is None else 100 * (b.wes - y.wes),
                incomplete=bool(y.missing or b.missing),
            )
        options[w] = cells
    return options


def possibility(cells):
    grades = {x["grade"] for x in cells.values()}
    if "C1" in grades:
        return "C1"
    if "C2" in grades:
        return "C2"
    return "?" if "?" in grades else "-"


def evaluate(d, options):
    triggered = set(d["ids"])
    if not triggered <= options.keys() or (triggered and d["action"] == "u0"):
        raise ValueError("Unmatched coverage")
    if bool(triggered) and not d["conditional"] and triggered != options.keys():
        raise ValueError("Partial direct order")
    counts = Counter(dict.fromkeys(TOTAL, 0))
    counts.update(
        dict(
            search_q=d["search_q"],
            confirm_q=d["confirm_q"],
            queries=len(d["calls"]),
            direct=int(bool(triggered) and not d["conditional"]),
            conditional=int(d["conditional"]),
            quiet=int(not triggered),
        )
    )
    for w, cells in options.items():
        act = w in triggered
        x = cells[d["action"]] if act else next(iter(cells.values()))
        b = x["base"]
        g = possibility(cells)
        can = g in ("C1", "C2")
        ok = act and x["grade"] in ("C1", "C2")
        known_fail = act and x["grade"] == "-"
        counts.update(
            dict(
                states=1,
                possible=can,
                c2_only=g == "C2",
                uncertain=g == "?",
                base_ok=b is False,
                base_unknown=b is None,
                no_option=g == "-" and b is True,
                acted=act,
                hit=ok,
                failed=known_fail,
                unresolved=act and x["grade"] == "?",
                c2_hit=ok and x["grade"] == "C2",
                c2_unique_hit=ok and g == "C2",
                unsafe=act and x["harm"] is True,
                unknown_harm=act and x["harm"] is None,
                wrong_base=act and b is False,
                wrong_none=act and b is True and g == "-",
                bad_choice=can and known_fail,
                miss=can and not act,
                contract_fail=act and x["fail"],
                hard=act and x["hard"],
                direct_hits=ok and not d["conditional"],
                cond_hits=ok and d["conditional"],
                cond_acted=act and d["conditional"],
                dT=(x["dt"] or 0) if act else 0,
                dE=(x["de"] or 0) if act else 0,
                valid_E=(x["de"] or 0) if ok else 0,
                WES_pp=(x["gain"] or 0) if act else 0,
                wes_n=(
                    x["gain"] is not None
                    if act
                    else x.get("base_complete", b is not None)
                ),
                cost0=x["cost0"],
                delta_cost=x["dc"] if act else 0,
                missed_no_option=g == "-" and not act,
                unknown_execution=act and x["incomplete"],
            )
        )
    counts["all_ok"] = int(bool(triggered) and counts["acted"] == counts["hit"])
    if (
        counts["possible"]
        and counts["possible"] + counts["uncertain"] < counts["states"]
    ):
        counts.update(
            dict(
                mixed=1,
                mixed_opp=counts["possible"],
                mixed_hit=counts["hit"],
                mixed_acts=counts["acted"],
                mixed_harm=counts["unsafe"],
            )
        )
    if counts["hit"] + counts["failed"] + counts["unresolved"] != counts["acted"]:
        raise ValueError("Partition failed")
    return dict(counts)


def by(rows, fields):
    buckets = defaultdict(list)
    for r in rows:
        buckets[tuple(r[i] for i in fields)].append(r)
    for k, v in buckets.items():
        yield dict(zip(fields, k, strict=True)), v


def choose(rows, held):
    ranks = {}
    for m, rest in by(
        [r for r in rows if r["history"] != held and r["method"].startswith("fixed-")],
        ["method"],
    ):
        ranks[m["method"]] = (
            sum(r["unsafe"] + r["unknown_harm"] for r in rest),
            -sum(r["hit"] for r in rest),
            sum(r["failed"] + r["unresolved"] for r in rest),
            m["method"],
        )
    if len(ranks) != 5:
        raise ValueError("Five independent fixed candidates needed")
    return min(ranks, key=ranks.get)


def summarise(key, rows):
    n = len(rows)
    out = dict(key, folds=n)
    for col in TOTAL:
        out[col] = sum(r[col] for r in rows)

    def ratio(a, b):
        return out[a] / out[b] if out[b] else None

    out.update(
        hit_rate=ratio("hit", "possible"),
        precision=ratio("hit", "acted"),
        cost_saved_pct=-100 * out["delta_cost"] / out["cost0"]
        if key["axis"] == "weighted"
        else None,
        mean_queries=out["queries"] / n,
        mean_WES_pp=ratio("WES_pp", "wes_n"),
    )
    if key["bank"].startswith("fzm"):
        out.update(
            mean_delay=ratio("dT", "states"),
            mean_reduction=ratio("dE", "states"),
            mean_credit=ratio("valid_E", "states"),
            delay_per_hit=ratio("dT", "hit"),
        )
    else:
        for k in ("dT", "dE", "valid_E"):
            out[k] = None
    return out


def aggregate(scored, seeds):
    tables = defaultdict(list)
    for key, rows in by(scored, GROUP):
        chosen = {}
        for hid in sorted(set(r["history"] for r in rows)):
            arm = choose(rows, hid)
            chosen[hid] = arm
            tables["selection"].append(
                dict(
                    key,
                    history=hid,
                    method=arm,
                    training=sorted(
                        {r["history"] for r in rows if r["history"] != hid}
                    ),
                )
            )
        rows = rows + [
            dict(x, method="fixed-LOHO", chosen=x["method"])
            for x in rows
            if x["method"] == chosen[x["history"]]
        ]
        tables["folds"].extend(rows)
        small = []
        for fold, items in by(rows, KEY):
            trials = [r for r in items if r["method"].startswith("uniform-")]
            if len(trials) != len(seeds):
                raise ValueError("Missing random repeat")
            small.extend(r for r in items if not r["method"].startswith("uniform-"))
            small.append(
                dict(
                    fold,
                    method="uniform",
                    **{c: mean(r[c] for r in trials) for c in TOTAL},
                )
            )
        for m, items in by(rows, ["method"]):
            if m["method"].startswith("uniform-"):
                tables["random_seeds"].append(summarise(dict(key, **m), items))
        for m, items in by(small, ["method"]):
            tables["results"].append(summarise(dict(key, **m), items))
            for h, part in by(items, ["history"]):
                tables["histories"].append(summarise(dict(key, **h, **m), part))
        for m, items in by(small, ["method"]):
            if m["method"] == "A4a":
                continue
            lhs = {
                (x["history"], x["search"]): x for x in small if x["method"] == "A4a"
            }
            diff = Counter()
            for x in items:
                y = lhs[x["history"], x["search"]]
                for col in (
                    "hit",
                    "unsafe",
                    "contract_fail",
                    "failed",
                    "unknown_harm",
                    "queries",
                    "mixed_hit",
                    "cond_hits",
                ):
                    diff[col] += y[col] - x[col]
            for group, part in by(items, ["history"]):
                s = sum(lhs[x["history"], x["search"]]["hit"] - x["hit"] for x in part)
                diff["win" if s > 1e-7 else "loss" if s < -1e-7 else "tie"] += 1
            tables["contrasts"].append(
                dict(
                    key,
                    against=m["method"],
                    win=diff["win"],
                    loss=diff["loss"],
                    tie=diff["tie"],
                    **{
                        f"diff_{k}": v
                        for k, v in diff.items()
                        if k not in ("win", "loss", "tie")
                    },
                )
            )
    return tables


def observable_capacity(task, options):
    """Post-hoc capacity of one action and one pure threshold box, no budget.

    Report both extremes for ungraded cells. Never supply the box to a policy.
    """
    sensors = tuple(feature_hints(adapter_for(task.scene_id), task))
    obs = ObservationModel(sensors)
    memo = {}
    result = dict(sensors=sensors, tau=task.tau_cond)
    for mode, valid in (("known", ("C1", "C2")), ("optimistic", ("C1", "C2", "?"))):
        counts = {}
        for arm in task.actions[1:]:
            ok = {w for w, arms in options.items() if arms[arm]["grade"] in valid}
            box = rectangle(task, obs, ok, memo)
            counts[arm] = len(box[0]) if box else 0
        result[mode] = max(counts.values())
        result[mode + "_arms"] = counts
    return result


def paired_outcomes(tables, panels):
    """Separate shared successes, unique successes and cost on the intersection."""
    for key, rows in by(tables["folds"], KEY):
        opts = panels[tuple(key.values())]

        def success(r):
            return {
                w: opts[w][r["action"]]
                for w in r["ids"]
                if opts[w][r["action"]]["grade"] in ("C1", "C2")
            }

        a = success(next(r for r in rows if r["method"] == "A4a"))
        for r in rows:
            if r["method"] == "A4a":
                continue
            b = success(r)
            common = a.keys() & b.keys()
            item = dict(
                key,
                method=r["method"],
                common=len(common),
                only_A4a=len(a.keys() - b.keys()),
                only_other=len(b.keys() - a.keys()),
                same_action=sum(a[w] is b[w] for w in common),
            )
            for metric in ("dt", "de", "dc"):
                if common and all(a[w][metric] is not None for w in common):
                    item["sum_diff_" + metric] = sum(
                        a[w][metric] - b[w][metric] for w in a if w in common
                    )
            yield item


def analyze(rows, jobs, out, p, parent):
    library = {}
    for bank, part, n, _, cfg, _, _, _, raw, _, _ in jobs:
        hid = part["tasks"][0]["history_id"]
        if (bank, hid, n) not in library:
            library[bank, hid, n] = (restore_history(bank, part, n), raw, cfg)
    scored = []
    panel = []
    capacity, panels = [], {}
    for row in rows:
        key = {k: row[k] for k in KEY}
        h, raw, cfg = library[row["bank"], row["history"], row["n"]]
        opts = project(h, raw, row, cfg)
        panels[tuple(key.values())] = opts
        capacity.append(
            dict(key, **observable_capacity(h.task_for_order(row["search"]), opts))
        )
        for w, arms in opts.items():
            for a, x in arms.items():
                panel.append(
                    dict(key, world=w, action=a, opportunity=possibility(arms), **x)
                )
        for name, d in row["decisions"].items():
            scored.append(
                dict(
                    key,
                    method=name,
                    action=d["action"],
                    ids=d["ids"],
                    **evaluate(d, opts),
                )
            )
    tables = aggregate(scored, p["uniform_seeds"])
    tables["panel"] = panel
    tables["observable"] = capacity
    tables["paired"] = list(paired_outcomes(tables, panels))
    dest = out / "scored"
    dest.mkdir(parents=True, exist_ok=True)
    files = save_tables(tables, dest)
    freeze(
        dest / "run.json",
        dict(
            replay=parent,
            source=sha(Path(__file__)),
            files=files,
            protocol=p["id"],
            counts={k: v["rows"] for k, v in files.items()},
        ),
    )
    return {k: v["rows"] for k, v in files.items()}
