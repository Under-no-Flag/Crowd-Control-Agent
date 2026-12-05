"""Microscopic continuation for a timed bridge direction and a FIFO entrance checkpoint."""
from collections import defaultdict, deque
import csv
import json
import os
from pathlib import Path
import sys
import traceback

import massmotion_11_0 as mm


def run(job, directory):
    sys.path.insert(0,job["scripts"])
    from build_paper_b_scenic_gorge_sdk import directed
    from paper_b_scenic_gorge import camera_counts
    from audit_paper_b_gorge_return import local_cells
    cfg=job["config"]
    cut, end, fps=cfg["cutoff_s"],cfg["duration_s"],cfg["fps"]
    command=job["action"]
    project=mm.Project.open(job["model"])
    project.set_working_directory(str(directory))
    project.set_duration_in_seconds(end)
    for trip in project.get_journeys(): trip.set_enabled(False)
    for name,up in (("RidgeUp",True),("RidgeDown",False)):
        stair=project.get_stair(name)
        stair.set_direction(directed(stair,"z",up))
    bridge=project.get_link("TimberBridge")
    bridge.set_gated(True)
    reverse=directed(bridge,"x",False)
    loop="loop" in command["type"]
    if loop:
        # Returning visitors must be able to find the ridge route. Closing a gate
        # alone leaves an existing deck-to-exit task waiting at the bridge mouth.
        corners=[mm.Vec2d(x,z) for x,z in ((24.8,25.6),(25.8,25.6),(25.8,26.6),(24.8,26.6))]
        project.create_portal("RidgeReturnWaypoint",mm.MeshGeometry.create_flat_polygon(8,corners)).set_visible(False)
    gate=project.get_link("EntryGate").get_id()
    floors={f.get_name():f.get_id() for f in project.get_floors()}
    ports={p.get_name():p.get_id() for p in project.get_portals()}
    profile=project.get_profile("Visitors").get_id()
    options=mm.SimulationOptions()
    options.set_thread_count(cfg["simulation_threads"])
    options.set_random_seed(cfg["history_seed"])
    options.add_extra_goals(list(ports.values()))
    sim=mm.Simulation.create(project,"GorgeRun",str(directory/"gorge.mmdb"),options)
    if not sim.is_valid() or list(sim.get_issues()): raise ValueError("Invalid gorge project")
    sim.open_gate(gate)
    sim.open_gate(bridge.get_id())
    arrivals=defaultdict(list)
    for row in job["people"]: arrivals[row["at"]].append(row)
    inbound={}
    passed=set()
    queued=set()
    waiting=deque()
    releases=[]
    checkpoints=[]
    created=completed=0
    rate=command.get("rate_people_min",0)
    stop=cut+command.get("duration_s",0)

    def tour(person,row):
        person.clear_tasks()
        person.add_task_as_active(mm.SeekPortalTask(ports["View%02d"%row["photo"]],True))
        person.add_task_as_last(mm.WaitForDurationTask(row["dwell"],mm.WaitStyle.stand_still()))
        if loop:
            person.add_task_as_last(mm.SeekPortalTask(ports["RidgeReturnWaypoint"],True))
        person.add_task_as_last(mm.SeekPortalTask(ports["ValleyExit"],True))
        person.add_task_as_last(mm.ExitTask())

    with (directory/"frames.csv").open("w",newline="") as out:
        writer=csv.writer(out)
        writer.writerow(["second","created","completed","active",*[f"cell{i}" for i in range(5)],
                         "west_mouth","east_mouth","foot","waiting","ridge","checkpoint_queue"])
        for t in range(end):
            if t==cut and loop:
                sim.close_gate(bridge.get_id(),reverse)
            quota=(((t-cut+1)*rate)//60-((t-cut)*rate)//60) if cut<=t<stop else 0
            if t==stop and rate:
                while waiting:
                    aid=waiting.popleft()
                    tour(*inbound[aid])
                    passed.add(aid)
                queued.clear()
            pending=[]
            for row in arrivals.get(t,[]):
                floor={"arriving":"EntryPlaza","viewing":"FallsDeck","returning":"RidgeTrail"}[row["state"]]
                req=mm.AgentRequest(floors[floor])
                req.set_position(mm.Vec3d(row["x"],8 if floor=="RidgeTrail" else 4,row["z"]))
                req.set_profile(profile)
                pending.append((row,sim.request_new_agent(req)))
            for sub in range(fps):
                if cut<=t<stop and rate:
                    new=[]
                    for aid,(person,row) in inbound.items():
                        if aid not in passed and aid not in queued and person.get_position().get_x()>=-38.0:
                            new.append(aid)
                    for aid in sorted(new):
                        person,row=inbound[aid]
                        person.clear_tasks()
                        person.add_task_as_active(mm.WaitUntilTimeTask(stop+1,mm.WaitStyle.stand_still()))
                        queued.add(aid)
                        waiting.append(aid)
                        checkpoints.append([t,sub,aid])
                    while quota and waiting:
                        aid=waiting.popleft()
                        tour(*inbound[aid])
                        queued.remove(aid)
                        passed.add(aid)
                        releases.append([t,sub,aid])
                        quota-=1
                step=sim.step()
                if len(step.get_created_agents())!=len(pending): raise ValueError("Visitor birth was lost")
                for row,person in pending:
                    aid=person.get_id()
                    if row["state"]=="arriving":
                        tour(person,row)
                        inbound[aid]=(person,row)
                    else:
                        person.clear_tasks()
                        if row["state"]=="viewing":
                            person.add_task_as_active(mm.WaitUntilTimeTask(cut+row["dwell"],mm.WaitStyle.stand_still()))
                            if loop:
                                person.add_task_as_last(mm.SeekPortalTask(ports["RidgeReturnWaypoint"],True))
                            person.add_task_as_last(mm.SeekPortalTask(ports["ValleyExit"],True))
                        else:
                            person.add_task_as_active(mm.SeekPortalTask(ports["ValleyExit"],True))
                        person.add_task_as_last(mm.ExitTask())
                created+=len(pending)
                pending=[]
                for person in step.get_deleted_agents():
                    if not person.has_exited_with_success(): raise ValueError("Incomplete exit")
                    completed+=1
                for aid,(person,_) in list(inbound.items()):
                    if person.get_current_floor_id()!=floors["EntryPlaza"]:
                        if cut<=t<stop and rate and aid not in passed:
                            raise ValueError("An entrant bypassed the controlled checkpoint")
                        del inbound[aid]
            active=sim.get_all_agents()
            if len(active)+completed!=created: raise ValueError("Lost visitor")
            positions=[(p.get_position().get_x(),p.get_position().get_y(),p.get_position().get_z()) for p in active]
            cells,west,east,_=camera_counts(positions)
            q=sum(person.get_speed()<=.35 for person,_ in inbound.values())
            foot=sum(("feet",0) in local_cells(*xyz) for xyz in positions)
            ridge=sim.get_population(floors["RidgeTrail"])
            writer.writerow([t+1,created,completed,len(active),*cells,west,east,foot,q,ridge,len(waiting)])
    del sim
    project.close()
    return dict(success=True,simulation_threads=cfg["simulation_threads"],checkpoints=checkpoints,
                granted=releases,created=created,completed=completed)


if __name__=="__main__":
    job=json.loads(Path(os.environ["GORGE_JOB"]).read_bytes())
    directory=Path(job["folder"])
    try:
        outcome=run(job,directory)
    except Exception:
        outcome=dict(success=False,error=traceback.format_exc())
    (directory/"run_receipt.json").write_text(json.dumps(outcome),encoding="utf8")
