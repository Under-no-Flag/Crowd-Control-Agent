from pathlib import Path
import sqlite3
from copy import deepcopy

import pytest

from crowd_control_agent.evaluation.conditional_test import compatible, score
from crowd_control_agent.evaluation.entry_counter import verified_entry_prefix
from crowd_control_agent.experiments.conditional_sites import ConditionalSites
from crowd_control_agent.experiments.conditional_test_split import Benchmark
from crowd_control_agent.experiments.benchmark_revision import RevisedBenchmark
from crowd_control_agent.experiments.benchmark_provenance import register_native_design
from crowd_control_agent.experiments.benchmark_threads import thread_count
from crowd_control_agent.orchestration.conditional_queries import access
from crowd_control_agent.provenance import read, write


ROOT = Path(__file__).resolve().parents[1]


def test_threads_match_between_queries_and_scoring_for_each_history():
    policy = read(ROOT/"config/experiments/protocols/trc_native_threads.json")
    four_thread_histories = 0
    for site in ("station", "gorge", "bund_waterfront"):
        for h in range(1, 13):
            expected = 1 if (site, h) == ("station", 1) else 4
            for split in ("test", "probes/t/example"):
                assert thread_count(policy, policy["design"], split, site, h) == expected
            for split in ("development", "probes/d/example"):
                assert thread_count(policy, policy["design"], split, site, h) == 1
            four_thread_histories += expected == 4
    assert four_thread_histories == 35


def test_revised_envelopes_preserve_parent_evidence_and_physical_units(tmp_path):
    revised = RevisedBenchmark(ROOT, tmp_path, read(ROOT/"config/experiments/protocols/trc_confirmatory.json"))
    assert revised.store != revised.parent.store
    assert revised.capacity == revised.parent.capacity
    assert revised.test["first_order"] != revised.parent.test["first_order"]
    for site in revised.design["sites"]:
        for h in range(1,1+revised.histories("development",site)):
            old = revised.parent.task("development",site,h)
            new = revised.task("development",site,h)
            assert (old["seed"],old["order"],old["group"]) == (new["seed"],new["order"],new["group"])
            if site=="station":
                assert new == old
            for state in new["states"]:
                revised.validate_state(site,state)
            if site=="gorge" and new["group"]==0:
                assert {s["post_arrivals"] for s in new["states"]} == {96}
                assert {s["post_arrivals"] for s in old["states"]} == {240,288}


def test_private_test_assignment_is_frozen_and_disjoint(tmp_path, monkeypatch):
    bank = Benchmark(ROOT, tmp_path)
    monkeypatch.setattr(ConditionalSites, "prepare", lambda b: write(b.store/"design/registration.json", {}))
    bank.prepare()
    first = read(bank.store/"curator/test_commitment.json")
    for site in bank.design["sites"]:
        tasks = [bank.task("test", site, h) for h in range(1, 13)]
        assert sorted(t["group"] for t in tasks) == [0]*4 + [1]*4 + [2]*4
        assert len({t["seed"] for t in tasks}) == 12
        assert len({t["order"]+r for t in tasks for r in bank.test["replicates"]}) == 24
        assert not {t["seed"] for t in tasks}.intersection(
            bank.task("development", site, h)["seed"] for h in range(1, bank.histories("development", site)+1))
        for task in tasks:
            for state in task["states"]:
                bank.validate_state(site, state)
    bank.prepare()
    assert read(bank.store/"curator/test_commitment.json") == first


