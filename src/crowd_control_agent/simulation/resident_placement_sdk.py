"""MassMotion-only adapter for the frozen OD engine and a physical initial roster."""
from collections import deque
import importlib.util
import json
from pathlib import Path
import os
import sys
import traceback


class ResidentSlots:
    def __init__(self, assignments, spacing):
        self.points = deque((row[1], tuple(row[2:])) for row in assignments)
        self.spacing_squared = spacing**2

    def next_free(self, occupied):
        if not self.points:
            return None
        floor, point = self.points[0]
        x, y, z = point
        if any(abs(qz-z) < .8 and (qx-x)**2+(qy-y)**2 < self.spacing_squared for qx, qy, qz in occupied):
            return None
        return self.points.popleft()


class ResidentStartSimulation:
    """Start residents with their native voluntary dwell task already active."""
    def __init__(self, sim, count, begin_dwell):
        self.sim = sim
        self.count = count
        self.begin_dwell = begin_dwell
        self.requests = []
        self.started = False

    def __getattr__(self, name):
        return getattr(self.sim, name)

    def request_new_agent(self, request):
        agent = self.sim.request_new_agent(request)
        if not self.started:
            self.begin_dwell(agent)
            self.requests.append(agent)
        return agent

    def step(self):
        created = self.sim.step()
        if self.started:
            return created
        self.started = True
        ids = {int(agent.get_id()) for agent in created.get_created_agents()}
        if (len(self.requests) != self.count or len(ids) != len(self.requests)
                or {int(agent.get_id()) for agent in self.requests} != ids or list(created.get_deleted_agents())):
            raise RuntimeError("The native creation frame did not instantiate the complete resident roster")
        return created


def simulate(job, folder):
    directory = Path(job["source_dir"])
    sys.path.insert(0, str(directory))
    # The original worker is also part of the sealed observation-prefix jobs.
    # Bind the two placement callbacks in a private module instance for this
    # console only. The time loop, native tasks, controls and ledgers are shared.
    spec = importlib.util.spec_from_file_location("resident_od_runtime", directory/"urban_gate1_sdk.py")
    od = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(od)
    from urban_gate2_native import setup_control

    plan = job["resident_plan"]
    settings = plan["policy"]
    if od.checksum(spec.origin) != job["base_worker_sha256"] or od.content_digest(plan) != job["resident_plan_sha256"]:
        raise ValueError("Changed native OD worker or registered initial positions")
    ordinary_points, ordinary_clear = od.placement_points, od.clear_point
    trace = od.trace

    def placement_points(job, locations, pieces):
        choices = ordinary_points(job, locations, pieces)
        for origin, assignments in plan["assignments"].items():
            supported = {floor for floor, _ in choices[origin]}
            if supported != set(settings["floor_support"][origin]) or any(a[1] not in supported for a in assignments):
                raise ValueError("Initial assignments changed the registered activity floor support")
            choices[origin] = ResidentSlots(assignments, 2*settings["radius_m"])
        return choices

    def clear_point(choices, occupied):
        if isinstance(choices, ResidentSlots):
            return choices.next_free(occupied)
        return ordinary_clear(choices, occupied)

    def setup(project, links, ports, job):
        profile = project.get_profile(settings["profile"])
        distribution = profile.get_radius_distribution()
        if any(abs(radius-settings["radius_m"]) > 1e-6 for radius in (distribution.get_min(), distribution.get_max())):
            raise ValueError("Runtime pedestrian radius differs from the enrolled initial footprint")
        return setup_control(project, links, ports, job)

    def start_trace(sim, *args):
        if any(row["arrival_frame"] == 0 and not row["initial"] for row in job["roster"]):
            raise ValueError("Cannot use the preparation frame for an external arrival")
        count = sum(map(len, plan["assignments"].values()))
        return trace(ResidentStartSimulation(sim, count, od.begin_dwell), *args)

    od.placement_points, od.clear_point = placement_points, clear_point
    od.trace = start_trace
    result = od.simulate(job, folder, setup)
    result["resident_plan_sha256"] = job["resident_plan_sha256"]
    result["native_preparation_frames"] = 0
    result["database_issue_frame_index"] = job["issue_frame"] - 1
    return result


if __name__ == "__main__":
    path = Path(os.environ["CROWD_CONTROL_URBAN_GATE1"])
    try:
        receipt = simulate(json.loads(path.read_bytes()), path.parent)
    except Exception:
        receipt = {"success": False, "traceback": traceback.format_exc()}
    (path.parent/"gate1_receipt.json").write_text(json.dumps(receipt, ensure_ascii=False, sort_keys=True), encoding="utf8")
    if not receipt["success"]:
        raise RuntimeError("Resident placement run failed; see the native receipt")
