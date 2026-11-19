"""Read back each held-out L3 counterfactual after both policy files are sealed."""
import os
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
from statistics import mean

from audit_paper_b_bund_partition_load import measure
from check_paper_b_baseline_t07 import frames
from package_paper_b_scene_bank import check_database
from paper_b_pilot import ROOT, CONSOLE, dump
from run_paper_b_bund_direction import load, sha
from run_paper_b_l3_shared_service import paths, unchanged
from score_paper_b_l3_shared_service import verify_decisions
from summarize_paper_b_bund_direction import command, restore_camera_rounding
from verify_paper_b_bund_service_archive import reconstruct


def sdk(script, directory, env_name, log):
    command([CONSOLE,"--project",CONSOLE.parent / "Examples/Journey_Simple.mm",
             "--scriptfile",ROOT / "scripts" / script],directory / log,
            dict(os.environ,BUND_REPO=str(ROOT),**{env_name:str(directory)}))


def validate_native(cfg, out, native):
    records = []
    windows = []
    for item in cfg["histories"]:
        h = item["id"]
        base = native / "public" / h
        model = load(base / "effective_config.json")
        actions = model["controls"]
        cut = model["cutoff_s"]
        early = cfg["offset_s"] + cfg["publication_s"] + cfg["execution_s"]
        ordinary = base / "reference" / actions[0]
        initial = frames(ordinary)
        base_load = measure(ordinary,cut,cfg["score_s"])
        prefix_sha = sha(ordinary / "trajectories.csv")
        for stage in ("public", "original", "early"):
            folder = native / stage / h
            effective = load(folder / "effective_config.json")
            expected = dict(model,control_s=early) if stage == "early" else model
            assert effective == expected and effective["seed"] == item["seed"]
            manifest = load(folder / "manifest.json")
            assert all(sha(ROOT / p) == val for p,val in manifest["input_hashes"].items())
            freeze = {"public":"native_registration.json","original":"fixed_seal.json","early":"rolling_seal.json"}[stage]
            assert (folder/"effective_config.json").stat().st_mtime_ns >= (out/freeze).stat().st_mtime_ns
            branches = [Path(p).parent for p in manifest["branches"]]
            branches = branches[:1] if stage == "public" else branches[1:]
            restore_camera_rounding(folder,branches,effective)
            audit = native / "reopen" / h / stage
            unchanged(audit / "manifest.json", dict(branches=[str(b / "run_config.json") for b in branches],
                                                    effective_protocol=effective))
            sdk("verify_paper_b_replays_sdk.py",audit,"PAPER_B_EXPERIMENT","reopen.log")
            replay = load(audit / "replay_sdk_verification.json")
            assert replay["success"] and len(replay["projects"]) == len(branches)
            for b in branches:
                index = actions.index(b.name)
                proc = load(b / "process_report.json")
                rep = load(b / "run_report.json")
                assert proc["exit_code"] == 0 and rep["success"] and rep["native_done"] and not rep["issues"]
                assert rep["observed_gate_violations"] == 0 and sha(b / "trajectories.csv") == prefix_sha
                physical = None
                if index:
                    # Opposite flows resume only when there is an actual crossing to observe.
                    direction = b.name.split("_")[0]
                    entries = rep["physical_entries"]
                    assert sum(rep["rerouted"]) > 0
                    assert any(p=="control" and c==model["study_channel"] and side==direction and n>0
                               for p,c,side,n in entries)
                    physical = sum(n for p,c,side,n in entries if p=="recovery" and c==model["study_channel"] and side!=direction)
                series = frames(b)
                assert [r["second"] for r in series] == list(range(cut-model["history_s"],rep["final_second"]+1))
                assert all(r==s for r,s in zip(series,initial,strict=True) if r["second"]<=cut)
                for r,s in zip(series,initial,strict=True):
                    assert (r["up_requests"],r["down_requests"]) == (s["up_requests"],s["down_requests"])
                    assert r["active"]+r["exited"] == 2*model["initial_per_level"]
                if stage == "early":
                    fixed = native / "original" / h / "reference" / b.name
                    assert all(r==s for r,s in zip(series,frames(fixed),strict=True) if r["second"]<=cut+early)
                    dest = native / "observed_prefixes" / h / str(index)
                    dest.mkdir(parents=True,exist_ok=True)
                    windows.append(dict(history=h,start=index,database=str(b/"behavior.mmdb"),
                                   windows=[dict(folder=str(dest),observed_end=cut+cfg["offset_s"],history_s=cfg["clip_s"])]))
                minimum = check_database(b / "behavior.mmdb", 1, rep["final_second"])
                assert minimum == rep["minimum_active"] and minimum > 5000
                result = reconstruct(b,effective,cfg["score_s"])
                end = next(r for r in series if r["second"] == cut+cfg["score_s"])
                outstanding = end["unfinished_first_trips"]
                assert outstanding == end["up_requests"]+end["down_requests"]-result["completed"]
                load_trace = base_load if not index else measure(b,cut,cfg["score_s"])
                shift = [sum(r[i]-s[i] for r,s in zip(load_trace,base_load,strict=True)) for i in range(3)]
                checkpoints = {str(t):sum(r["unfinished_first_trips"] for r in series if cut<r["second"]<=cut+t)
                               for t in (early,140,cfg["score_s"])}
                assert checkpoints[str(cfg["score_s"])] == result["burden"]
                records.append(dict(history=h,start=index,timing=stage,minimum=minimum,
                                    seconds=rep["final_second"],native_wall_s=proc["elapsed_s"],
                                    restored_entries=physical,remaining_at_horizon=outstanding,
                                    max_abs_mean_regional_change=max(map(abs,shift))/cfg["score_s"],
                                    regional_opposite_signs=min(shift)<0<max(shift),
                                    service_checkpoints=checkpoints,
                                    switches=2*int(index!=0),**result))
    audit = native / "observed_prefixes"
    unchanged(audit / "sources.json", windows)
    sdk("export_paper_b_feedback_frames_sdk.py",audit,"PAPER_B_FEEDBACK_WINDOWS","export.log")
    assert load(audit / "archive_export.json")["success"]
    for row in windows:
        f = Path(row["windows"][0]["folder"]) / "trajectories.csv"
        earlier = native / "packets/projection_input" / row["history"] / f"p{row['start']}" / str(cfg["offset_s"]) / f.name
        assert sha(f) == sha(earlier)
    unchanged(out / "native_scores.json",records)
    return records


