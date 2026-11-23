"""Build and replay the registered anonymous rigid-allocation compromise task."""
import argparse
import csv
import os
import shutil
import sqlite3
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from statistics import mean
from time import perf_counter

from build_paper_b_residual_bank import publish
from experiment_paper_b_baselines import load
from paper_b_pilot import ROOT, CONSOLE, sha
from probe_paper_b_history_transfer import features


SPEC=ROOT/"config/paper_b_regret_compromise.json"
SDK=ROOT/"scripts/paper_b_regret_compromise_sdk.py"
VERIFY=ROOT/"scripts/verify_paper_b_service_replays_sdk.py"


def spec_and_paths():
    s=load(SPEC)
    if not (len(s["actions"])==3 and set(s["worlds"])=={"a_wave","b_wave"} and
            all(sum(c)==8 and len(c)==2 for c in s["actions"].values())):
        raise ValueError("Expected three two-direction allocations of eight rigid slots")
    development=[s["development"],s["development_repeat"]]
    orders=[h["order_seed"] for h in development]+s["search_seeds"]+s["confirmation_seeds"]+[v for e in s["events"].values() for v in e["order_seeds"]]
    histories=[h["history_seed"] for h in development]+[s["working_history_seed"],*[e["history_seed"] for e in s["events"].values()]]
    if len(set(orders))!=len(orders) or len(set(histories))!=len(histories):
        raise ValueError("Duplicate registered seeds")
    base=ROOT/"artifacts/paper_b_baselines"/s["family"]
    base.mkdir(parents=True,exist_ok=True)
    return s,base,Path(s["database_root"])/s["family"]


def config(s,seed,order,probe=False):
    worlds={"probe":{"onset_s":0,"burst":[0,0],"paced_s":0,"paced_side":0}} if probe else s["worlds"]
    return dict(model="anonymous_near_portal_waiting_bays",seed=seed,postcutoff_order_seed=order,
                cutoff_s=s["cutoff_s"],evaluation_s=1 if probe else s["evaluation_s"],frame_rate=1,
                history_start_s=1,history_requests_per_side_s=1,history_schedule="one per bay each 4 s from t=4 to cutoff-3",
                grid_rows=66,grid_columns=100,minimum_active_exclusive=5000,exit_segments_per_side=s["exit_segments_per_side"],
                bay_mode=s["bay_mode"],receiver_line_abs_z_m=s["receiver_line_abs_z_m"],
                world_inputs=worlds,world_requests_per_s={w:s["booked_per_direction_s"] for w in worlds},
                booked_per_direction_s=s["booked_per_direction_s"],booking_window_after_issue_s=s["booking_window_after_issue_s"],
                admission_capacity_per_s={"baseline":s["actions"]["baseline"]} if probe else s["actions"],
                queue_limit_per_direction_people=s["queue_limit_people"])


def console(script,log,environment):
    with log.open("wb") as output:
        start=perf_counter()
        cmd=[str(CONSOLE),"--project",str(CONSOLE.parent/"Examples/Journey_Simple.mm"),"--scriptfile",str(script)]
        result=subprocess.run(cmd,env=dict(os.environ,**environment),stdout=output,stderr=subprocess.STDOUT,
                              creationflags=subprocess.CREATE_NO_WINDOW)
    if result.returncode:
        raise RuntimeError(f"MassMotion {result.returncode}: {log}")
    return dict(command=cmd,elapsed_s=perf_counter()-start,exit_code=result.returncode)


def prepare(folder,cfg):
    folder.mkdir(parents=True,exist_ok=True)
    publish(folder/"effective_config.json",cfg)
    for src in (SDK,VERIFY):
        target=folder/src.name
        if not target.exists():
            shutil.copyfile(src,target)
        if sha(src)!=sha(target):
            raise RuntimeError(f"Frozen native source changed at {target}")


def one_branch(folder,cfg,w,a):
    branch=folder/w/a
    branch.mkdir(parents=True,exist_ok=True)
    if not (branch/"process.json").exists():
        if any(branch.iterdir()):
            raise RuntimeError(f"Interrupted native files require inspection: {branch}")
        receipt=console(folder/SDK.name,branch/"console.log",dict(PAPER_B_REGRET_BRANCH=str(branch)))
        publish(branch/"process.json",receipt)
    n=load(branch/"native.json")
    if not n["success"]:
        raise RuntimeError(n["error"])
    return dict(world=w,measure=a,**n,replay=f"{w}/{a}/replay.mm")