def test_public_query_charges_independent_cells_and_seals_inspection(tmp_path, monkeypatch):
    bank = ConditionalSites(ROOT, tmp_path)
    write(bank.store/"design/registration.json", {"id":"test"})
    write(bank.store/"evaluation_design/v2/registration.json", {"id":"rules"})
    bank.design["budgets"] = [2]
    source = tmp_path/"fixture"
    write(source/"observations.json", {"0": [[1,2,"west",30]], "0.15": [[1,2,"west",33]]})
    write(source/"inspection.json", {"0": [[48,50,"west",45]], "0.15": [[48,50,"west",42]]})
    write(source/"capacity.json", {"passes":True})
    calls = []

    def native(sim, split, site, history, state, action, rep=0, delay=0):
        if split.startswith("probes/"):
            assert len(split) < 30
        order = sim.task(split, site, history)["order"] + rep
        calls.append((action, order))
        return {"cost":12, "exit":10, "peak":[1,2], "database":"db", "order":order}, source

    monkeypatch.setattr(ConditionalSites, "branch", native)
    monkeypatch.setattr(Benchmark, "branch", native)
    trial = {"trial":"participant"}
    packet = access(bank, "register", dict(trial, site="station", history=1, budget=2, sensor_error=0.15))
    assert packet["at_issue"] == [[1,2,"west",33]]
    assert not {"worlds","states","history_seed","order","level","group"} & packet.keys()
    state = {"platform_stock":3, "west_percent":47, "pulse_duration_s":5}
    assert state not in bank.task("development","station",1)["states"]
    req = dict(trial, state=state, past_load={"precut_hall_arrivals_per_s":2}, control="open_east")
    assert access(bank,"query",req)["used"] == 1
    assert access(bank,"query",dict(req,replicate=0))["used"] == 1
    assert access(bank,"query",dict(req,replicate=1))["used"] == 2
    assert calls[1][1] == calls[0][1]+32 and calls[2][1] == calls[1][1]+1
    with pytest.raises(ValueError, match="exhausted"):
        access(bank,"query",dict(req,control="usual"))
    assert access(bank,"inspect",trial)["at_inspection"] == [[48,50,"west",42]]
    decision = access(bank,"submit",dict(trial,decision="open_east"))
    assert (decision["delay_s"], decision["native_calls"]) == (20,2)
    with pytest.raises(ValueError, match="sealed"):
        access(bank,"query",req)
    with pytest.raises(ValueError, match="changed"):
        access(bank,"submit",dict(trial,decision="usual"))


def test_inspection_conditions_on_timestamp_sensor_and_rounding():
    clean = [[48,50,"west",30]]
    assert compatible([[48,50,"west",34]], clean, 0.15)
    assert not compatible([[48,50,"west",36]], clean, 0.15)
    assert not compatible([[48,50,"west",31]], clean, 0)
    with pytest.raises(ValueError,match="clocks"):
        compatible([[50,50,"west",30]], clean, 0)


def test_public_plaza_admissions_exclude_initial_viewers_and_use_native_birth_frames(tmp_path):
    with sqlite3.connect(tmp_path/"gorge.mmdb") as db:
        db.executescript("""
            CREATE TABLE ObjectDB(ObjectID INTEGER, ObjectName TEXT);
            CREATE TABLE CurrentFloorStatesRTree(AgentID INTEGER, FirstFrame INTEGER, CurrentFloor INTEGER);
            INSERT INTO ObjectDB VALUES (1,'EntryPlaza'),(2,'FallsDeck');
            INSERT INTO CurrentFloorStatesRTree VALUES (1,0,2),(1,9,1),(2,5,1),(3,10,1);
        """)
    write(tmp_path/"run_job.json",{"config":{"fps":5}})
    packets = [[2,5,"plaza_admitted",1],[3,6,"plaza_admitted",2]]
    write(tmp_path/"observations.json",{"0":packets})
    assert verified_entry_prefix(tmp_path)==packets
    packets[0][-1]=2
    write(tmp_path/"observations.json",{"0":packets})
    with pytest.raises(ValueError,match="native births"):
        verified_entry_prefix(tmp_path)


