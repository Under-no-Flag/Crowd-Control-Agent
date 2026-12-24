"""R4 diagnostic timings and roster controls."""
from collections import Counter
from pathlib import Path

from crowd_control_agent.experiments.waterfront import timing
from crowd_control_agent.evaluation.waterfront.timing import panel, Rule
from crowd_control_agent.provenance import read, digest
from crowd_control_agent.simulation.waterfront.rules import admission

ROOT = Path(__file__).resolve().parents[1]


def test_cycle_budgets_and_reopening():
    for ch in ("N", "S"):
        for a, greens in (("u0", (60, 60)), ("sym30", (60, 60)),
                          ("east40", (80, 40)), ("west40", (40, 80))):
            for side, green in enumerate(greens):
                assert sum(admission(a, ch, side, i / 5) for i in range(3000)) == green * 25
                assert admission(a, ch, side, -0.2) and admission(a, ch, side, 600)
                assert admission(a, "5", side, 59)
                assert all(admission("sym30", ch, side, i / 5) == (i % 300 < 150) for i in range(3000))


def test_paired_matrix():
    cfg = read(ROOT / "config/experiments/presets/bund_r4_timing.json")
    ctx, screen = timing.prepare(ROOT, cfg)
    assert max(screen["lag_m"].values()) / 1.25 + max(cfg["windows_s"]) + 30 < 600
    work = dict(timing.jobs(ctx))
    assert len(work) == 144
    for seed in cfg["seeds"]:
        prefixes = set()
        for hid, h in ctx.histories.items():
            group = [work[f"{hid}/{seed}/{a}"] for a in cfg["actions"]]
            assert len({j["population_sha256"] for j in group}) == 1
            rows = group[0]["rows"]
            prefixes.add(digest([r for r in rows if r["at"] < 900]))
            counts = Counter(r["group"] for r in rows if r["at"] >= 900)
            assert counts["east"] == h["state"]["eastbound_people"]
            assert counts["west"] == h["state"]["westbound_people"]
        assert len(prefixes) == 1


def test_pooled_hard_limit_and_cost_hurdle():
    spec = dict(hurdles={"east40": 240, "west40": 240, "sym30": 240}, epsilon_loss=0)
    orders = [dict(seed=i, actions={a: [cost, True, [], []]
                  for a, cost in zip(("u0", "east40", "west40", "sym30"), (1000, 700, 700, 760))})
              for i in range(3)]
    orders[0]["actions"]["west40"][2].append(["N0/spillback_people", 30, 25, False, 10, 10])
    result = panel(orders, spec, set(), Rule(.35, .15, .25, .4, 90))
    assert result["east40"]["feasible"]
    assert not result["west40"]["feasible"] and result["west40"]["hard"]
    assert result["sym30"]["reasons"] == ["hurdle"]


def test_summary_preserves_denominators_and_exports(tmp_path):
    from types import SimpleNamespace
    from crowd_control_agent.provenance import write
    from crowd_control_agent.analysis.waterfront_timing import tables
    from crowd_control_agent.evaluation.waterfront.timing import summarize

    cfg = read(ROOT / "config/experiments/presets/bund_r4_timing.json")
    cfg.update(direction_pairs=[[400, 400]], windows_s=[300])
    capacity = dict(resource_units=dict(sym30=2, east40=2, west40=2), person_seconds_per_unit=120)
    ctx = SimpleNamespace(preset=cfg, histories=timing.design(cfg), adapter=SimpleNamespace(capacity=capacity))
    frozen = read(ROOT / "config/experiments/protocols/paper_b_v4_evaluation_and_method_freeze.json")
    rows = [dict(facility=f, metric=r["metric"], exceedance=False, grid_complete=True)
            for r in frozen["scenes"]["bund"]["facility_registry"] for f in r["facilities"]]
    data = {}
    native = dict(born=1, exits=1, remaining=0, outside=0, max_mass_residual=0, anomalies={},
                  prefix_sha256="p", population_sha256="r", native_database_sha256="d")
    for seed in cfg["seeds"]:
        for a in cfg["actions"]:
            key = f"e400w400t300/{seed}/{a}"
            rec = dict(receipt={"receipt": native}, score=dict(J=750 if a == "sym30" else 1000,
                       effective=True, margin=0), facilities=rows, cycles=[[1, 1]] * 5,
                       stats=dict(queues={"N0": dict(spill_s=0, peak_tail=4)}, surface={"NJ": dict(sustained=0)}),
                       flows={ch: dict(peak=1, post=0) for ch in "NS"}, packet_sha256="o")
            data[key] = rec
            write(tmp_path / "scores" / key / "result.json", rec)
    summary = summarize(ctx, data, ROOT)
    assert summary["fixed"]["east40"]["counts"]["n_opportunity"] == 1
    assert summary["fixed"]["east40"]["counts"]["n_feasible_acted"] == 0
    cells, branches = tables(tmp_path, cfg, summary)
    assert len(cells) == 1 and len(branches) == 12
    assert cells[0]["feasible"] == "sym30" and cells[0]["sym30_feasible_seeds"] == 3


def test_crossing_exposure_is_separate_from_entry_peak(tmp_path):
    from crowd_control_agent.analysis.waterfront_timing import crossings
    from crowd_control_agent.provenance import sha, write

    cfg = read(ROOT / "config/experiments/presets/bund_r4_timing.json")
    cfg.update(direction_pairs=[[400, 400]], windows_s=[300], seeds=[1], actions=["u0"])
    key = "e400w400t300/1/u0"
    p = tmp_path / "t" / key
    p.mkdir(parents=True)
    (p / "frames.csv").write_text("live,outside\n" + "1,0\n" * 8400)
    (p / "passages.csv").write_text("roster,link,side,entry_frame_relative,finish_frame_relative\n"
                                    "4,N,0,1499,3001\n5,N,1,1500,3000\n")
    events = [(4, "N", 0, 1499, 3001), (5, "N", 1, 1500, 3000)]
    rec = dict(receipt=dict(products={"frames.csv": sha(p / "frames.csv")}),
               flows={ch: timing.b.audit.roll(events, 5, 1500, ch) for ch in ("N", "S")})
    write(tmp_path / "scores" / key / "result.json", rec)
    north, south = crossings(tmp_path, cfg)
    assert north["inside_at_300s"] == 2 and north["inside_at_600s"] == 1
    assert north["max_s"] == 300.4 and north["longer_than_60s"] == 2
    assert south["completed_passages"] == 0 and south["mean_s"] is None
