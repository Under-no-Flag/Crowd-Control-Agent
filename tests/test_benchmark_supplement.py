from pathlib import Path
from types import SimpleNamespace
from xml.etree import ElementTree as ET

import pytest

from crowd_control_agent.analysis.benchmark_supplement import coach_selection
from crowd_control_agent.evaluation.inspection_oracle import inspect_case
from crowd_control_agent.experiments.amended_benchmark import AmendedBenchmark
from crowd_control_agent.experiments.bund_inspection_clock import build_models
from crowd_control_agent.experiments.gorge_arrivals import bridge_load
from crowd_control_agent.experiments.publication_benchmark import PublicationBenchmark
from crowd_control_agent.experiments.serial_benchmark import SerialBenchmark
from crowd_control_agent.orchestration.native_source_profile import enrolled_sources, source_digests
from crowd_control_agent.provenance import read, sha, write
from crowd_control_agent.simulation.massmotion import run_native_job


ROOT = Path(__file__).resolve().parents[1]


def test_failed_disk_flush_preserves_previous_checkpoint(tmp_path, monkeypatch):
    target = tmp_path / "checkpoint.json"
    write(target, {"measured": 1})

    def fail_flush(fd):
        raise OSError("disk flush failed")

    monkeypatch.setattr("crowd_control_agent.provenance.os.fsync", fail_flush)
    with pytest.raises(OSError, match="disk flush failed"):
        write(target, {"measured": 2})
    assert read(target) == {"measured": 1}
    assert list(tmp_path.iterdir()) == [target]


def test_light_envelopes_keep_all_worlds_and_existing_history_assignments(tmp_path):
    bank = AmendedBenchmark(ROOT, tmp_path, read(ROOT / "config/experiments/protocols/trc_balanced.json"))
    bank.parent.assignment = {site: [dict(source=h, seed=1000+h, order=10000+100*h) for h in range(1, 13)]
                              for site in bank.design["sites"]}
    for split, per_side in (("development", 3), ("test", 2)):
        sides = []
        for site in ("station", "bund_waterfront"):
            for h in range(1, bank.histories(split, site)+1):
                task = bank.task(split, site, h)
                if h <= bank.parent.histories(split, site):
                    parent = bank.parent.task(split, site, h)
                    assert (task["seed"], task["order"], task["overrides"]) == (
                        parent["seed"], parent["order"], parent["overrides"])
                    if task["group"] != 0:
                        assert task == parent
                if task["group"] == 0:
                    assert len(task["states"]) == 8
                    if site == "station":
                        sides.append(tuple(sorted({w["west_percent"] for w in task["states"]})))
                    else:
                        assert {w["dwell_max_s"] for w in task["states"]} == {48, 52}
        assert sides.count((18, 24)) == sides.count((76, 82)) == per_side


def test_delayed_waterfront_gates_keep_the_regular_issue_event(tmp_path):
    ordinary, split = tmp_path / "ordinary.mm", tmp_path / "split.mm"
    def model(file, start, command):
        objects = ET.Element("Objects")
        for i, (name, time) in enumerate((("SixRestrictUp", start), ("SixRestore", start+90))):
            event = ET.SubElement(objects, name)
            for key, val in {"Name":name, "ID":str(i+1), "GlobalID":str(i),
                             "time":str(time), "command":command if i==0 else "open"}.items():
                ET.SubElement(event, key, v=val)
        doc = ET.Element("Project")
        doc.append(objects)
        ET.ElementTree(doc).write(file)
    model(ordinary, 120, "open")
    model(split, 140, "restrict")
    dest = tmp_path / "delayed"
    build_models(ordinary, split, dest)
    assert sha(dest / "both.mm") == sha(ordinary)
    objects = ET.parse(dest / "split.mm").find("Objects")
    assert [(int(e.find("time").get("v")), e.find("command").get("v")) for e in objects] == [
        (140, "restrict"), (230, "open"), (120, "open")]
    assert len({e.find("ID").get("v") for e in objects}) == 3
    (dest / "both.mm").write_bytes(b"changed model")
    with pytest.raises(ValueError, match="changed"):
        build_models(ordinary, split, dest)