def test_heldout_decision_executes_at_the_observed_clock(tmp_path, monkeypatch):
    bank = ConditionalSites(ROOT, tmp_path)
    write(bank.store/"design/registration.json", {"id":"test"})
    write(bank.store/"evaluation_design/v2/registration.json", {"id":"rules"})
    task = {"seed":19, "states":[{"kind":0},{"kind":1}]}
    monkeypatch.setattr(bank,"task",lambda *args:task)
    executed = []
    def branch(split,site,h,state,action,rep=0,delay=0):
        kind = state["kind"]
        folder = tmp_path/f"case_{kind}_{action}_{rep}_{delay}"
        write(folder/"observations.json", {"0":[[28,30,"west",3]]})
        write(folder/"inspection.json", {"0":[[48,50,"west",kind]]})
        write(folder/"capacity.json", {"passes":True})
        (folder/"frames.csv").write_text("second,west\n30,3\n50,1\n")
        if action!="usual":
            executed.append((kind, rep, delay))
        return dict(public="common",demand=str((kind,rep)),order=rep,
                    cost=100 if action=="usual" else 80,peak=[3,2],exit=9,database="native"), folder
    monkeypatch.setattr(bank,"branch",branch)
    req = {"trial":"heldout"}
    access(bank,"register",dict(req,site="station",history=1,split="test",budget=12,sensor_error=0))
    realized = access(bank,"inspect",req)["at_inspection"][0][-1]
    access(bank,"submit",dict(req,decision="open_east"))
    report = score(bank,"heldout")
    assert executed == [(realized,0,20),(realized,1,20)]
    assert report["all_compatible_pass"] and report["world_replicates"]==2


def test_waterfront_service_change_can_veto_a_space_passing_control():
    from crowd_control_agent.evaluation.capacity_strata import certificate
    before = dict(public="p",demand="d",order=3,spatial_pass=True,exits=100,
                  cost_by_terminal_weight={"60":1000})
    for after in (dict(before,exits=99),dict(before,cost_by_terminal_weight={"60":1001})):
        rows = {(0,"split"):after}
        assert certificate("bund_waterfront",["two_way","split"],1,rows,{})["category"]=="unresolved"
        rows[0,"two_way"] = before
        assert certificate("bund_waterfront",["two_way","split"],1,rows,{})["category"]=="other_no_common_alternative"


def test_same_landing_turnback_is_an_entry_but_never_a_completed_crossing(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT/"scripts"))
    from score_paper_b_scenic_gorge import physical
    with sqlite3.connect(":memory:") as db:
        db.executescript("""
            CREATE TABLE CurrentFloorStatesRTree(AgentID INTEGER, CurrentFloor INTEGER, FirstFrame INTEGER, LastFrame INTEGER);
            CREATE TABLE ObjectDB(ObjectID INTEGER,ObjectName TEXT);
            INSERT INTO ObjectDB VALUES (1,'FallsDeck'),(2,'TimberBridge');
            INSERT INTO CurrentFloorStatesRTree VALUES (1,1,0,0),(1,2,1,1),(1,1,2,3);
        """)
        cfg = dict(fps=1,duration_s=4,cutoff_s=1,control_at_s=0)
        args = (db,[{"closed_in":0}]*4,cfg)
        tail = ([1]*4,{1:True})
        r = physical(*args,"two_way",*tail)
        assert (r["turnbacks_to_deck"],r["return_bridge_crossings"],r["inward_bridge_crossings"]) == (1,0,0)
        with pytest.raises(ValueError,match="reverse crossing"):
            physical(*args,"loop",*tail)


def test_enrollment_migration_only_accepts_the_exact_verifier_correction(tmp_path):
    migration = read(ROOT/"config/experiments/protocols/trc_verifier_revision.json")
    original = {"design":{"threshold":25},"native":{"inputs":{}},"adapters":{}}
    corrected = deepcopy(original)
    for change in migration["files"]:
        old,new = original,corrected
        for k in change["keys"][:-1]:
            old,new = old[k],new[k]
        old[change["keys"][-1]] = change["previous_sha256"]
        new[change["keys"][-1]] = change["new_sha256"]
    path = tmp_path/"registration.json"
    write(path,original)
    register_native_design(ROOT,path,corrected)
    assert read(path)==original
    corrected["design"]["threshold"] += 1
    with pytest.raises(ValueError,match="outside"):
        register_native_design(ROOT,path,corrected)


