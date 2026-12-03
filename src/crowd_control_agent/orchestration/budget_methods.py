"""Enroll and resume the eight-method, absolute-budget comparison on one native worker."""
from copy import deepcopy
from functools import lru_cache
import os
from pathlib import Path
from shutil import copyfile
import sys

from crowd_control_agent.evaluation.scene_sufficiency import archived_cell, certificate
from crowd_control_agent.experiments.publication_benchmark import PublicationBenchmark
from crowd_control_agent.methods.assessment.budget_design import assumed_past, hypothesis_grid, public_axes
from crowd_control_agent.provenance import digest, exclusive, freeze, read, sha, write
from .conditional_benchmark import prepare
from .conditional_queries import access
from .native_capacity import THREADS, queued_worker
from .budget_amendment import ThreadAmendment, resolve_preset


class TrialBank:
    """Serve public packets from a signed archive. Hypothesis buys independent futures."""
    def __init__(self, source, split, site, history, store, budgets, anchor, threads):
        context, self.timetable = source.public_context(split, site, history)
        self.__dict__.update(vars(context))
        self.source, self.anchor, self.store = source, anchor, store
        self.design = deepcopy(context.design)
        self.design.update(id=store.name, budgets=budgets)
        self.thread_policy = dict(design=store.name, threads={"development": threads, "test": threads},
                                  single_thread_histories={})

    def task(self, split, site, h):
        return self.source.task(split, site, h)

    def validate_state(self, site, state):
        view = self.source.public_context(*self.anchor[:3])[0]
        view.validate_state(site, state)

    def branch(self, split, site, h, state, action):
        if (split, site, h) != self.anchor[:3] or action != self.base["sites"][site]["controls"][0]:
            raise ValueError("Only the enrolled public cutoff is available here")
        return None, self.anchor[3]