def matrix(folder,cfg,workers=6):
    prepare(folder,cfg)
    jobs=[(w,a) for w in cfg["world_inputs"] for a in cfg["admission_capacity_per_s"]]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        rows=list(pool.map(lambda j:one_branch(folder,cfg,*j),jobs))
    if len({r["full_history_sha256"] for r in rows})!=1:
        raise ValueError("Initial native histories differ")
    publish(folder/"summary.json",rows)
    if not (folder/"replay_verification.json").exists():
        console(folder/VERIFY.name,folder/"replay.log",dict(PAPER_B_ALLOCATION_AUDIT=str(folder)))
    reports=load(folder/"replay_verification.json")
    if not reports["success"]:
        raise ValueError(reports)
    return rows,reports


def read_cells(folder,cfg,role,replicate):
    native=load(folder/"summary.json")
    replay=load(folder/"replay_verification.json")["branches"]
    output=[]
    for n,r in zip(native,replay,strict=True):
        w,a=n["world"],n["measure"]
        branch=folder/w/a
        with (branch/"frames.csv").open(newline="") as f:
            frames=[{k:int(v) for k,v in row.items()} for row in csv.DictReader(f)]
        post=frames[1:]
        # Native state after a step and the archived recording frame use adjacent
        # sampling instants. Each history must agree across counterfactuals within its clock.
        assert r["connected"] and r["replay"]==n["replay"] and min(r["archived_public_rows"],n["public_rows"])>0
        if cfg.get("bay_mode")=="receiver_entrance_line":
            with (branch/"crossings.csv").open(newline="") as stream:
                crossings=list(csv.DictReader(stream))
            assert len({r["agent_id"] for r in crossings})==len(crossings)==n["receiver_line_crossings"]
            for side,direction in enumerate((1,-1)):
                observed=[r for r in crossings if int(r["side"])==side]
                assert all(float(r["z_m"])*direction>=cfg["receiver_line_abs_z_m"] for r in observed)
                assert n["completions"][side]<=len(observed)<=frames[-1][f"admitted_{'ab'[side]}"]
                if frames[-1]["walking"]==0:
                    assert n["completions"][side]==len(observed)
        assert [c["second"] for c in frames]==list(range(cfg["cutoff_s"],cfg["cutoff_s"]+cfg["evaluation_s"]+1))
        for index,c in enumerate(frames):
            assert c["active"]+c["completed_a"]+c["completed_b"]==6600
            assert c["queued_outside_strip"]==0 and c["approaching"]==0
            for j,side in enumerate(("a","b")):
                assert c[f"requests_{side}"]-c[f"admitted_{side}"]==c[f"q_{side}"]
                if index:
                    old=frames[index-1]; slots=cfg["admission_capacity_per_s"][a][j]
                    assert slots==c[f"service_limit_{side}"]
                    assert c[f"admitted_{side}"]-old[f"admitted_{side}"]==min(slots,old[f"q_{side}"]+c[f"requests_{side}"]-old[f"requests_{side}"])
            assert sum(c[f"admitted_{x}"]-c[f"completed_{x}"] for x in ("a","b"))==c["walking"]
        db=branch/"result.mmdb"
        with sqlite3.connect(db.resolve().as_uri()+"?mode=ro",uri=True) as connection:
            assert connection.execute("PRAGMA quick_check").fetchone()==("ok",)
            population,first,last,minimum=connection.execute("SELECT COUNT(*),MIN(FrameNumber),MAX(FrameNumber),MIN(PopulationCount) FROM Population").fetchone()
        assert population==cfg["cutoff_s"]+cfg["evaluation_s"] and first==0 and last==population-1
        lowest=min(minimum,n["min_active"],min(c["active"] for c in frames))
        assert lowest>5000
        peaks=[max(c[f"q_{side}"] for c in post) for side in ("a","b")]
        pending=[c["q_a"]+c["q_b"]+c["walking"] for c in post]
        output.append(dict(world=w,action=a,role=role,replicate=replicate,history_seed=cfg["seed"],
            order_seed=cfg["postcutoff_order_seed"],history_sha256=r["public_archive_sha256"],
            full_history_sha256=n["full_history_sha256"],minimum_population=lowest,
            peaks=peaks,g=[p-cfg["queue_limit_per_direction_people"] for p in peaks],J=sum(pending),
            pending_at_end=pending[-1],frames=str(branch/"frames.csv"),frames_sha256=sha(branch/"frames.csv"),
            database=str(db),database_sha256=sha(db),config_path=str(folder/"effective_config.json"),
            elapsed_s=load(branch/"process.json")["elapsed_s"]))
        if role!="development" and cfg.get("bay_mode")=="receiver_entrance_line":
            crossings_path=branch/"crossings.csv"
            output[-1].update(crossings=str(crossings_path),crossings_sha256=sha(crossings_path))
    return output


