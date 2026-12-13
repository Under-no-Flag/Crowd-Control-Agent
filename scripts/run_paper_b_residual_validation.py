"""Observation, physics and native-bank readers shared by historical Paper B studies."""
from decide_paper_b_multi_history import order_templates
from experiment_paper_b_baselines import load
from paper_b_physical_queue import constant_rate_interval, overflow_lower_bound, predict_queue
from paper_b_pilot import sha
def public_pool(packet, design, widths):
    if packet["available_at"] > packet["issue"] or packet["issue"] != design["issue_s"]:
        raise ValueError("Observation outside the decision information set")
    if (len(packet["features"])!=len(widths) or len(widths)!=len(design["public_features"])
            or any(v<=0 for v in widths) or len(packet["booked"])!=2):
        raise ValueError("Observation dimension or calibration scale mismatch")
    templates = {"observed": {"features": design["public_features"]}}
    distances, admitted = order_templates(packet["features"],templates,widths,"all_strict")
    lo, hi = packet.get("total_range", [packet["total"]]*2)
    candidates = [w for w, s in design["worlds"].items() if lo <= sum(s["rates"]) <= hi and
                  all(a >= b for a,b in zip(s["rates"],packet["booked"],strict=True))]
    return (candidates if admitted else []), distances["observed"]


class NativeBank:
    def __init__(self, folder, role, design, terminal_s):
        selection = load(folder / f"{role}.json")
        if selection["design_sha256"] != sha(folder / "design.json") or selection["role"] != role:
            raise ValueError("Native library fingerprint mismatch")
        self.rows = {}
        self.seeds = list(range(len(design[f"{role}_seeds"])))
        self.terminal_s = terminal_s
        for row in selection["rows"]:
            key = row["world"],row["action"],row["replicate"]
            if key in self.rows or row["minimum_population"] <= 5000 or row["role"] != role:
                raise ValueError("Invalid native replicate")
            if row["order_seed"] != design[f"{role}_seeds"][row["replicate"]] or row["history_sha256"] != design["predecision_history_sha256"]:
                raise ValueError("Unpaired native history or order")
            self.rows[key] = row
        expected = {(w,a,s) for w in design["worlds"] for a in design["actions"] for s in self.seeds}
        if set(self.rows) != expected:
            raise ValueError("Incomplete native library")

    def query(self, world, action, seed):
        row = self.rows[world,action,seed]
        return dict(J=row["J"] + self.terminal_s * row["pending_at_end"], g=row["g"])


def physical_grid(design, terminal_s):
    cfg = design["physical_config"]
    result, proofs = {}, {}
    horizon = cfg["evaluation_s"]
    for w in design["worlds"]:
        result[w], proofs[w] = {}, {}
        for a in design["actions"]:
            physical = predict_queue(cfg,w,a)
            physical["raw_J"] = physical["J"]
            physical["J"] += terminal_s * physical["pending"]
            result[w][a] = physical
            proofs[w][a] = []
            for side, capacity in enumerate(cfg["admission_capacity_per_s"][a]):
                # At a receiver, issued requests include people still walking. Only a documented
                # lower bound on arrivals at its queue can witness unavoidable spillback.
                guarantee = design.get("receiver_flow_bounds",{}).get(w,{}).get(a,{}).get(str(side))
                if guarantee is None:
                    guarantee = dict(initial_lower=0, arrivals_lower=[0]*(horizon+1),
                                     admissions_upper=[t*capacity for t in range(horizon+1)],
                                     diversions_upper=[0]*(horizon+1))
                proof = overflow_lower_bound(**guarantee,queue_limit=cfg["queue_limit_per_direction_people"])
                certificate = {k:v for k,v in proof.items() if k!="lower_bounds"}
                # B11 requires an independently known continuous inflow at the gate.
                terms = design.get("constant_receiver_flows",{}).get(w,{}).get(a,{}).get(str(side))
                certificate["constant_rate_interval"] = (constant_rate_interval(**terms) if terms else
                    {"applicable":False,"feasible":None,"reason":"Continuous inflow and unblocked service at receiver unverified"})
                proofs[w][a].append(certificate)
    return result, proofs
