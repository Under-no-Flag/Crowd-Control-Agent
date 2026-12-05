"""Run a registered station passenger roster against the physical reserve gates."""
import csv
import json
import os
from pathlib import Path
import traceback

import massmotion_11_0 as mm


def replay(job, folder):
    project = mm.Project.open(job["model"])
    project.set_working_directory(str(folder))
    project.set_duration_in_seconds(job["end_s"])
    floors = {f.get_name(): f.get_id() for f in project.get_floors()}
    sides = ("West", "East")
    gates = [project.get_link(s+"ReserveLane").get_id() for s in sides]
    exits = [project.get_portal(s+"StreetExit").get_id() for s in sides]
    profile = project.get_profile("Passengers").get_id()
    options = mm.SimulationOptions()
    options.set_thread_count(job["config"]["simulation_threads"])
    options.set_random_seed(job["history_seed"])
    options.add_extra_goals(exits)
    sim = mm.Simulation.create(project, "StationRun", str(folder/"station.mmdb"), options)
    if not sim.is_valid() or list(sim.get_issues()):
        raise ValueError("Invalid station simulation")
    for gate in gates:
        sim.close_gate(gate)
    counts = {}
    switches = []
    active_sides = ()
    pending = None
    created = completed = 0
    cut, control = job["issue_s"], job["action"]
    with (folder/"frames.csv").open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["second","created","active","completed","west","east"])
        for now in range(job["end_s"]):
            if now == cut and control["type"] == "open_reserve":
                pending = now+control["staff_walk_s"], tuple(sides.index(s.title()) for s in control["sides"])
            if control["type"] == "dispatch" and pending is None and now>=cut and (now-cut)%control["review_s"]==0:
                west,east = counts[now-control["lag_s"]]
                if max(west,east)>=control["min_queue_people"] and abs(west-east)>=control["difference_people"]:
                    desired = (int(east>west),)
                    if desired != active_sides:
                        pending = now+control["staff_walk_s"],desired
            if pending and pending[0]==now:
                desired = pending[1]
                for index,gate in enumerate(gates):
                    if (index in active_sides)!=(index in desired):
                        (sim.open_gate if index in desired else sim.close_gate)(gate)
                active_sides = desired
                switches.append([now,list(desired)])
                pending = None
            for source,x,y,z,side in job["births"].get(str(now),[]):
                request = mm.AgentRequest(floors[source])
                request.set_position(mm.Vec3d(x,y,z))
                request.set_profile(profile)
                request.set_goal(exits[side])
                sim.request_new_agent(request)
            step = sim.step()
            created += len(step.get_created_agents())
            for agent in step.get_deleted_agents():
                if not agent.has_exited_with_success():
                    raise ValueError("Unexpected pedestrian deletion")
                completed += 1
            live = len(sim.get_all_agents())
            if created!=completed+live:
                raise ValueError("Unbalanced station population")
            counts[now+1] = [sum(50<=abs(p.get_position().get_x())<56
                                 for p in sim.get_agents_on(floors[s+"TicketHall"])) for s in sides]
            writer.writerow([now+1,created,live,completed,*counts[now+1]])
    if created!=sum(map(len,job["births"].values())):
        raise ValueError("Some scheduled arrivals did not enter before the horizon")
    del sim
    project.close()
    return dict(success=True,simulation_threads=job["config"]["simulation_threads"],
                actual_switches=switches,created=created,completed=completed)


if __name__ == "__main__":
    job = json.loads(Path(os.environ["STATION_JOB"]).read_bytes())
    folder = Path(job["folder"])
    try:
        result = replay(job,folder)
    except Exception:
        result = dict(success=False,error=traceback.format_exc())
    (folder/"run_receipt.json").write_text(json.dumps(result),encoding="utf8")
