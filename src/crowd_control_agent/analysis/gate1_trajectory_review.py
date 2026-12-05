"""Independently check urban route evidence and draw observed MassMotion tracks."""

from collections import Counter, defaultdict
import csv
import gzip

from ..provenance import read
from ..simulation.urban_gate1 import assess_gate1, verify_trial
from ..simulation.urban_geometry import compile_scene


PANELS = {
    "u0": ("Open network", "main_slope"),
    "west_detour": ("Main slope closed", "western_bypass"),
    "east_detour": ("Main and west closed", "eastern_bypass"),
}
FLOWS = {"Q3a": ("Station to west food street", "#0d5f72"),
         "Q4a": ("West food street to south", "#896337")}


def source_ledger(folder, origin):
    """Reconcile one source's scheduled arrivals, native admissions and completed trips."""
    job = read(folder/"gate1_job.json")
    arrivals = {row["roster_index"]: row["arrival_frame"] + 1 for row in job["roster"] if row["origin"] == origin}
    changes = Counter(arrivals.values())
    admitted, departed = set(), set()
    with (folder/"events.csv").open(newline="", encoding="utf8") as stream:
        for event in csv.DictReader(stream):
            ident = int(event["roster_index"])
            if ident not in arrivals:
                continue
            if event["event"] == "exit":
                if ident not in admitted or ident in departed:
                    raise ValueError(f"Duplicate or unmatched departure at {origin} in {folder}")
                departed.add(ident)
                continue
            if event["event"] not in {"enter", "initial"}:
                continue
            frame = int(event["frame"])
            if event["from"] != origin or ident in admitted or frame < arrivals[ident]:
                raise ValueError(f"Invalid native admission at {origin} in {folder}")
            admitted.add(ident)
            changes[frame] -= 1
    cut, fps = job["issue_frame"], job["fps"]
    stop = cut + job["control_duration_s"] * fps
    pending = sum(value for frame, value in changes.items() if frame <= cut)
    peak = occupied_frames = person_frames = 0
    for frame in range(cut + 1, stop + 1):
        pending += changes[frame]
        peak = max(peak, pending)
        occupied_frames += pending > 0
        person_frames += pending
    waiting = {"peak_people": peak, "duration_s": occupied_frames / fps, "delay_person_s": person_frames / fps}
    return admitted, departed, waiting


def _ledger(folder, receipt):
    with (folder/"ledger.csv").open(newline="", encoding="utf8") as stream:
        maximum = outside_person_frames = dwell_person_frames = 0
        count = 0
        for count, line in enumerate(csv.DictReader(stream), 1):
            row = {name: int(value) for name, value in line.items()}
            partitioned = sum(row[key] for key in ("A", "B", "C"))
            if (row["frame"] != count or row["desired"] != row["born"]+row["outside"]
                    or row["born"] != partitioned+row["departed"]+row["removed_error"] or row["residual"] != 0):
                raise ValueError(f"Population ledger did not balance in {folder} at frame {count}")
            maximum = max(maximum, row["outside"])
            outside_person_frames += row["outside"]
            dwell_person_frames += row["voluntary_dwell"]
    if not count:
        raise ValueError(f"The route ledger is empty: {folder}")
    checks = ((row["desired"], "desired_arrivals"), (row["born"], "born"), (row["departed"], "departed"),
              (row["removed_error"], "exit_errors"), (row["outside"], "pending_outside"),
              (maximum, "max_pending_outside"), (dwell_person_frames, "voluntary_dwell_frames"),
              (outside_person_frames/receipt["fps"], "outside_wait_person_seconds"))
    if any(value != receipt[key] for value,key in checks):
        raise ValueError(f"Population ledger disagrees with receipt: {folder}")
    return dict(frames=count, exits=row["departed"], peak_outside=maximum,
                voluntary_dwell_person_seconds=dwell_person_frames/receipt["fps"])


def _events(folder, route, receipt):
    passed = defaultdict(set)
    births, exits = set(), set()
    with (folder/"events.csv").open(newline="", encoding="utf8") as stream:
        for row in csv.DictReader(stream):
            aid = int(row["agent_id"])
            if row["event"] == "transition" and row["to"].startswith("route_"):
                passed[(row["flow"], row["to"][6:])].add(aid)
            if row["event"] in ("initial", "enter"):
                if aid in births:
                    raise ValueError("An arrival appears more than once in the event ledger")
                births.add(aid)
            if row["event"] == "exit":
                if aid in exits:
                    raise ValueError("An exit appears more than once in the event ledger")
                exits.add(aid)
    if len(births) != receipt["born"] or len(exits) != receipt["departed"] or not exits <= births:
        raise ValueError(f"Arrival or departure identity accounting disagrees: {folder}")
    for flow, routes in receipt["route_passages"].items():
        if any(len(passed[flow, edge]) != count for edge, count in routes.items()):
            raise ValueError(f"Native route transition counts disagree: {folder}")
    return {flow: sorted(passed[flow, route] & exits) for flow in FLOWS}