def test_bund_cutoff_includes_only_ongoing_visits_and_ignores_future_events():
    from crowd_control_agent.evaluation.bund_dwell_support import cutoff_visits

    roster = [{"duration_u":0.5} for _ in range(4)]
    events = [
        {"event":"view", "second":70, "visit":0},
        {"event":"view", "second":75, "visit":1},
        {"event":"view", "second":120, "visit":2},
        {"event":"view", "second":121, "visit":3},
    ]
    expected = [[1,75,45], [2,120,0]]
    assert cutoff_visits(events, roster, 120, [50,50]) == expected
    assert cutoff_visits(events[:-1], roster, 120, [50,50]) == expected


def test_bund_ongoing_visit_requires_strictly_positive_remaining_time():
    from crowd_control_agent.evaluation.bund_dwell_support import partition

    states = [{"dwell_max_s":cap} for cap in (44,45,46,48)]
    assert partition(states, [[3,75,45],[4,115,5]]) == [2,3]
    assert partition(states, []) == [0,1,2,3]
    assert partition(states, [[3,72,48]]) == []


def test_bund_window_peak_time_keeps_all_candidates_inside_the_scored_window(tmp_path):
    from crowd_control_agent.experiments.bund_window import peak_times

    write(tmp_path/"result.json", {"entrance_peaks":{"6_down":51}})
    write(tmp_path/"run_job.json", {"config":{"issue_s":120}})
    (tmp_path/"archive_counts.csv").write_text("second,blocked\n120,53\n121,50\n391,51\n396,52\n")
    assert peak_times(tmp_path,"6_down") == {"peak":51,"possible_seconds":[391,396]}


def test_bund_window_rejects_unpaired_histories_and_spatial_service_tradeoff():
    from crowd_control_agent.experiments.bund_window import paired_result

    base = dict(public="p", demand="d", physical_history="x", births=1200, order=17, database="a",
                spatial_pass=True, entrance_peaks={}, local_streaks={}, exits=1100,
                cost_by_terminal_weight={"60":3000})
    after = dict(base, database="b", exits=1129, spatial_pass=False, entrance_peaks={"6_down":51})
    assert not paired_result(after,base)["passes"]
    with pytest.raises(ValueError,match="histories"):
        paired_result(dict(after,physical_history="y"),base)


def test_bund_window_common_requires_all_worlds_but_one_failure_is_decisive():
    from crowd_control_agent.evaluation.bund_window_summary import summarize_order

    measured = dict(passes=True,exits_change=0,cost_change=-2,baseline_spatial_pass=False)
    record = dict(complete=True,registered_worlds=2,common_durations=[90],pairs={"90":{"0":measured}})
    with pytest.raises(ValueError,match="Missing common"):
        summarize_order(record)
    record["pairs"]["90"]["1"]=dict(measured,passes=False)
    record["common_durations"]=[]
    assert summarize_order(record)["90"]["failure_worlds"]==["1"]
    record["pairs"]["90"].pop("0")
    assert summarize_order(record)["90"]["worlds_measured"]==1


def test_heldout_disposition_requires_two_final_orders(tmp_path):
    from types import SimpleNamespace
    from crowd_control_agent.evaluation.heldout_disposition import disposition

    bank = SimpleNamespace(store=tmp_path,test={"replicates":[0,1]})
    directory = tmp_path/"oracle/test/station/h01"
    row = dict(site="station",split="test",history=1,replicate=0,category="all_controls_overloaded",measured_cells=40)
    write(directory/"r0.json",row)
    assert disposition(bank,"station",1)["status"]=="pending"
    write(directory/"r1.json",dict(row,replicate=1,category="unresolved"))
    assert disposition(bank,"station",1)["status"]=="pending"
    write(directory/"r1.json",dict(row,replicate=1))
    assert disposition(bank,"station",1)["status"]=="classified"