def summarize(cfg, out, records):
    scores = {(r["history"],r["start"],r["timing"]):r for r in records}
    event_scores = defaultdict(list)
    policy_scores = []
    fixed, rolling = [load(out / (p+".json")) for p in ("fixed","rolling")]
    for before,after in zip(fixed,rolling,strict=True):
        h, start, budget = (before[k] for k in ("history","start","budget"))
        assert all(before[k]==after[k] for k in ("history","start","budget","initial_sha"))
        assert not before["feedback_sha"] and len(after["feedback_sha"]) == 2
        default = scores[h,0,"public"]["burden"]
        for method in before["decisions"]:
            old,new = (r["decisions"][method] for r in (before,after))
            work_cells = {(w,t) for decision in (old,new) for w,t,value in decision["log"]}
            pair = []
            for decision in (old,new):
                assert len(decision["log"])<=budget
                run = scores[h,start,decision["action"]]
                pair.append(run["burden"]+cfg["switch_person_s"]*run["switches"]-default)
            row = dict(history=h,start=start,budget=budget,method=method,fixed_status=old["status"],
                       rolling_status=new["status"],fixed_action=old["action"],rolling_action=new["action"],
                       queries_fixed=len(old["log"]),queries_rolling=len(new["log"]),fixed_minus_ordinary=pair[0],
                       distinct_cells_over_two_issues=len(work_cells),
                       rolling_minus_ordinary=pair[1],rolling_minus_fixed=pair[1]-pair[0])
            policy_scores.append(row)
            event_scores[method,budget,h].append(row)
    summaries = []
    events = []
    for (method,budget,h), rows in event_scores.items():
        assert {r["start"] for r in rows} == {1,2}
        events.append(dict(history=h,method=method,budget=budget,**{k:mean(r[k] for r in rows) for k in
                 ("fixed_minus_ordinary","rolling_minus_ordinary","rolling_minus_fixed","queries_fixed","queries_rolling")}))
    for method,budget in sorted({(r["method"],r["budget"]) for r in events}):
        strata = [r for r in policy_scores if (r["method"],r["budget"]) == (method,budget)]
        selected = [r for r in events if (r["method"],r["budget"]) == (method,budget)]
        diff = [r["rolling_minus_fixed"] for r in selected]
        # Descriptive event-level range. All 4-event paired bootstrap resamples preserve assigned starts.
        boot = sorted(mean(values) for values in product(diff,repeat=len(diff)))
        summaries.append(dict(method=method,budget=budget,n_histories=len(diff),
                 delta=mean(diff),event_range=[min(diff),max(diff)],paired_bootstrap_percentiles=[boot[int(.025*len(boot))],boot[int(.975*len(boot))]],
                 fixed_service_delta=mean(r["fixed_minus_ordinary"] for r in strata),
                 rolling_service_delta=mean(r["rolling_minus_ordinary"] for r in strata),
                 rolling_status=dict(Counter(r["rolling_status"] for r in strata)),
                 fixed_status=dict(Counter(r["fixed_status"] for r in strata)),
                 timing_changes=sum(r["fixed_action"]!=r["rolling_action"] for r in strata),
                 rolling_material_worse=sum(r["rolling_minus_ordinary"]>cfg["material_person_s"] for r in strata),
                 fixed_material_worse=sum(r["fixed_minus_ordinary"]>cfg["material_person_s"] for r in strata)))
    unchanged(out/"policy_scores.json",policy_scores)
    unchanged(out/"event_scores.json",events)
    unchanged(out/"summary.json",summaries)