@pytest.mark.parametrize("joint,expected", [(True, ["east"]), (False, [])])
def test_inspection_requires_one_delayed_action_across_compatible_orders(tmp_path, joint, expected):
    packet = {"0": [[48,50,"gate",3]], "0.15": [[48,50,"gate",3]]}
    states = [dict(id=i) for i in range(2)]
    controls = ["usual", "east", "west"]
    bank = SimpleNamespace(store=tmp_path, base=dict(sites={"station":{"controls":controls}},
        relative_sensor_errors=[0,0.15]), design={"delay_s":20}, templates={"station":{"cut":30}},
        test={"replicates":[0,1]}, task=lambda *args: {"states":states, "seed":15})
    for rep in (0,1):
        write(tmp_path / f"oracle/test/station/h01/r{rep}.json", {"acquired":[[0,"usual"],[1,"usual"]]})
    def branch(split, site, history, state, action, rep=0, delay=0):
        assert delay == (0 if action=="usual" else 20)
        folder = tmp_path / str(state["id"]) / str(rep) / action
        write(folder / "inspection.json", packet)
        write(folder / "capacity.json", {"passes":True})
        (folder / "frames.csv").write_text("second,gate\n48,3\n50,3\n")
        passing = action == ("east" if joint or rep==0 else "west")
        return dict(public="past", demand=str(state["id"]), order=rep,
                    cost=80 if passing else 100, exit=15, peak=[1,2], database=str(folder)), folder
    bank.branch = branch
    result = inspect_case(bank, "station", 1, tmp_path)
    assert result["common"] == {"0":expected, "0.15":expected}
    if joint:
        assert result["exhaustive"]
        assert len(result["examined"]) == 4


def test_bridge_relief_starts_at_cutoff_in_native_frames(tmp_path):
    write(tmp_path / "run_job.json", {"config":{"fps":5, "cutoff_s":2, "duration_s":5}})
    (tmp_path / "archive_counts.csv").write_text("frame,cell0,cell1,cell2,cell3,cell4\n"
        "4,99,0,0,0,0\n9,99,0,0,0,0\n14,14,0,0,0,0\n19,0,17,0,0,0\n24,15,0,0,0,0\n")
    assert bridge_load(tmp_path, 15) == {"peak":17, "seconds":2}


def test_scenic_extension_keeps_core_and_uses_private_reference_orders(tmp_path):
    spec = read(ROOT / "config/experiments/protocols/trc_publication.json")
    spec["gorge"] = dict(viewers=36, development=[{"seed":38100000,"order":48100000,"warm_arrivals":29}],
        test=[{"warm_arrivals":23}], axes={"arrival":["convoy"], "post_arrivals":[96],
        "existing_residual_s":[[12,20],[15,23]], "new_dwell_s":[[8,16],[10,18]]})
    bank = PublicationBenchmark(ROOT, tmp_path, spec)
    bank.core.parent.assignment = {s:[dict(source=i,seed=i,order=100*i) for i in range(1,13)]
                                   for s in bank.design["sites"]}
    bank.extra_seeds = [[76123456,78123400]]
    assert bank.task("test","gorge",12) == bank.core.task("test","gorge",12)
    assert bank.task("development","gorge",19)["order"] == 48100000
    extra = bank.task("test","gorge",13)
    assert (extra["seed"],extra["order"]) == tuple(bank.extra_seeds[0])
    assert extra["overrides"] == {"warm_arrivals":23}
    assert len(extra["states"]) == 4 and bank.physical_source("test","gorge",13) is None
    assert bank.physical_source("test","bund_waterfront",1) is bank.core
    bank.spec["gorge"]["timetable"]={"convoy_starts_s_after_cutoff":[0,12,24],"convoy_duration_s":8}
    view,timetable=bank.public_context("test","gorge",13)
    assert timetable["convoy_duration_s"]==8
    assert Path(view.templates["gorge"]["model"])==bank.store/"design/coach_timetable.json"
    assert bank.public_context("test","gorge",12)==(bank,None)
    bank.spec["gorge"]["timetable"]={"convoy_starts_s_after_cutoff":[0,54],"convoy_duration_s":16}
    view,_=bank.public_context("test","gorge",13)
    state={**extra["states"][0],"post_arrivals":144}
    with pytest.raises(ValueError,match="whole visitors"):
        view.validate_state("gorge",state)
    bank.spec["gorge"]["prior"]={"new_dwell_s":[300,360]}
    bank.design["sites"]["gorge"]["prior"].update(bank.spec["gorge"]["prior"])
    original,_=bank.public_context("test","gorge",12)
    assert original.design["sites"]["gorge"]["prior"]["new_dwell_s"]==[8,100]