def coarse(s,w,a):
    """Conservation trend uses a preregistered, fixed six-second exit traversal."""
    cfg=config(s,s["working_history_seed"],s["search_seeds"][0])
    c=cfg["world_inputs"][w]
    queues=[0,0]; enroute=[0]*s["coarse_exit_walk_s"]; peaks=[0,0]; blocked=[]
    for t in range(cfg["cutoff_s"]+cfg["evaluation_s"]):
        dt=t-cfg["cutoff_s"]; demand=[0,0]
        if 3<=t<cfg["cutoff_s"]-2 and t%4==0:
            demand=[1,1]
        if dt==c["onset_s"]:
            demand=c["burst"].copy()
        if c["onset_s"]<=dt<c["onset_s"]+c["paced_s"]:
            demand[c["paced_side"]]+=1
        if s["booking_window_after_issue_s"][0]<=dt<s["booking_window_after_issue_s"][1]:
            demand=[v+n for v,n in zip(demand,s["booked_per_direction_s"])]
        queues=[x+y for x,y in zip(queues,demand)]
        passed=[min(x,y) for x,y in zip(queues,s["actions"][a if dt>=0 else "baseline"])]
        queues=[x-y for x,y in zip(queues,passed)]
        enroute=enroute[1:]+[sum(passed)]
        if dt>=0:
            peaks=[max(x,y) for x,y in zip(peaks,queues)]
            blocked.append(sum(queues)+sum(enroute))
    return dict(g=[p-s["queue_limit_people"] for p in peaks],peaks=peaks,raw_J=sum(blocked),
                pending=blocked[-1],J=sum(blocked)+s["terminal_pending_s"]*blocked[-1])


def development_result(cells,s):
    table={w:{v["action"]:v["J"]+s["terminal_pending_s"]*v["pending_at_end"]
              for v in cells if v["world"]==w} for w in s["worlds"]}
    costs={a:mean(row[a] for row in table.values()) for a in s["actions"]}
    regret={a:max(row[a]-min(row.values()) for row in table.values()) for a in s["actions"]}
    local={w:min(row,key=row.get) for w,row in table.items()}
    best_mean=min(costs,key=costs.get);best_regret=min(regret,key=regret.get)
    all_feasible=(all(max(v["g"])<=0 for v in cells) and
                  all(row[a]-row["baseline"]<=s["loss_tolerance_person_s"]
                      for row in table.values() for a in s["actions"]))
    return dict(costs=table,mean_J=costs,worst_regret=regret,local_best=local,mean_choice=best_mean,
                minimax_choice=best_regret,all_feasible=all_feasible,
                passed=(all_feasible and all(sum(v==min(row.values()) for v in row.values())==1 for row in table.values())
                        and len(set(local.values()))==2 and best_mean!=best_regret and
                        best_regret not in local.values() and
                        sum(v==min(costs.values()) for v in costs.values())==1 and
                        sum(v==min(regret.values()) for v in regret.values())==1))


def development_attempts(s,out,raw):
    """Retain every completed development family, with explicit original branches for reuse."""
    attempts={}
    original=out/"development_undivided.json"
    for stem in ("undivided","segmented_wide_approach","single_b107","single_b112","single_b117",
                 "single_b112_rep2","entrance_line_1","entrance_line_2"):
        path=out/f"development_{stem}.json"
        if not path.is_file():
            continue
        cells=load(path)
        inputs={path.name:sha(path)}
        reuse=not any(c["world"]=="a_wave" for c in cells)
        if reuse:
            cells+=[c for c in load(original) if c["world"]=="a_wave"]
            inputs[original.name]=sha(original)
        if len(cells)!=6 or len({(c["history_seed"],c["order_seed"],c["full_history_sha256"],c["history_sha256"]) for c in cells})!=1:
            raise ValueError(f"Development branches incompatible at {path}")
        sources=sorted({c["config_path"] for c in cells})
        attempts[stem]=dict(**development_result(cells,s),history_seed=cells[0]["history_seed"],
            order_seed=cells[0]["order_seed"],inputs=inputs,reused_a_world=reuse,
            native_inputs=[dict(config=p,config_sha256=sha(Path(p)),native_sha256=sha(Path(p).parent/SDK.name)) for p in sources])
    partial=raw/"development_linear_apron"
    if partial.is_dir():
        attempts['interrupted_linear_apron']=dict(status='Interrupted before any complete native result. Omitted from numerical analysis.',
            native_config=str(partial/'effective_config.json'),effective_config_sha256=sha(partial/'effective_config.json'))
    return attempts


