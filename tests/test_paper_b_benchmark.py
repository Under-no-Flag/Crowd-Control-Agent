from pathlib import Path

import pytest

from crowd_control_agent.evaluation.benchmark import comparison, paired_crossings
from crowd_control_agent.evaluation.benchmark_strata import classify
from crowd_control_agent.experiments.benchmark_history_extension import extension
from crowd_control_agent.experiments.benchmark_sites import observations, worlds
from crowd_control_agent.orchestration.native_capacity import reserve_workers
from crowd_control_agent.orchestration.benchmark_queries import price
from crowd_control_agent.provenance import read
from crowd_control_agent.simulation.bund_visits import visits
from crowd_control_agent.simulation.paired_history import platform_stock


ROOT = Path(__file__).resolve().parents[1]
PROTOCOL = read(ROOT/"config/experiments/protocols/trc_sites.json")


def test_host_capacity_limits_jobs_and_total_threads_across_batches(tmp_path):
    for jobs, threads in [(3, 8), (2, 6), (0, 8), (1, 4), (1, 16), (1, 17)]:
        with pytest.raises(ValueError), reserve_workers(jobs, threads, tmp_path):
            pass
    with reserve_workers(1, 8, tmp_path):
        with pytest.raises(RuntimeError), reserve_workers(2, 8, tmp_path):
            pass
        with reserve_workers(1, 8, tmp_path):
            with pytest.raises(RuntimeError), reserve_workers(1, 8, tmp_path):
                pass
    with reserve_workers(2, 8, tmp_path):
        with pytest.raises(RuntimeError), reserve_workers(1, 8, tmp_path):
            pass


def test_budget_prices_matched_queries_and_replays_only_once():
    trace = {"0/usual": {}, "0/open_west": {}}
    assert price(trace, 2, 0, "open_west", "usual") == "0/open_west"
    with pytest.raises(ValueError, match="exhausted"):
        price(trace, 2, 1, "usual", "usual")
    with pytest.raises(ValueError, match="baseline"):
        price(trace, 3, 1, "open_west", "usual")


def test_registered_worlds_and_histories_are_distinct_and_budgets_are_partial():
    seeds = []
    for site in PROTOCOL["sites"].values():
        cells = worlds(site)
        assert len(cells) == len({repr(w) for w in cells})
        assert max(PROTOCOL["proposed_query_budgets"]) < len(cells)*len(site["controls"])
        for key in ("first_history_seed", "first_order"):
            seeds.extend(range(site[key], site[key]+site["histories"]))
    assert len(set(seeds)) == len(seeds)
    extra = extension(ROOT,PROTOCOL)
    assert len(set(extra["warm_arrivals"])) == len(extra["warm_arrivals"])


def test_partial_reversal_does_not_prove_the_absence_of_other_safe_controls():
    site = {"axes":{"x":[0,1]}, "controls":["usual","loop","meter"]}
    def row(world, control, streak):
        return dict(world=world,control=control,public="p",demand=str(world),order=1,exit=10,streak=[streak])
    panel = [row(w,"usual",0) for w in (0,1)] + [row(0,"loop",0), row(1,"loop",11)]
    result = classify("gorge",site,panel)
    assert result["category"] == "unresolved" and result["pass_fail_witnesses"] == {"loop":[0,1]}
    assert classify("gorge",site,panel+[row(0,"meter",12)])["category"] == "no_common_alternative_with_reversal"


def test_platform_stock_is_physical_and_independent_of_subsequent_arrivals():
    cfg = {"platform_stock": 24, "cutoff_s": 30, "car_centres_x_m": [-24,-8,8,24]}
    batches = [platform_stock(cfg, i, 30) for i in range(31)]
    assert all(not b for b in batches[:28]) and not batches[-1]
    assert len(batches[28]) == len(batches[29]) == 12
    assert {r[0] for b in batches for r in b} == {"NorthPlatform","SouthPlatform"}


def test_bund_future_load_does_not_change_past_visitors_or_force_a_passage():
    cfg = read(ROOT/"config/experiments/bund_waterfront.json")
    site = PROTOCOL["sites"]["bund_waterfront"]
    cfg.update(south_od=site["south_od"], local_exits=site["north_exits"])
    low = visits(dict(cfg, future_arrival_probability=.3), "shifted_long", 42)
    high = visits(dict(cfg, future_arrival_probability=.8), "shifted_long", 42)
    assert [r for r in low if r["at"] < cfg["issue_s"]] == [r for r in high if r["at"] < cfg["issue_s"]]
    assert len(low) < len(high)
    assert set(site["activity_portals"]) <= {r["final"] for r in high}
    assert all("Channel" not in r["final"] for r in high)


def test_inspection_uses_its_own_release_clock_and_coupled_count_error(tmp_path):
    path = tmp_path/"frames.csv"
    path.write_text("second,west,east\n"+"".join(f"{t},{100+t},10\n" for t in range(1,51)))
    case = {"cut": 30, "lag": 2, "visible": ["west","east"], "history_seed": 42}
    packet = observations(path, case, {"inspection": ["west"]}, PROTOCOL)
    assert all(r[1] <= 30 for r in packet["0.15"]["at_issue"])
    assert packet["0"]["at_inspection"] == [[48,50,"west",148]]
    assert packet == observations(path, case, {"inspection": ["west"]}, PROTOCOL)
    assert any(r[-1] != s[-1] for r,s in zip(packet["0"]["at_issue"],packet["0.15"]["at_issue"]))


def test_queue_cost_and_hard_spatial_screen_are_separate():
    common = {"public":"p", "demand":"d", "order":1, "exits":8, "spatial_pass":True}
    result = comparison("bund_waterfront", dict(common,cost_by_terminal_weight={"60":100}),
                        dict(common,cost_by_terminal_weight={"60":80}))
    assert not result["passes"] and result["service_cost_change_person_s"] == {"60":20}
    with pytest.raises(ValueError):
        comparison("gorge", dict(common, demand="another"), common)


def test_cross_channel_pairing_uses_visit_identity_and_reopening(tmp_path):
    base, other = tmp_path/"base", tmp_path/"other"
    for path, ids, entries in ((base,[1,2],[(121,1,6),(140,2,6)]),
                               (other,[9,8],[(170,9,7),(211,8,6)])):
        path.mkdir()
        (path/"events.csv").write_text("id,visit,event\n"+"".join(f"{a},{i},birth\n" for i,a in enumerate(ids)))
        (path/"crossings.csv").write_text("second,id,channel,side\n"+"".join(f"{t},{a},{ch},up\n" for t,a,ch in entries))
    assert paired_crossings(base,other,120,90)["6_up"] == {"7_during":1,"6_after":1}
