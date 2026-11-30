"""Participant boundary: public observations in, individually priced simulator probes out."""
from crowd_control_agent.config.experiment import identifier
from crowd_control_agent.experiments.conditional_test_split import Benchmark
from crowd_control_agent.provenance import digest, exclusive, freeze, read, sha, write


PAST = {"station":{"precut_hall_arrivals_per_s":[1,3]},
        "gorge":{"initial_viewers":[1,60],"warm_arrivals":[1,30]},
        "bund_waterfront":{"arrival_probability":[0.20,0.76]}}


class Hypothesis(Benchmark):
    """Evaluate a participant's own past load, independent of the organizer's latent band."""
    def __init__(self,bank,task,past,site):
        self.__dict__.update(vars(bank))
        self.hypothesis = dict(task)
        # Reserve a separate block within each history's 100-order allocation.
        # Probes can share futures across actions but cannot replay a scoring order.
        self.hypothesis["order"] += 32
        parameter = self.base["sites"][site]["history_parameter"]
        self.hypothesis["level"] = past[parameter]
        self.hypothesis["overrides"] = {k:v for k,v in past.items() if k!=parameter}

    def task(self,split,site,h):
        return self.hypothesis


def public_draw(bank,reg):
    site,h,split = reg["site"],reg["history"],reg["split"]
    task = bank.task(split,site,h)
    # Fix the realized future across all methods, budgets and observation tracks.
    index = int(digest(["inspection",task["seed"]])[:12],16)%len(task["states"])
    return task["states"][index]


def access(bank,stage,req):
    if not isinstance(req,dict) or not isinstance(req.get("trial"),str):
        raise ValueError("Expected a named benchmark trial")
    folder = bank.store/"participants"/identifier(req["trial"])
    with exclusive(folder):
        registration = folder/"registration.json"
        if stage=="register":
            required = {"trial","site","history","budget","sensor_error"}
            if not required<=set(req) or set(req)-required-{"split"}:
                raise ValueError("Expected trial, site, history, budget, sensor_error and optional split")
            site,h,split = req["site"],req["history"],req.get("split","development")
            task = bank.task(split,site,h)
            if (type(req["budget"]) is not int or req["budget"] not in bank.design["budgets"] or
                type(req["sensor_error"]) not in (int,float) or req["sensor_error"] not in bank.base["relative_sensor_errors"]):
                raise ValueError("Invalid native-call budget or sensor track")
            error = next(str(e) for e in bank.base["relative_sensor_errors"] if e==req["sensor_error"])
            _,anchor = bank.branch(split,site,h,task["states"][0],bank.base["sites"][site]["controls"][0])
            packet = read(anchor/"observations.json")[error]
            freeze(registration,{**req,"split":split,"track":error,"public":digest(packet),
                                 "design":sha(bank.store/"design/registration.json"),
                                 "rules":sha(bank.store/"evaluation_design/v2/registration.json")})
            return dict(at_issue=packet,issue_s=bank.templates[site]["cut"],error_model={
                "relative_bound":req["sensor_error"],"round_to_people":True},
                physical_prior=bank.design["sites"][site]["prior"],past_load_prior=PAST[site],
                controls=bank.base["sites"][site]["controls"],budget=req["budget"],
                replicates=bank.design["replicates"],inspection_delay_s=bank.design["delay_s"])
        if not registration.is_file():
            raise ValueError("Unknown trial")
        reg = read(registration)
        if (reg["design"]!=sha(bank.store/"design/registration.json") or
            reg.get("rules")!=sha(bank.store/"evaluation_design/v2/registration.json")):
            raise ValueError("Trial design changed")
        site,h,split = reg["site"],reg["history"],reg["split"]
        actions = bank.base["sites"][site]["controls"]
        inspected = folder/"inspection.json"
        if (folder/"decision.json").exists() and stage!="submit":
            raise ValueError("Trial decision already sealed")
        if stage=="inspect":
            if set(req)!={"trial"}:
                raise ValueError("Inspection uses the realized future under the usual control")
            state = public_draw(bank,reg)
            _,source = bank.branch(split,site,h,state,actions[0])
            packet = read(source/"inspection.json")[reg["track"]]
            if digest(read(source/"observations.json")[reg["track"]])!=reg["public"]:
                raise ValueError("Inspection belongs to another observed history")
            response = dict(at_inspection=packet,issue_s=bank.templates[site]["cut"]+bank.design["delay_s"])
            freeze(inspected,response)
            return response
        ledger = folder/"ledger.json"
        trace = read(ledger) if ledger.exists() else {}
        if stage=="submit":
            if set(req)!={"trial","decision"} or req["decision"] not in [*actions,"capacity_alert"]:
                raise ValueError("Expected a control or capacity_alert")
            decision = dict(control=req["decision"],delay_s=bank.design["delay_s"] if inspected.exists() else 0,
                            native_calls=len(trace),ledger=digest(trace),registration=sha(registration))
            freeze(folder/"decision.json",decision)
            return decision
        required = {"trial","state","control","past_load"}
        if not required<=set(req) or set(req)-required-{"replicate","delay_s"}:
            raise ValueError("Query requires a physical state, past_load and control")
        past = req["past_load"]
        if not isinstance(past,dict) or set(past)!=set(PAST[site]):
            raise ValueError("Specify the published past-load components")
        for k,(lo,hi) in PAST[site].items():
            if type(past[k]) not in ((int,float) if site=="bund_waterfront" else (int,)) or not lo<=past[k]<=hi:
                raise ValueError("Past load outside public domain")
        rep = req.get("replicate",0)
        delay = req.get("delay_s",bank.design["delay_s"] if inspected.exists() else 0)
        a,state = req["control"],req["state"]
        bank.validate_state(site,state)
        if a not in actions or type(rep) is not int or not 0<=rep<bank.design["replicates"] or type(delay) is not int or delay not in (0,bank.design["delay_s"]):
            raise ValueError("Invalid query control, replicate or clock")
        if a==actions[0]:
            delay=0
        if site=="bund_waterfront":
            past = {k:float(v) for k,v in past.items()}
            state = {**state,**{k:float(state[k]) for k in ("lower_share","future_arrival_multiplier")}}
        key = digest([state,past,a,rep,delay])
        if key not in trace:
            if len(trace)>=reg["budget"]:
                raise ValueError("Native query budget exhausted")
            sim = Hypothesis(bank,bank.task(split,site,h),past,site)
            # The console uses legacy Windows paths. Keep the physical branch below MAX_PATH.
            short = f"probes/{split[0]}/{digest(past)[:12]}"
            with exclusive(bank.store/short):
                freeze(bank.store/short/"past.json",past)
            r,branch = sim.branch(short,site,h,state,a,rep,delay)
            fields = {"station":["cost","peak","exit"],"gorge":["cost","streak","exit"],
                      "bund_waterfront":["blocked","terminal_blocked","entrance_peaks","local_streaks",
                                         "cost_by_terminal_weight","spatial_pass","exits"]}
            observed = {k:r[k] for k in fields[site]}
            if site=="station":
                observed["capacity"] = read(branch/"capacity.json")
            observed["simulated_at_issue"] = read(branch/"observations.json")["0"]
            trace[key] = dict(response=observed,query=req,database=r["database"],order=r["order"])
            write(ledger,trace)
        return dict(used=len(trace),budget=reg["budget"],response=trace[key]["response"])