class Campaign:
    def __init__(self, root, out, cfg):
        self.root, self.cfg = root, resolve_preset(root, cfg)
        cfg = self.cfg
        sys.path.insert(0, str(root/"scripts"))
        self.source = PublicationBenchmark(root, out, read(root/cfg["source"]))
        self.store = Path(os.environ.get("CROWD_BUDGET_STORAGE", self.source.store.parent/cfg["id"])).resolve()
        if self.store == self.source.store:
            raise ValueError("Participant and reference archives require distinct paths")
        self.amendment = None
        if "thread_amendment" in cfg:
            if cfg["native_threads"] != THREADS:
                raise ValueError("The amended protocol differs from the host thread limit")
            self.amendment = ThreadAmendment(root, self.source, self.store, cfg)
        else:
            prepare(self.source)
        diag = read(root/cfg["diagnostics"])
        self.release = {}
        self.roster = {}
        hashes = read(root/diag["evidence"])["releases"]
        for split, counts in cfg["histories"].items():
            path = self.source.store/"release"/(split+".json")
            if sha(path) != hashes[split]:
                raise ValueError("Publication archive differs from its enrolled release")
            self.release[split] = read(path)
            self.roster[split] = {site: [int(h[1:]) for h, reps in table["histories"].items()
                if split == "test" or reps["0"]["worlds"] == diag["dense_worlds"][site]]
                for site, table in self.release[split].items()}
            if {s: len(hs) for s, hs in self.roster[split].items()} != counts:
                raise ValueError("Wrong comparison histories")
        self.axes = public_axes(root, cfg)
        self.algorithms = read(root/cfg["algorithms"])
        self.calibration = self.load_calibration()
        gates = read(self.source.store/"design/gates.json")
        with exclusive(self.store/"setup"):
            for name, expected in gates.items():
                if not name.startswith("models/0/"):
                    continue
                dst = self.store/name
                if not dst.exists():
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    try:
                        os.link(self.source.store/name, dst)
                    except OSError:
                        copyfile(self.source.store/name, dst)
                if sha(dst) != expected:
                    raise ValueError("Gate model differs from the signed publication model")
            registration = dict(config=cfg, releases=hashes, roster=self.roster,
                public_axes=self.axes, calibration=self.calibration, gates=gates,
                native_source=sha(self.source.store/"design/registration.json"), reference_order_offset=32,
                native_threads=cfg["native_threads"], concurrent_simulations=1)
            if self.amendment:
                original = self.amendment.design
                if any(registration[k] != original[k] for k in original if k not in ("config", "native_threads")):
                    raise ValueError("The amendment changed an enrolled scientific input")
                from .comparison import native_identity
                registration["parent"] = self.amendment.parent_binding
                registration["new_native"] = native_identity(root, {"tasks": list(self.source.templates[s]
                    for s in self.source.design["sites"])})
            freeze(self.store/"design/registration.json", registration)
            freeze(self.store/"evaluation_design/v2/registration.json", dict(
                source=sha(self.source.store/"evaluation_design/v2/registration.json"),
                meter=sha(Path(__file__).with_name("conditional_queries.py"))))

    def history_store(self, split, site, h):
        if self.amendment and (split, site, h) not in self.amendment.restarted:
            return self.amendment.parent
        return self.store

    def participant_threads(self, split, site, h):
        if self.history_store(split, site, h) != self.store:
            return self.amendment.design["native_threads"]
        return self.cfg["native_threads"]

    @lru_cache(maxsize=None)
    def anchor(self, split, site, h):
        key = f"h{h:02d}"
        expected = self.release[split][site]["histories"][key]["0"]
        cert = certificate(self.source, split, site, key, 0, expected["certificate"])
        base = self.source.base["sites"][site]["controls"][0]
        _, folder = archived_cell(self.source, split, site, key, cert["states"][0], 0,
                                  base, cert["databases"]["0/"+base])
        if digest(read(folder/"observations.json")["0"]) != expected["prefix"]:
            raise ValueError("Cannot reproduce enrolled public packet")
        return folder

    def load_calibration(self):
        # Only commissioned pre-cut inputs and counts. None of the 54 target histories
        # supplies a calibration label, another method's purchases or a future outcome.
        rows = {site: [] for site in self.cfg["past_levels"]}
        for site, levels in self.cfg["past_levels"].items():
            for key in self.release["development"][site]["histories"]:
                h = int(key[1:])
                if h in self.roster["development"][site]:
                    continue
                folder = self.anchor("development", site, h)
                params = read(folder/"run_job.json")["config"]
                level = params[self.source.base["sites"][site]["history_parameter"]]
                if level not in levels:
                    continue
                rows[site].append(dict(level=level, warm_arrivals=params.get("warm_arrivals"),
                    packet=read(folder/"observations.json")["0"], source=sha(folder/"observations.json")))
            if site != "gorge":
                # The earlier independent commissioning cohort supplies the middle prototype.
                parent = self.source.store.parent/"paper_b_trc_development_20261126_v2"/site
                base = self.source.base["sites"][site]["controls"][0]
                for folder in sorted(parent.glob("h*/w00/"+base)):
                    config = read(folder/"run_job.json")["config"]
                    level = config[self.source.base["sites"][site]["history_parameter"]]
                    if level == levels[1]:
                        rows[site].append(dict(level=level, packet=read(folder/"observations.json")["0"],
                                               source=sha(folder/"observations.json")))
                if set(r["level"] for r in rows[site]) != set(levels):
                    raise ValueError("Incomplete independent past-load calibration")
        return rows

    def inputs(self, split, site, h, budget, error, trial):
        if self.history_store(split, site, h) != self.store or self.cfg["native_threads"] != THREADS:
            raise ValueError("This historical participant may only be read from its original seal")
        bank = TrialBank(self.source, split, site, h, self.store, self.cfg["budgets"][split],
                         (split, site, h, self.anchor(split, site, h)), THREADS)
        req = dict(split=split, site=site, history=h, budget=budget, sensor_error=error, trial=trial)
        packet = access(bank, "register", req)
        past, band = assumed_past(site, packet["at_issue"], packet["issue_s"], self.calibration[site],
            self.cfg["past_levels"][site], split == "development", bank.timetable)
        axes = self.cfg["gorge_coaches"] if bank.timetable else self.axes[site][band]
        states, features = hypothesis_grid(axes, packet["physical_prior"])
        case = {**bank.templates[site], "controls": packet["controls"], "timetable": bank.timetable}
        return bank, req, packet, case, past, states, features


