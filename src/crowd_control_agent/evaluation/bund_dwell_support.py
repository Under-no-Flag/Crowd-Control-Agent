"""Post-registration Bund sensitivity analysis conditional on the realized past visits."""
import csv
from pathlib import Path

from crowd_control_agent.experiments.benchmark_revision import RevisedBenchmark
from crowd_control_agent.orchestration.conditional_benchmark import classify, prepare
from crowd_control_agent.orchestration.native_capacity import queued_worker
from crowd_control_agent.provenance import digest, exclusive, freeze, read, sha
from crowd_control_agent.simulation.bund_visits import remaining, visits


SITE = "bund_waterfront"
SPLIT = "test"


def cutoff_visits(events, visitors, cut, ordinary):
    """Reconstruct the state just before redraw, including starts at the cutoff."""
    starts = {}
    for row in events:
        t = int(row["second"])
        if t > cut:
            break
        if row["event"] == "view":
            person = int(row["visit"])
            if person in starts:
                raise ValueError("Duplicate sightseeing episode")
            starts[person] = t
    active = []
    for person, start in sorted(starts.items()):
        end = start + remaining(ordinary, 0, visitors[person]["duration_u"])
        if end > cut:
            active.append([person, start, cut - start])
    return active


def read_cutoff(folder):
    job = read(folder/"run_job.json")
    cfg = job["config"]
    roster = (job["visitors"] if "visitors" in job else visits(cfg, job["world"], job["seed"]))
    with (folder/"events.csv").open(newline="") as stream:
        return cutoff_visits(csv.DictReader(stream), roster, cfg["issue_s"], cfg["view_durations_s"]["ordinary"])


def partition(states, active):
    # An ongoing visit must still have at least one second left.
    oldest = max((age for _, _, age in active), default=-1)
    return [i for i,state in enumerate(states) if state["dwell_max_s"] > oldest]


def enrollment(bank, history):
    """Only a sealed baseline or an SDK failure at the registered redraw can anchor a repair."""
    task = bank.task(SPLIT,SITE,history)
    base = bank.base["sites"][SITE]["controls"][0]
    for state in task["states"]:
        folder = bank.store/SPLIT/SITE/f"h{history:02}"/digest(state)/"r0/t0"/base
        if not (folder/"run_receipt.json").is_file():
            continue
        receipt = read(folder/"run_receipt.json")
        if (folder/"branch.json").is_file():
            bank.branch(SPLIT,SITE,history,state,base)
        elif (receipt.get("success") is not False or
              not receipt.get("error","").strip().endswith("ValueError: Age outside the support of an ongoing visit") or
              "row[\"residual_u\"]" not in receipt["error"]):
            continue
        job = read(folder/"run_job.json")
        cfg = job["config"]
        if (job["seed"] != task["order"] or cfg["history_seed"] != task["seed"] or
                job["control"] != base or cfg["issue_s"] != bank.templates[SITE]["cut"] or
                cfg["view_durations_s"]["long"][1] != state["dwell_max_s"]):
            raise ValueError("Cutoff evidence does not match the enrolled case")
        active = read_cutoff(folder)
        eligible = partition(task["states"],active)
        if not receipt["success"] and state["dwell_max_s"] > max((r[2] for r in active),default=-1):
            raise ValueError("Archived cutoff cannot explain the reported failure")
        return dict(history=history, cut=cfg["issue_s"], active=active, states=task["states"],
                    eligible=eligible, excluded=[i for i in range(len(task["states"])) if i not in eligible],
                    source=folder.relative_to(bank.store).as_posix(),
                    files={name:sha(folder/name) for name in ("run_job.json","run_receipt.json","events.csv")})
    raise ValueError("Expected a registered baseline replay or a preserved cutoff failure")


class SupportedBranches:
    def __init__(self, bank, store, evidence):
        self.parent = bank
        self.store = store
        self.base = bank.base
        self.evidence = evidence

    def task(self,split,site,history):
        return {"states":[self.evidence["states"][i] for i in self.evidence["eligible"]]}

    def branch(self,split,site,history,state,action,rep):
        result, folder = self.parent.branch(split,site,history,state,action,rep)
        if read_cutoff(folder) != self.evidence["active"]:
            raise ValueError("Native branch does not reproduce the enrolled cutoff visits")
        return result, folder


def command(args,preset):
    if (args.stage not in ("diagnose","evaluate","report") or args.workers not in (None,1)
            or any((args.assessment,args.initializer,args.policy,args.bank_dir))):
        raise ValueError("Use diagnose, evaluate or report with one worker for a Bund dwell sensitivity case")
    opts = read(args.config) if args.config else {"history":preset["history"]}
    if set(opts)!={"history"}:
        raise ValueError("Expected one held-out Bund history")
    bank = RevisedBenchmark(args.workspace,args.out,read(args.workspace/preset["revision"]))
    if args.stage=="evaluate" and (not args.reference or read(args.reference)!=bank.test):
        raise ValueError("Unexpected held-out manifest")
    prepare(bank)
    h = opts["history"]
    bank.task(SPLIT,SITE,h)
    store = bank.store/preset["id"]
    case = store/"enrollment"/f"h{h:02}"
    # The initial failure remains the source across retries, even after eligible runs exist.
    with exclusive(case):
        path = case/"cutoff.json"
        evidence = read(path) if path.is_file() else enrollment(bank,h)
        for name,expected in evidence["files"].items():
            if sha(bank.store/evidence["source"]/name)!=expected:
                raise ValueError("Archived cutoff evidence changed")
        if evidence["states"]!=bank.task(SPLIT,SITE,h)["states"] or evidence["eligible"]!=partition(evidence["states"],evidence["active"]):
            raise ValueError("Registered dwell support differs from the original task or cutoff")
        freeze(path,evidence)
        freeze(case/"registration.json",dict(rule=sha(Path(__file__)),cutoff=sha(path),
            scoring_rules=sha(bank.store/"evaluation_design/v2/registration.json"),
            test_schedule=read(bank.store/"curator/test_commitment.json")["schedule"]))
    summary = dict(history=h,endpoint="post_registration_fixed_past",cut=evidence["cut"],
                   ongoing=len(evidence["active"]),oldest_s=max((r[2] for r in evidence["active"]),default=None),
                   eligible=evidence["eligible"],excluded=evidence["excluded"],orders={})
    if args.stage=="evaluate" and evidence["eligible"]:
        proxy = SupportedBranches(bank,store,evidence)
        with queued_worker(4):
            for rep in bank.test["replicates"]:
                classify(proxy,SPLIT,SITE,h,rep)
    for rep in bank.test["replicates"]:
        f=store/"oracle"/SPLIT/SITE/f"h{h:02}"/f"r{rep}.json"
        if f.is_file():
            result=read(f)
            summary["orders"][str(rep)] = dict(category=result["category"],cells=result["measured_cells"],sha256=sha(f))
    return summary
