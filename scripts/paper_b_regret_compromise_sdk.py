"""Run an anonymous two-receiver rigid ticket-allocation branch inside MassMotion."""
import csv
import hashlib
import json
import os
import random
import struct
import traceback
from collections import deque
from pathlib import Path

import massmotion_11_0 as mm


def rectangle(x0,z0,x1,z1):
    return mm.MeshGeometry.create_flat_polygon(0,[mm.Vec2d(x,z) for x,z in
                                                 ((x0,z0),(x1,z0),(x1,z1),(x0,z1))])


def run(folder,cfg):
    world, action=folder.parent.name,folder.name
    end=cfg["cutoff_s"]+cfg["evaluation_s"]
    project=mm.Project.create()
    project.set_start_time_in_seconds(0)
    project.set_frame_rate(1)
    project.set_duration_in_seconds(end)
    project.set_random_seed(cfg["seed"])
    project.create_floor("Concourse", rectangle(-186,-123,186,123))
    for name,z in (("A",119),("B",-119)):
        project.create_portal(name,rectangle(-182,z-.65,182,z+.65))
    project.create_profile("Visitors")
    project.save(str(folder/"terminal.mm"))
    project.set_working_directory(str(folder))
    floor=project.get_floor("Concourse").get_id()
    profile=project.get_profile("Visitors").get_id()
    portals=[project.get_portal(name).get_id() for name in ("A","B")]
    opts=mm.SimulationOptions()
    opts.set_thread_count(1)
    opts.set_random_seed(cfg["seed"])
    opts.add_extra_goals(portals)
    db=folder/"result.mmdb"
    sim=mm.Simulation.create(project,"Allocation",str(db),opts)
    issues=[i.get_description() for i in sim.get_issues()]
    if not sim.is_valid() or issues:
        raise RuntimeError(issues)
    rng=random.Random(cfg["seed"])
    def spawn(x,z):
        req=mm.AgentRequest(floor)
        req.set_position(mm.Vec3d(x+rng.uniform(-.06,.06),0,z+rng.uniform(-.06,.06)))
        req.set_profile(profile)
        return sim.request_new_agent(req)
    central=[spawn((i%100-49.5)*1.45,(i//100-29.5)*1.4) for i in range(6000)]
    bays=[[spawn((i-149.5)*1.2, sign*55.8)
           for i in range(300)] for sign in (1,-1)]
    for group in bays:
        rng.shuffle(group)
    queues=[deque(),deque()]
    requested=[0,0]
    admitted=[0,0]
    completed=[0,0]
    walking={}
    approaching_line={}
    crossed_line=set()
    crossings=[]
    minimum=len(central)+sum(len(b) for b in bays)
    current=cfg["world_inputs"][world]
    cut=cfg["cutoff_s"]
    digest=hashlib.sha256()
    count_public=0
    totals=cfg["admission_capacity_per_s"]
    heading="second active requests_a requests_b q_a q_b admitted_a admitted_b completed_a completed_b walking reception_cell_peak approaching strip_a strip_b service_limit_a service_limit_b queued_outside_strip".split()
    with (folder/"frames.csv").open("w",newline="") as stream:
        writer=csv.writer(stream); writer.writerow(heading)
        while not sim.is_done():
            t=int(round(sim.get_clock().get_current_second()))
            dt=t-cut
            if dt==0:
                draw=random.Random(cfg["postcutoff_order_seed"])
                for bay in bays:
                    draw.shuffle(bay)
            n=[0,0]
            if 3<=t<cut-2 and t%4==0:
                n=[1,1]
            if 0<=dt<cfg["evaluation_s"]:
                if dt==current["onset_s"]:
                    n=list(current["burst"])
                if current["onset_s"]<=dt<current["onset_s"]+current["paced_s"]:
                    n[current["paced_side"]]+=1
                lo,hi=cfg["booking_window_after_issue_s"]
                if lo<=dt<hi:
                    n=[a+b for a,b in zip(n,cfg["booked_per_direction_s"])]
            for side in range(2):
                for _ in range(n[side]):
                    queues[side].append(bays[side].pop())
                requested[side]+=n[side]
            capacity=totals[action if dt>=0 else "baseline"]
            for side in range(2):
                for _ in range(min(capacity[side],len(queues[side]))):
                    person=queues[side].popleft()
                    person.clear_tasks()
                    person.add_task_as_active(mm.SeekPortalTask(portals[side],True))
                    walking[person.get_id()]=side
                    approaching_line[person.get_id()]=person
                    admitted[side]+=1
            step=sim.step()
            second=int(round(sim.get_clock().get_current_second()))
            if second==1:
                for person in central+bays[0]+bays[1]:
                    person.clear_tasks()
                    person.add_task_as_active(mm.WaitForeverTask(mm.WaitStyle.stand_still()))
            for person in step.get_deleted_agents():
                pid=person.get_id()
                crossed_line.remove(pid)
                side=walking.pop(pid)
                assert person.has_exited_with_success()
                completed[side]+=1
            # The receiving link begins at the entrance line. Leave the modeled
            # service domain after crossing it with the native walking solver.
            for pid,person in list(approaching_line.items()):
                side=walking[pid]
                pos=person.get_position()
                if (1 if side==0 else -1)*pos.get_z()>=cfg["receiver_line_abs_z_m"]:
                    crossings.append((second,pid,side,pos.get_x(),pos.get_z()))
                    crossed_line.add(pid)
                    del approaching_line[pid]
                    person.clear_tasks()
                    person.add_task_as_active(mm.ExitTask())
            active=sim.get_all_agents()
            if len(active)+sum(completed)!=6600 or len(active)<=5000:
                raise RuntimeError("Population ledger failed")
            minimum=min(minimum,len(active))
            if second<=cut:
                for person in sorted(active,key=lambda p:p.get_id()):
                    pos=person.get_position()
                    digest.update(struct.pack("<iIdd",second,person.get_id(),pos.get_x(),pos.get_z()))
                    count_public+=int(-20<=pos.get_x()<=20)
            if second>=cut:
                outside=sum(1 for side,queue in enumerate(queues) for p in queue
                            if p.get_position().get_z()*(1 if side==0 else -1)<49)
                if outside or any(requested[s]!=len(queues[s])+admitted[s] for s in (0,1)):
                    raise RuntimeError("Physical waiting-bay or directional account failed")
                # Strip occupancy is counted directly from all native positions, in physical
                # rectangles extending from |z|=49 to the two terminal portals.
                strips=[0,0]
                bins={}
                for person in active:
                    pos=person.get_position(); z=pos.get_z()
                    if abs(z)>=49:
                        key=(int(z<0),int((pos.get_x()+85)//5),int((abs(z)-49)//5))
                        strips[key[0]]+=1
                        bins[key]=bins.get(key,0)+1
                writer.writerow([second,len(active),*requested,len(queues[0]),len(queues[1]),*admitted,
                                 *completed,len(walking),max(bins.values(),default=0),0,*strips,*capacity,outside])
    del sim
    with (folder/"crossings.csv").open("w",newline="") as f:
        writer=csv.writer(f);writer.writerow(["second","agent_id","side","x_m","z_m"]);writer.writerows(crossings)
    replay=project.create_simulation_run("AllocationReplay")
    replay.connect(str(db))
    project.save(str(folder/"replay.mm")); project.close()
    return dict(success=True,full_history_sha256=digest.hexdigest(),public_rows=count_public,
                final_second=end,births=6600,completions=completed,receiver_line_crossings=len(crossings),min_active=minimum,issues=issues)


out=Path(os.environ["PAPER_B_REGRET_BRANCH"])
try:
    result=run(out,json.loads((out.parent.parent/"effective_config.json").read_text(encoding="utf8")))
except Exception:
    result=dict(success=False,error=traceback.format_exc())
(out/"native.json").write_text(json.dumps(result,indent=2),encoding="utf8")
