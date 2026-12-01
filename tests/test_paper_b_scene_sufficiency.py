from pathlib import Path
import sqlite3
from types import SimpleNamespace

import pytest

from crowd_control_agent.evaluation.gorge_metering import aggregate
from crowd_control_agent.evaluation.platform_readings import information_value, near_majority, possible_packets
from crowd_control_agent.evaluation.scene_sufficiency import rank_menu
from crowd_control_agent.evaluation.supplement_archives import verified_branch
from crowd_control_agent.experiments.gorge_early_meter import summary
from crowd_control_agent.orchestration.dense_development import DenseDevelopment
from crowd_control_agent.provenance import digest, sha, write


def test_camera_only_resolves_exit_direction_under_registered_condition():
    actions = ["west", "east"]
    rows = []
    for berth in actions:
        for direction in actions:
            rows.append(dict(
                state=dict(berth=berth, west_percent=76 if direction == "west" else 24),
                platform={side: 8 if side == berth else 0 for side in actions},
                results={side: {"passes": side == direction} for side in actions},
            ))
    assert set(possible_packets(rows[0], .15)) == {(7, 0), (8, 0), (9, 0)}
    for error in (0, .15):
        full = information_value(rows, actions, error)
        assert not full["halls_only"] and not full["any_packet"]
        near = information_value([r for r in rows if near_majority(r["state"])], actions, error)
        assert near["recovered_all"] and len(near["added_camera"]) == 2
        assert {tuple(g["common"]) for g in near["added_camera"]} == {("east",), ("west",)}
        # An existing common dispatch action must not be counted as a new recovery.
        for row in rows:
            row["results"]["dispatch"] = {"passes": True}
        assert not information_value(rows, [*actions, "dispatch"], error)["recovered_some"]


def test_ambiguous_integer_count_is_distinct_from_recovery_for_every_packet():
    rows = [{"platform": {"west": n, "east": 0}, "results": {
            "west": {"passes": n == 8}, "east": {"passes": n == 10}}} for n in (8, 10)]
    assert information_value(rows, ["west", "east"], 0)["every_packet"]
    noisy = information_value(rows, ["west", "east"], .15)
    assert noisy["recovered_some"] and not noisy["every_packet"]


def test_regret_and_rank_reversal_require_agreement_over_paired_orders():
    def cell(world, costs):
        return dict(world=world, **{a: dict(cost=v, passes=True, capacity=True) for a, v in zip(actions, costs)})

    actions = ["usual", "a", "b"]
    rows = [cell(0, (10, 0, 6)), cell(0, (10, 1, 7)),
            cell(1, (10, 8, 1)), cell(1, (10, 9, 1))]
    menu = rank_menu(rows, actions)
    assert menu["common"] == actions and menu["alternatives"] == ["a", "b"]
    assert menu["rank_reversals"] == [dict(actions=["a", "b"], low=-6, high=7, witnesses=[0, 1])]
    assert menu["minimax"] == ["b"]
    rows[0]["a"]["passes"] = False
    rows[0]["a"]["cost"] = -2
    assert rank_menu(rows, actions)["regrets"]["b"] == 8
    rows[0]["a"]["passes"] = True
    rows[0]["a"]["cost"] = 0
    rows[1] = cell(0, (10, 7, 7))
    assert rank_menu(rows, actions)["rank_reversals"] == []
    for row in rows:
        for action in actions:
            row[action]["passes"] = False
    assert rank_menu(rows, actions)["minimax"] == []


def test_scenic_stability_requires_one_threshold_in_both_future_orders(tmp_path):
    design = "registered"
    for rep in range(2):
        for world in range(4):
            cell = tmp_path/"test"/"h01"/f"r{rep}"/f"w{world:02}"
            pairs = {}
            for action in ("early_10", "early_12", "usual_meter"):
                # Each early threshold works on a different order. The usual one never closes.
                strict = (action == ("early_10", "early_12")[rep] and world < 2)
                pairs[action] = dict(
                    baseline={"seconds": 10}, controlled={"seconds": 5 if strict else 10},
                    passes=True, strict=strict, cleared=True, actual_closures=int(strict),
                    completed_change=0, plaza_peak=[0, int(strict)], plaza_person_s_change=int(strict),
                )
            write(cell/"pairs.json", dict(prefix="shared", pairs=pairs))
            write(cell/"seal.json", dict(design=design, result=sha(cell/"pairs.json")))
    split = summary(tmp_path, {"existing_residual_s": [1, 2], "new_dwell_s": [1, 2]},
                    {"orders": [0, 1]}, {"test": [[1, 2]]}, design)["test"]
    public = aggregate(split)
    assert public["stable"] == 0 and public["all_clear_stable"] == 0
    assert "cases" not in public
    assert public["thresholds"]["early_10"]["strict_world_orders"] == 2
    assert public["thresholds"]["usual_meter"]["triggered"] == 0


def test_dense_budgets_accept_only_enrolled_development_histories():
    class Source(SimpleNamespace):
        def task(self, split, site, history):
            return split, site, history

    source = Source(store=Path("source"), core=SimpleNamespace(design={"replicates": 16}), thread_policy={})
    config = dict(id="dense", search_replicates=[0, 7], confirmation_replicates=[8, 15])
    diagnostic = dict(budgets=[6, 12, 18, 24, 36], dense_worlds={"station": 48})
    release = {"station": {"histories": {
        "h01": {"0": {"worlds": 8, "certificate": "light"}},
        "h02": {"0": {"worlds": 48, "certificate": "middle"}}}}}
    bank = DenseDevelopment(source, config, diagnostic, release)
    assert bank.task("development", "station", 2) == ("development", "station", 2)
    for split, history in (("test", 2), ("development", 1), ("development", True)):
        with pytest.raises(ValueError, match="middle-band development"):
            bank.task(split, "station", history)
    with pytest.raises(ValueError, match="disjoint"):
        DenseDevelopment(source, {**config, "confirmation_replicates": [7, 15]}, diagnostic, release)


def test_native_supplement_verification_checks_engine_receipt_and_sensor_product(tmp_path):
    database = tmp_path/"station.mmdb"
    with sqlite3.connect(database) as con:
        con.execute("create table Frames (FrameNumber integer, FrameBlob blob)")
        con.execute("insert into Frames values (0, ?)", (b"native positions",))
    db_hash = sha(database)
    packet = {"0": [[1, 1, "hall", 3]]}
    write(tmp_path/"observations.json", packet)
    write(tmp_path/"result.json", dict(database=db_hash, public=digest(packet)))
    write(tmp_path/"run_job.json", {"config": {"fps": 1, "simulation_threads": 16}})
    write(tmp_path/"run_receipt.json", dict(success=True, simulation_threads=16))
    write(tmp_path/"sensors_native.json", [3])
    write(tmp_path/"run_files.json", {"station.mmdb": db_hash, "run_receipt.json": sha(tmp_path/"run_receipt.json")})
    write(tmp_path/"sensors_files.json", {"sensors_native.json": sha(tmp_path/"sensors_native.json")})
    _, _, manifests = verified_branch(tmp_path, "station", db_hash, 1)
    assert set(manifests) == {"run", "sensors"}
    write(tmp_path/"run_job.json", {"config": {"fps": 1, "simulation_threads": 4}})
    with pytest.raises(ValueError, match="thread receipt"):
        verified_branch(tmp_path, "station", db_hash, 1)
    write(tmp_path/"sensors_native.json", [4])
    with pytest.raises(ValueError, match="sensors product"):
        verified_branch(tmp_path, "station", db_hash, 1)