def _tracks(folder, sample, fps):
    participants = {aid: flow for flow, ids in sample.items() for aid in ids[:6]}
    tracks = defaultdict(list)
    with gzip.open(folder/"trajectories.csv.gz", "rt", newline="", encoding="utf8") as stream:
        for row in csv.DictReader(stream):
            aid = int(row["agent_id"])
            if aid in participants:
                points = tracks[(participants[aid],aid)]
                if not points or int(row["frame"]) % fps == 0:
                    points.append((float(row["x_m"]), float(row["y_m"])))
    return tracks


def review_gate1(folder, geometry, image_path):
    """Check signed per-frame and per-person results, then export a route-map PNG."""
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.collections import PolyCollection
    from matplotlib.figure import Figure
    from matplotlib.lines import Line2D

    receipts = {case: verify_trial(folder/case) for case in PANELS}
    compiled, _ = compile_scene(read(geometry))
    triangles = [[part["geometry"]["vertices"][index][:2] for index in face]
                 for part in compiled["pieces"] if part["role"] in ("floor", "route")
                 for face in part["geometry"]["faces"]]
    figure = Figure(figsize=(11.5, 4.2), facecolor="white")
    FigureCanvasAgg(figure)
    axes = figure.subplots(1, 3, sharey=True)
    figure.subplots_adjust(left=.065, right=.985, top=.83, bottom=.30, wspace=.09)
    reports = {}
    for axis, (case, (title, route)) in zip(axes, PANELS.items(), strict=True):
        run = folder/case
        receipt = receipts[case]
        report = _ledger(run, receipt)
        sample = _events(run, route, receipt)
        tracks = _tracks(run, sample, receipt["fps"])
        packets = read(run/"observations.json")
        if any(not 2 <= row["available_at"]-row["observed_at"] <= 3
               or row["available_at"] > packets["issue_time"] for row in packets["observations"]):
            raise ValueError(f"Public camera packet violates the issue-time contract: {run}")
        axis.add_collection(PolyCollection(triangles, facecolors="#e8edf0", edgecolors="none"))
        for (flow, _), positions in tracks.items():
            x, y = zip(*positions)
            axis.plot(x, y, color=FLOWS[flow][1], linewidth=.62, alpha=.67)
            axis.scatter(x[0], y[0], s=6.5, color=FLOWS[flow][1], alpha=.75, linewidths=0)
        axis.set_xlim(-95, 138)
        axis.set_ylim(-24, 58)
        axis.set_aspect("equal")
        axis.set_title(title, fontsize=11, loc="left")
        axis.set_xlabel("East (m)", labelpad=5)
        axis.spines[["top", "right"]].set_visible(False)
        axis.tick_params(labelsize=8)
        labels = [f"{flow}  {len(ids)}/{receipt['departed_by_flow'][flow]}" for flow, ids in sample.items()]
        axis.text(.99, .96, "     ".join(labels), transform=axis.transAxes, ha="right", va="top", fontsize=8.5)
        reports[case] = {**report, "traversing_flow_counts": {flow: len(ids) for flow,ids in sample.items()},
                         "plotted_tracks": len(tracks), "causal_observations": len(packets["observations"])}
    axes[0].set_ylabel("North (m)")
    labels = [Line2D([], [], color=color, label=f"{key}  {flow}") for key,(flow,color) in FLOWS.items()]
    figure.legend(handles=labels, loc="lower center", bbox_to_anchor=(.5, .15), frameon=False, ncol=2, fontsize=9.5)
    figure.text(.5, .095, "Up to six recorded paths per flow and panel. Markers show the first recorded position.",
                ha="center", fontsize=9, color="#41505c")
    figure.text(.5, .06, "Panel counts show completed travellers that entered the relevant corridor, out of the flow total.",
                ha="center", fontsize=9, color="#41505c")
    figure.suptitle("Itaewon pedestrian routes under alternative corridor availability", fontsize=14, y=.94)
    image_path.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(image_path, dpi=600)
    return {"branches": reports, "criteria": assess_gate1(receipts)["checks"], "image": str(image_path)}
