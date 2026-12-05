"""Expand a public candidate into a paired exogenous arrival and control specification."""
from collections import Counter
import json
import random
from zipfile import ZipFile

from ..provenance import digest


def arrivals(site, packet, world, order):
    """Preserve exactly the forecast-adjusted population independently of control."""
    rng = random.Random(order)
    start = packet["issue_s"]
    n = round(packet["forecast"]["count"]*world["arrival_multiplier"])
    if site=="station":
        times = [start+offset+rng.randrange(world["pulse_s"]) for offset in (0,25,51) for _ in range(n)]
    elif site=="gorge":
        burst = round(n*world["burst_fraction"])
        times = [start+rng.choice((0,43,86))+rng.randrange(16) for _ in range(burst)]
        times.extend(start+rng.randrange(180) for _ in range(n-burst))
    else:
        end = 220 if packet.get("network_change")=="bund_routine" else 280
        times = [rng.randrange(start,end) for _ in range(n)]
    bins = Counter(times)
    return [[s,bins[s]] for s in sorted(bins)]


def hidden_groups(site, world):
    """Expand the aggregate initial-state assumptions without double-counting queues."""
    if site=="station":
        total = world["platform_stock_people"]
        west = round(total*world["west_fraction"])
        return dict(platform_by_destination={"west":west,"east":total-west},platform_total=total)
    if site=="gorge":
        return dict(return_walkway_people=world["return_stock_people"],
                    remaining_viewing_mean_s=world["remaining_dwell_mean_s"],
                    new_visits_mean_s=world["new_dwell_mean_s"])
    total = world["blind_stock_people"]
    queue = world["queue56_people"]
    upper = min(queue//2,total)
    lower = queue-upper
    free = total-upper
    north = round(free*world["north_stock_fraction"])
    return dict(free_platform={"north":north,"south":free-north},upper_queues={"5_down":upper//2,"6_down":upper-upper//2},
                lower_queues={"5_up":lower//2,"6_up":lower-lower//2},
                platform_total=total,queue56_total=queue)


def control_schedule(action, issue, end):
    duration = action.get("duration_s",end-issue)
    schedule = dict(start_s=issue,stop_exclusive_s=min(end,issue+duration),control=action)
    if action.get("type")=="open_reserve":
        schedule["activation_s"] = issue+action["staff_walk_s"]
    if "rate_people_min" in action or "rate_per_side_people_min" in action:
        c = action.get("rate_people_min",action.get("rate_per_side_people_min"))
        # Per-second service opportunities expire when unused. Waiting people remain in queue.
        schedule["max_admissions_by_second"] = [((s+1)*c)//60-(s*c)//60 for s in range(duration)]
    if action.get("type")=="wave_meter":
        schedule["open_by_second"] = [int(s%action["cycle_s"]<action["open_s"]) for s in range(duration)]
    return schedule


def inspect(root,store,selection):
    if set(selection)!={"task","candidate","action","order_seed","observation_channel"}:
        raise ValueError("Expected task, candidate, action, order_seed and observation_channel")
    task = selection["task"]
    bank = store/"registration/public.zip"
    if not bank.exists():
        bank = root/"doc/record/assets/2026-12-03_论文B补充工况_公开场景.zip"
    with ZipFile(bank) as archive:
        if task+".json" not in archive.namelist():
            raise ValueError("Unknown public history")
        packet = json.loads(archive.read(task+".json"))
    index = selection["candidate"]
    if type(index) is not int or not 0<=index<len(packet["candidates"]) or type(selection["order_seed"]) is not int:
        raise ValueError("Invalid candidate or order seed")
    actions = {a["id"]:a for a in packet["actions"]}
    grid = packet.get("parameter_grid")
    if grid:
        for cell in grid["treatments"]:
            actions[f"c{cell['rate_people_min']}_t{cell['duration_s']}"] = dict(
                type="meter",facility=grid["facility"],quota_scope=grid["quota_scope"],
                queue_discipline=grid["queue_discipline"],**cell)
    if selection["action"] not in actions:
        raise ValueError("Unregistered action for this history")
    world = packet["candidates"][index]
    demand = arrivals(packet["site"],packet,world,selection["order_seed"])
    observed = packet["observations"]
    channel = selection["observation_channel"]
    if channel not in observed["observed_people"]:
        raise ValueError("Unknown observation channel")
    delivered = [[*row[:3],value] for row,value in zip(observed["clean"],observed["observed_people"][channel],strict=True)]
    return dict(task=task,site=packet["site"],issue_s=packet["issue_s"],evaluation_end_s=packet["evaluation_end_s"],
                forecast=packet["forecast"],**({"network_change":packet["network_change"]} if "network_change" in packet else {}),
                public_packet_sha256=digest(packet),candidate=index,state=world,
                hidden_initial_groups=hidden_groups(packet["site"],world),
                order_seed=selection["order_seed"],arrival_counts=demand,total_arrivals=sum(n for _,n in demand),
                observation_channel=channel,observed_counts=delivered,directional_flow=observed["directional_flow"],
                arrival_schedule_sha256=digest(demand),schedule=control_schedule(
                    actions[selection["action"]],packet["issue_s"],packet["evaluation_end_s"]),
                evidence="scenario_input")