class Purchases:
    def __init__(self, bank, req, past, states):
        self.bank, self.req, self.past, self.states = bank, req, past, states
        self.folder = bank.store/"participants"/req["trial"]
        self.path = self.folder/"ledger.json"
        self.trace = read(self.path) if self.path.exists() else {}
        self.bought = {}
        self.pairing = {}

    def __call__(self, world, action, rep):
        if rep not in range(10):
            raise ValueError("Unregistered future order")
        req = self.req
        state = self.states[world]
        past = self.past
        if req["site"] == "bund_waterfront":
            state = {**state, **{k: float(state[k]) for k in ("lower_share", "future_arrival_multiplier")}}
            past = {k: float(v) for k, v in past.items()}
        key = digest([state, past, action, rep, 0])
        query = dict(trial=req["trial"], state=state, control=action, past_load=past, replicate=rep, delay_s=0)
        if key not in self.trace:
            if len(self.trace) >= req["budget"]:
                raise ValueError("Native branch budget exceeded")
            if rep < 8 and any(v["query"]["replicate"] >= 8 for v in self.trace.values()):
                raise ValueError("Search cannot resume after confirmation has started")
            shared = self.bank.store/"purchases"/req["split"]/req["site"]/str(req["history"])/(key+".json")
            if shared.exists():
                payload = read(shared)
                row = payload["row"]
                if digest(row) != payload["sha256"] or row["query"] != {k:v for k,v in query.items() if k!="trial"}:
                    raise ValueError("Shared native receipt changed")
                self.trace[key] = {**row, "query": query}
                write(self.path, self.trace)
            else:
                with queued_worker(THREADS):
                    access(self.bank, "query", query)
                self.trace = read(self.path)
                row = {**self.trace[key], "query": {k:v for k,v in query.items() if k!="trial"}}
                freeze(shared, dict(row=row, sha256=digest(row)))
        self.bought[world, action, rep] = self.trace[key]["response"]
        native = self.bank.store/"probes"/req["split"][0]/digest(past)[:12]/req["site"]/f"h{req['history']:02d}"/digest(state)/f"r{rep}"/"t0"/action
        record = self.trace[key]
        fingerprint = branch_identity(native,record["database"],record["order"])
        draw = (world,rep)
        if fingerprint != self.pairing.setdefault(draw,fingerprint):
            raise ValueError("Native controls do not share a public past, demand roster and future order")
        return self.bought[world, action, rep]


@lru_cache(maxsize=16384)
def branch_identity(folder, database, order, threads=THREADS):
    receipt = read(folder/"branch.json")
    if receipt["database"]!=database or sha(folder/"result.json")!=receipt["result"]:
        raise ValueError("Changed physical branch behind the query meter")
    row = read(folder/"result.json")
    if (row["database"]!=database or row["order"]!=order
            or read(folder/"run_receipt.json").get("simulation_threads")!=threads
            or read(folder/"run_job.json")["config"].get("simulation_threads")!=threads):
        raise ValueError("Native query had a different draw, database or thread count")
    return row["demand"], row["public"], order


def command(args, cfg):
    if args.workers not in (None, 1) or any((args.initializer, args.policy, args.assessment, args.bank_dir)):
        raise ValueError("The registered comparison uses one native worker and eight fixed methods")
    campaign = Campaign(args.workspace.resolve(), args.out, cfg)
    cfg = campaign.cfg
    if args.stage == "plan":
        return {split: dict(histories=table, budgets=cfg["budgets"][split], decisions=sum(map(len,table.values()))*
            len(cfg["methods"])*len(cfg["errors"])*len(cfg["budgets"][split])) for split, table in campaign.roster.items()}
    if args.stage == "collect":
        # Warm only common point-design branches on the development histories; every subsequent
        # trial is still charged both its usual and alternative branches, including cache hits.
        for site, histories in campaign.roster["development"].items():
            for h in histories:
                if campaign.history_store("development",site,h) != campaign.store:
                    continue
                name = f"warm-d-{site}-{h:02d}"
                bank, req, packet, case, past, states, features = campaign.inputs("development",site,h,6,0,name)
                meter = Purchases(bank,req,past,states)
                for action in case["controls"]:
                    meter(next(iter(features)),action,0)
                print(f"Commissioned {name} ({len(meter.trace)} branches)",file=sys.stderr,flush=True)
        return dict(development_centres=sum(map(len,campaign.roster["development"].values())))
    from .budget_trials import execute
    return execute(args, campaign)