def opportunity(cfg,out,records):
    """Is even a fully informed choice materially better than the original timing?"""
    cases = {(r["history"],r["start"],r["timing"]):r for r in records}
    early = cfg["offset_s"]+cfg["publication_s"]+cfg["execution_s"]
    rows = []
    for event in cfg["histories"]:
        h = event["id"]
        for i in (1,2):
            a,b = [cases[h,i,t] for t in ("original","early")]
            delta = {k:v-a["service_checkpoints"][k] for k,v in b["service_checkpoints"].items()}
            assert delta[str(early)] == 0
            gain = max(0,-delta[str(cfg["score_s"])])
            rows.append(dict(history=h,start=i,early_minus_original=delta,oracle_gain=gain))
    vals = [r["early_minus_original"][str(cfg["score_s"])] for r in rows]
    unchanged(out/"timing_opportunity.json",dict(cases=rows,events=len(cfg["histories"]),
              original_optimal=sum(v>=0 for v in vals),early_better=sum(v<0 for v in vals),
              material_differences=sum(abs(v)>cfg["material_person_s"] for v in vals),
              mean_oracle_gain=mean(r["oracle_gain"] for r in rows),
              mean_always_early=mean(vals),range_early_minus_original=[min(vals),max(vals)]))


if __name__ == "__main__":
    cfg,out,native = paths()
    verify_decisions()
    records = validate_native(cfg,out,native)
    assert len({(r["history"],r["start"],r["timing"]) for r in records}) == len(records) == 5*len(cfg["histories"])
    summarize(cfg,out,records)
    opportunity(cfg,out,records)
    files = ["native_registration.json","fixed_seal.json","rolling_seal.json","native_scores.json","policy_scores.json","event_scores.json","summary.json","timing_opportunity.json"]
    unchanged(out/"verification.json",dict(cells=len(records),minimum=min(r["minimum"] for r in records),
              reopened=len(records),files={f:sha(out/f) for f in files},evaluator=sha(Path(__file__))))
