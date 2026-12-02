"""One-second directed queues for the comparison's coarse trend, in people and seconds."""
from collections import Counter, defaultdict
from statistics import mean

from crowd_control_agent.analysis.series import longest
from crowd_control_agent.simulation.bund_visits import gate_access
from crowd_control_agent.simulation.festival_streets import quay_doors


class Network:
    def __init__(self, prior):
        self.capacity=prior["capacity"]
        self.delay=prior["delay"]
        self.queue={e:Counter() for e in self.capacity}
        self.calendar=defaultdict(Counter)
        self.external=defaultdict(list)
        self.admitted=Counter()
        self.transit=self.exited=self.entered=self.max_error=self.diverted=0.

    def birth(self,t,volume,path,walk):
        if volume>0:
            self.external[t].append((volume,tuple(path),walk))

    def move(self,at,volume,path):
        self.calendar[at][path]+=volume
        self.transit+=volume

    def step(self,t,caps,diversions=()):
        for volume,path,walk in self.external.pop(t,[]):
            self.move(t+walk,volume,path)
            self.entered+=volume
        for path,volume in self.calendar.pop(t,{}).items():
            self.transit-=volume
            if path:
                self.queue[path[0]][path[1:]]+=volume
            else:
                self.exited+=volume
        for origin,target,delay in diversions:
            for path,n in self.queue[origin].items():
                self.move(t+delay,n,(target,*path))
                self.diverted+=n
            self.queue[origin].clear()
        self.admitted=Counter()
        for edge,stock in self.queue.items():
            n=sum(stock.values())
            if n<=0:
                continue
            served=min(n,caps[edge])
            self.admitted[edge]=served
            for path,volume in list(stock.items()):
                part=volume*served/n
                self.move(t+self.delay[edge],part,path)
                stock[path]-=part
                if stock[path]<1e-12:
                    del stock[path]
        q={e:sum(v.values()) for e,v in self.queue.items()}
        error=abs(self.entered-self.exited-self.transit-sum(q.values()))
        self.max_error=max(self.max_error,error)
        if error>1e-6 or self.transit < -1e-7:
            raise ValueError("Nonconservative directed transfer")
        return q


