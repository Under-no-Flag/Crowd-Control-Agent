"""Inputs, public counting areas and operating modes for two fictional shopping districts."""
from dataclasses import dataclass
from itertools import product
import random


CONTROLS = {"quays":["usual","stagger","parallel"], "terraces":["usual","courtyard","court_walk"]}


@dataclass(frozen=True)
class Visitor:
    at: int
    origin: str
    x: float
    z: float
    counter: int
    dwell: int


def validate(cfg):
    fields = ("id fps duration_s opening_s warm_per_origin post_per_origin steady_interval_s "
              "batch_starts_after_open_s batch_duration_s arrivals seeds service_reference_people_per_m2 "
              "sustained_s exit_check_s phase_s changeover_s stagger_window_s screens scenes").split()
    if set(cfg)!=set(fields) or set(cfg["scenes"])!=set(CONTROLS):
        raise ValueError("Unknown configuration fields or district")
    seeds = cfg["seeds"]
    n,starts = cfg["post_per_origin"],cfg["batch_starts_after_open_s"]
    if not seeds or len(seeds)!=len(set(seeds)) or not starts or n<=0 or n%len(starts):
        raise ValueError("Expected separate seeds and equally sized arrival groups")
    if (cfg["arrivals"]!=["steady","grouped"] or cfg["fps"]!=5 or not 0<cfg["changeover_s"]<cfg["phase_s"]
            or cfg["warm_per_origin"]<1 or cfg["opening_s"]<2*cfg["warm_per_origin"]
            or not 0<cfg["exit_check_s"]<cfg["duration_s"] or cfg["service_reference_people_per_m2"]<=0
            or min(cfg["steady_interval_s"],cfg["batch_duration_s"],cfg["sustained_s"],cfg["stagger_window_s"])<1
            or starts[0]<0 or any(b-a<cfg["batch_duration_s"] for a,b in zip(starts,starts[1:]))):
        raise ValueError("Invalid experiment clock, comparison or arrival schedule")
    last = cfg["opening_s"]+max(starts[-1]+cfg["batch_duration_s"],(n-1)*cfg["steady_interval_s"]+1)
    if last>=cfg["duration_s"]:
        raise ValueError("Arrivals exceed the evaluation horizon")
    shot = cfg["screens"]
    if shot["seed"] not in seeds or shot["arrival"] not in cfg["arrivals"] or not 0<=shot["second"]<cfg["duration_s"]:
        raise ValueError("Capture must belong to the registered panel")
    for key,scene in cfg["scenes"].items():
        expected = "title stem controls dwell_s floors links origins exits counters cameras".split()
        if key=="terraces":
            expected.append("inside_counters")
        if set(scene)!=set(expected) or scene["controls"]!=CONTROLS[key] or scene["stem"]!=key:
            raise ValueError("Unknown scene configuration or control")
        if not 0<scene["dwell_s"][0]<=scene["dwell_s"][1] or not scene["counters"]:
            raise ValueError("Invalid shopping service inputs")
        if key=="terraces" and len(scene["inside_counters"])!=len(scene["counters"]):
            raise ValueError("The same shops must operate in both layouts")
        for origin,info in scene["origins"].items():
            if set(info)!={"spawn","gather","exit"} or origin not in scene["floors"] or info["exit"] not in scene["exits"]:
                raise ValueError("Invalid origin or exit")


def visitors(cfg,scene_name,arrival,seed):
    if arrival not in cfg["arrivals"]:
        raise ValueError("Unknown arrival pattern")
    scene = cfg["scenes"][scene_name]
    opening,n = cfg["opening_s"],cfg["post_per_origin"]
    warm = cfg["warm_per_origin"]
    times = list(range(opening-warm*2,opening,2))
    if arrival=="steady":
        times.extend(opening+i*cfg["steady_interval_s"] for i in range(n))
    else:
        each = n//len(cfg["batch_starts_after_open_s"])
        for start in cfg["batch_starts_after_open_s"]:
            times.extend(opening+start+(i*cfg["batch_duration_s"])//each for i in range(each))
    rng = random.Random(seed)
    rows = []
    for time in times:
        for origin,info in scene["origins"].items():
            x0,x1,z0,z1 = info["spawn"]
            counter = rng.randrange(len(scene["counters"]))
            duration = rng.randint(*scene["dwell_s"]) if origin!="UpperSquare" else 0
            rows.append(Visitor(time,origin,rng.uniform(x0,x1),rng.uniform(z0,z1),counter,duration))
    return rows


def quay_doors(cfg,control,second):
    if control not in CONTROLS["quays"]:
        raise ValueError("Unknown quay operation")
    elapsed = second-cfg["opening_s"]
    if control!="stagger" or not 0<=elapsed<cfg["stagger_window_s"]:
        return True,control!="parallel",control=="parallel"
    phase,position = divmod(elapsed,cfg["phase_s"])
    active = position<cfg["phase_s"]-cfg["changeover_s"]
    return active and phase%2==0,active and phase%2==1,False


def waypoints(scene,control,person,info):
    """Ordered street operations. Every shopper keeps the same purchase and service time."""
    if control not in CONTROLS[scene]:
        raise ValueError("Unknown operation")
    if scene=="quays":
        marker = "CanalMarker" if control=="parallel" and person.origin=="SouthCourt" else "ForumMarker"
        return marker,"Shop%02d"%person.counter,info["exit"]
    if person.origin=="UpperSquare":
        return ("GardenMarker" if control=="court_walk" else "StreetMarker"),None,info["exit"]
    prefix = "Shop" if control=="usual" else "CourtShop"
    return None,prefix+"%02d"%person.counter,info["exit"]


def cells(cfg):
    for scene,spec in cfg["scenes"].items():
        for args in product(cfg["seeds"],cfg["arrivals"],spec["controls"]):
            yield (scene,*args)


@dataclass(frozen=True)
class Cell:
    name: str
    area: str
    x: float
    z: float
    y: float = 0

    def contains(self,x,y,z):
        return self.x<=x<self.x+5 and self.z<=z<self.z+4 and abs(self.y-y)<.75


def sensors(scene):
    if scene=="quays":
        return [Cell("join","core",-7,-1.2),*[Cell(f"arcade{i}","core",x,-1.2) for i,x in enumerate((0,5,10,15))],
                Cell("north_hold","origin",-24,5.7),Cell("south_hold","origin",-24,-9.5),
                Cell("south_canal_hold","origin",-24,-21),Cell("canal_west","alternative",-10,-21),
                Cell("canal_east","alternative",14,-21),Cell("market_main","receiving",25,-1.2),
                Cell("market_quay","receiving",25,-21)]
    if scene=="terraces":
        return [*[Cell(f"shopstreet{i}","core",x,-1.1) for i,x in enumerate((-17,-12,-7,-2,3))],
                Cell("plaza_foot","origin",-30,-2),Cell("high_landing","origin",27,-2,3),
                *[Cell(f"court{i}","alternative",x,10.5) for i,x in enumerate((-13,-8,-3,2))],
                Cell("garden","bypass",-4,-13),Cell("garden_high_exit","bypass",27,-13,3),
                Cell("court_door_west","receiving",-12,6.6),Cell("court_door_east","receiving",2,6.6)]
    raise ValueError("Unknown scene")