def test_restart_inherits_only_complete_history_orders(tmp_path):
    old=AmendedBenchmark(ROOT,tmp_path,read(ROOT/"config/experiments/protocols/trc_balanced.json"))
    current=SerialBenchmark(old,"example16")
    assert current.thread_policy["threads"]=={"development":16,"test":16}
    folder=old.store/"case_seals/test/bund_waterfront/h03"
    write(folder/"r0.json",{"certificate":"first"})
    assert current.physical_source("test","bund_waterfront",3) is None
    write(folder/"r1.json",{"certificate":"second"})
    assert current.physical_source("test","bund_waterfront",3) is old


def test_enrolled_source_accepts_only_line_ending_equivalence(tmp_path):
    f=tmp_path/"engine.py"
    f.write_bytes(b"threads = 16\r\n")
    original=sha(f)
    write(tmp_path/"design/registration.json",{"native":{"inputs":{"engine.py":original}}})
    with enrolled_sources(tmp_path):
        f.write_bytes(b"threads = 16\n")
        assert source_digests(tmp_path,[f])["engine.py"]==original
        assert read(tmp_path/"design/source_line_endings.json")["engine.py"]["current"]==sha(f)
        f.write_bytes(b"threads = 4\n")
        assert source_digests(tmp_path,[f])["engine.py"]==sha(f)!=original


def test_implicit_threads_can_reuse_their_own_native_receipt(tmp_path):
    job={"mode":"run","config":{"fps":5},"geometry":[(0,1,2)]}
    write(tmp_path/"run_job.json",{**job,"config":{"fps":5,"simulation_threads":16}})
    write(tmp_path/"run_receipt.json",{"success":True,"simulation_threads":16})
    write(tmp_path/"run_files.json",{"run_receipt.json":sha(tmp_path/"run_receipt.json")})
    assert run_native_job(tmp_path,job,[],None,"GORGE_JOB")["simulation_threads"]==16
    with pytest.raises(ValueError,match="Changed archived"):
        run_native_job(tmp_path,{**job,"config":{"fps":1}},[],None,"GORGE_JOB")


@pytest.mark.parametrize("last_passes",[True,False])
def test_coach_family_qualifies_at_every_registered_warm_load(tmp_path,last_passes):
    spec=dict(id="coaches",profiles=[{"post":96}],loads=[dict(viewers=44,warm=w,existing=[30,40]) for w in (23,30)],
              development=[[11,21],[12,22]],qualification_warm_arrivals=[23,30],require_full_clearance=True)
    store=tmp_path/spec["id"]
    enrollment=store/"registration/design.json"
    write(enrollment,{"spec":spec})
    write(tmp_path/"config/experiments/protocols/gorge_positive_selection.json",{"score":"worst pair"})
    for i in (1,2):
        for h in (1,2):
            folder=store/f"c{i:02}"/f"h{h:02}"
            write(folder/"pair.json",dict(passes=True,useful=True,actual_closures=1,completed_change=0,
                baseline={"seconds":24,"peak":20},controlled={"seconds":16,"peak":17}))
            write(folder/"seal.json",dict(pair=sha(folder/"pair.json"),registration=sha(enrollment)))
            for action in ("two_way","meter"):
                final=99 if (i,h,action)==(2,2,"meter") and not last_passes else 100
                write(folder/action/"result.json",dict(demand="roster",arrived=100,final=final))
    args=SimpleNamespace(workspace=tmp_path,out=tmp_path,config=None,workers=None,
                         policy=None,assessment=None,initializer=None,bank_dir=None)
    ranking=coach_selection(args,spec)
    assert ranking["pairs"]==4 and ranking["useful_pairs"]==(4 if last_passes else 3)
    if last_passes:
        assert ranking["selected"]["rank"]==[0,8,3]
        assert ranking["selected"]["warm_confirmation"]==[23,30]
    else:
        assert ranking["selected"] is None