def schedule(net,case,cfg,prior,w,a,latest):
    scene=case["scene"]
    T=case["cut"]
    if scene=="station":
        west=int(w[4:])/100
        hidden=max(0,T*cfg["precut_hall_arrivals_per_s"]-sum(latest.values()))
        for side,p in (("w",west),("e",1-west)):
            net.birth(0,latest["west" if side=="w" else "east"],[side],0)
            net.birth(0,hidden/2,[side],prior["approach_s"]//2)
            if case.get("conditional_physics"):
                net.birth(0,cfg["platform_stock"]*p,[side+"s",side],prior["approach_s"])
            for start in cfg["pulse_starts_after_cut_s"]:
                for t in range(start,start+cfg["pulse_duration_s"]):
                    net.birth(t,cfg["alighters_per_second"]*p,[side+"s",side],prior["approach_s"])
    elif scene=="gorge":
        arrival,dwell=w.split("_")
        returning=["foot","return"] if a in ("loop","loop_meter") else ["back"]
        lo,hi=cfg["dwell_s"][dwell]
        for t in range(lo,hi+1):
            net.birth(0,cfg["initial_viewers"]/(hi-lo+1),returning,t)
        normal=round(mean(cfg["dwell_s"]["short"]))+prior["photo_approach_s"]
        # The bridge-to-return transfer includes voluntary viewing time, outside the queues.
        net.delay=dict(net.delay,out=net.delay["out"]+normal)
        path=["gate","out",*returning]
        net.birth(0,cfg["warm_arrivals"],path,0)
        if arrival=="even":
            for t in range(cfg["post_arrivals"]):
                net.birth(t,1,path,prior["approach_s"])
        else:
            width=cfg["convoy_duration_s"]
            volume=cfg["post_arrivals"]/(len(cfg["convoy_starts_s_after_cutoff"])*width)
            for start in cfg["convoy_starts_s_after_cutoff"]:
                for t in range(start,start+width):
                    net.birth(t,volume,path,prior["approach_s"])
    elif scene in ("quays","terraces"):
        for side in (0,1):
            if scene=="quays":
                path=[("north","south")[side],"side" if side and a=="parallel" else "main","market"]
            else:
                path=[("low","high")[side]]
                path+=((["main"] if a=="usual" else ["court","main"]) if not side else
                       (["garden"] if a=="court_walk" else ["main"]))
            net.birth(0,cfg["warm_per_origin"],path,0)
            for i in range(case["attendance"]):
                group=case["attendance"]//len(cfg["batch_starts_after_open_s"])
                t=(i*cfg["steady_interval_s"] if w=="steady" else
                   cfg["batch_starts_after_open_s"][i//group]+i%group*cfg["batch_duration_s"]//group)
                net.birth(t,1,path,prior["approach_s"])
    else:
        direction,dwell=w.split("_")
        rate=cfg["arrival_slots_per_s"]*cfg["arrival_probability"]
        wait=round(mean(cfg["view_durations_s"]["ordinary" if dwell=="ordinary" else "long"]))
        for edge,sensor in (("up","lower_landing"),("down","upper_landing")):
            net.birth(0,latest[sensor],[edge],0)
        hidden=max(0,T*rate-sum(latest.values()))
        n=cfg["arrivals_until_s"]-T
        for t in range(n):
            lower=cfg["balanced_lower_fraction"] if direction=="balanced" else cfg["shifted_lower_fractions"][int(2*t>=n)]
            for edge,share in (("up",lower),("down",1-lower)):
                for name,part in ((edge,prior["original_share"]),(edge+"_alt",1-prior["original_share"])):
                    vol=rate*share*part*cfg.get("forecast_future_multiplier",1)
                    net.birth(t,vol*(1-cfg["view_probability"]),[name],prior["approach_s"])
                    net.birth(t,vol*cfg["view_probability"],[name],prior["approach_s"]+wait)
                    if t<prior["approach_s"]:
                        net.birth(0,hidden*part*.5/prior["approach_s"],[name],t+1)


def coarse_outcome(case,cfg,prior,w,a,packet):
    net=Network(prior)
    latest={sensor:people for _,_,sensor,people in packet}
    schedule(net,case,cfg,prior,w,a,latest)
    scene=case["scene"]
    horizon=case["check"]-case["cut"]
    if scene=="gorge" or scene in ("quays","terraces"):
        horizon=cfg["duration_s"]-case["cut"]
    series=defaultdict(list)
    q={e:0 for e in net.capacity}
    deploy=None
    closed=False
    last_inspections=[]
    exits=cost=0.
    for t in range(horizon):
        caps=dict(net.capacity)
        divert=[]
        if scene=="station":
            lag=cfg["policy"]["report_lag_s"]
            if t%cfg["policy"]["inspection_period_s"]==0:
                seen=[series[e][-lag] if len(series[e])>=lag else latest[name] for e,name in (("w","west"),("e","east"))]
                last_inspections.append(seen)
                if deploy is None and a!="usual":
                    side={"open_west":"w","open_east":"e"}.get(a)
                    rules=cfg["policy"]
                    diff=max(seen)>=rules["min_approach_people"] and abs(seen[0]-seen[1])>=rules["min_side_difference"]
                    sustained=(a=="sustained_dispatch" and len(last_inspections)>=3 and
                               min(min(pair) for pair in last_inspections[-3:])>=rules["min_approach_people"])
                    if side or diff or sustained:
                        deploy=(side or ("w" if seen[0]>=seen[1] else "e"),t+rules["staff_walk_s"])
            if deploy and t>=deploy[1]:
                caps[deploy[0]]*=2
        elif scene=="gorge":
            if q["out"] and q["back"]:
                caps["out"]*=.5
                caps["back"]*=.5
            if a in ("meter","loop_meter") and t%cfg["meter"]["sample_period_s"]==0:
                lag=cfg["meter"]["report_lag_s"]
                if len(series["bridge"])>=lag:
                    peak=series["bridge"][-lag]
                    mouth=max(series["west"][-lag],series["east"][-lag])
                    rules=cfg["meter"]
                    if closed:
                        closed=peak>rules["reopen_bridge_cell"] or mouth>rules["reopen_mouth_cell"]
                    else:
                        closed=peak>=rules["close_bridge_cell"] or mouth>=rules["close_mouth_cell"]
            if closed:
                caps["gate"]=0
        elif scene=="quays":
            north,south,canal=quay_doors(cfg,a,t+case["cut"])
            caps["north"]*=north
            caps["south"]*=south or canal
        elif scene=="bund_waterfront":
            for e,opened in zip(("up","down"),gate_access(cfg,"up_only" if a=="split" else a,t+case["cut"])):
                if not opened:
                    caps[e]=0
                    if a!="metered":
                        divert.append((e,e+"_alt",prior["diversion_s"]))
            if a=="split" and case["cut"]<=t+case["cut"]<case["cut"]+cfg["control_s"]:
                caps["up_alt"]=0
                divert.append(("up_alt","up",prior["diversion_s"]))
        q=net.step(t,caps,divert)
        if case.get("conditional_physics") and scene=="station":
            for e in ("ws","es"):
                series[e+"_flow"].append(net.admitted[e])
        if case.get("conditional_physics") and scene=="bund_waterfront":
            series["entrance_queue"].append(max(q.values()))
        occ={e:v+net.admitted[e]*min(6,net.delay[e]) for e,v in q.items()}
        for e in q:
            series[e].append(occ[e])
        if scene=="station":
            cost+=q["w"]+q["e"]+prior["approach_residence"]*(net.admitted["w"]+net.admitted["e"])
        elif scene=="gorge":
            series["bridge"].append(prior["bridge_cell_share"]*((net.admitted["out"]+net.admitted["back"])*32)+.5*(q["out"]+q["back"]))
            series["west"].append(occ["out"])
            series["east"].append(occ["back"])
        elif scene=="bund_waterfront":
            cost+=sum(q.values())
        if t+1==case["check"]-case["cut"]:
            exits=net.exited
    def streak(names,limit,factor=1,strict=False):
        return max(longest((v*factor>limit if strict else v*factor>=limit) for v in series[name]) for name in names)
    if scene=="station":
        ans=dict(cost=cost,exit=exits,peak=[max(series[e]) for e in ("w","e","ws","es")])
    elif scene=="bund_waterfront":
        ans=dict(cost=cost,exit=exits,streak=[streak(names,100,prior["local_share"],True) for names in
                                             (["down"],["up"],["up_alt","down_alt"])])
    elif scene=="gorge":
        ans=dict(cost=-exits,exit=exits,streak=[streak([n],v) for n,v in
                [("bridge",20),("foot",32),("return",32),("gate",40),("west",40),("east",40)]])
    else:
        groups=([["side"],["main"],["north","south"],["market"]] if scene=="quays" else
                [["court"],["garden"],["main"],["low","high"],["court","main"]])
        ans=dict(cost=-exits,exit=exits,streak=[streak(group,20,prior["local_share"]) for group in groups])
    if case.get("conditional_physics") and scene=="station":
        sides={}
        for name,edge in (("West","w"),("East","e")):
            flow=series[edge+"s_flow"]
            sides[name]=dict(sustained_s=streak([edge],105,strict=True),
                             max_completed_per_window=max(sum(flow[i-60:i]) for i in range(60,len(flow)+1)))
        ans["capacity"]=dict(hall_limit=105,stair_limit=170,sides=sides)
    if case.get("conditional_physics") and scene=="bund_waterfront":
        ans.update(exits=exits,local_streaks={"upper":ans["streak"][0]},
                   entrance_peaks={"maximum":max(series["entrance_queue"])},
                   cost_by_terminal_weight={"60":cost+60*sum(q.values())})
    return dict(**ans,entered=net.entered,exited=net.exited,in_transit=net.transit,
                queued=sum(q.values()),diverted=net.diverted,max_conservation_error=net.max_error)