def phase(name):
    s,out,raw=spec_and_paths()
    if name=="pilot":
        for rep,key in enumerate(("development","development_repeat")):
            h=s[key];folder=raw/f"development_entrance_line_{rep+1}"
            cfg=config(s,h["history_seed"],h["order_seed"])
            matrix(folder,cfg)
            cells=read_cells(folder,cfg,"development",rep)
            publish(out/f"development_entrance_line_{rep+1}.json",cells)
            print(development_result(cells,s),flush=True)
        return
    spec_hashes={p.name:sha(p) for p in (SPEC,SDK,VERIFY,Path(__file__))}
    attempts=development_attempts(s,out,raw)
    if not all(attempts.get(f"entrance_line_{i}",{}).get("passed") for i in (1,2)):
        raise ValueError("Frozen receiving-line configuration requires both development repeats to pass")
    publish(out/"study.json",dict(**s,sources=spec_hashes,
            development_attempts=attempts,
            reference_events={k:dict(role="new",**v) for k,v in s["events"].items()},
            testing="Frozen synthetic mechanism selected on two disjoint development histories and orders. Equal world and seed weights."))
    if name=="prepare":
        probes={}
        histories={"work":s["working_history_seed"],**{e:m["history_seed"] for e,m in s["events"].items()}}
        for event,seed in histories.items():
            folder=raw/"probes"/event
            cfg=config(s,seed,0,True)
            rows,reopen=matrix(folder,cfg)
            public=folder/"public_positions.csv.gz"
            probes[event]=dict(issue=s["cutoff_s"],available_at=s["cutoff_s"],booked=s["booked_per_direction_s"],
                total=sum(s["booked_per_direction_s"]),features=features(public),
                history=reopen["branches"][0]["public_archive_sha256"],public_positions=str(public),
                public_positions_sha256=sha(public),full_history_sha256=rows[0]["full_history_sha256"])
        working=probes.pop("work")
        design=dict(worlds={w:dict(rates=s["booked_per_direction_s"],dwell_s=c["onset_s"],hidden_release=c)
                               for w,c in s["worlds"].items()},actions=list(s["actions"]),
                    physical_config=config(s,s["working_history_seed"],s["search_seeds"][0]),
                    issue_s=s["cutoff_s"],available_at_s=s["cutoff_s"],public_features=working["features"],
                    predecision_history_sha256=working["history"],work_public=working,
                    search_seeds=s["search_seeds"],confirmation_seeds=s["confirmation_seeds"],
                    native_sources=spec_hashes,study_sha256=sha(out/"study.json"))
        publish(out/"design.json",design)
        publish(out/"public.json",probes)
        publish(out/"coarse.json",{w:{a:coarse(s,w,a) for a in s["actions"]} for w in s["worlds"]})
        return
    design=load(out/"design.json")
    if name=="reference":
        seal=out/"decision_seal.json"
        if not seal.is_file():
            raise ValueError("Reference requires a signed decision set")
        signed=sha(seal)
        commitment=load(seal)
        if any(sha(out/p)!=commitment[k] for p,k in (("decisions.json","decisions"),("public.json","public"))):
            raise ValueError("Decision or public packet differs from its signed digest")
        packets=load(out/"public.json")
        all_rows=[]
        for event,h in s["events"].items():
            for index,order in enumerate(h["order_seeds"]):
                folder=raw/"reference"/event/str(order)
                cfg=config(s,h["history_seed"],order)
                matrix(folder,cfg)
                cells=read_cells(folder,cfg,"reference",index)
                for c in cells:
                    assert c["history_sha256"]==packets[event]["history"] and c["full_history_sha256"]==packets[event]["full_history_sha256"]
                    c["event"]=event
                all_rows.extend(cells)
        assert sha(seal)==signed
        publish(out/"reference.json",dict(decision_sha256=signed,rows=all_rows))
        return
    for role in ("search","confirmation"):
        rows=[]
        for index,order in enumerate(s[f"{role}_seeds"]):
            folder=raw/role/str(order)
            cfg=config(s,s["working_history_seed"],order)
            matrix(folder,cfg)
            cells=read_cells(folder,cfg,role,index)
            if any(c["history_sha256"]!=design["predecision_history_sha256"] for c in cells):
                raise ValueError("Work branches differ from the registered public history")
            rows.extend(cells)
            print(role,order,len(rows),flush=True)
        publish(out/f"{role}.json",dict(role=role,design_sha256=sha(out/"design.json"),rows=rows))
    publish(out/"audit.json",dict(hashes={n:sha(out/n) for n in
            ("design.json","study.json","coarse.json","public.json","search.json","confirmation.json")}))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase",choices=["pilot","prepare","work","reference"])
    phase(parser.parse_args().phase)
