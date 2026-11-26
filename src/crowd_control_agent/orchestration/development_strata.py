"""Resume development-only oracle acquisition from signed native branch archives."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from pathlib import Path
import sys
from threading import Lock

from crowd_control_agent.evaluation import capacity_strata
from crowd_control_agent.evaluation.capacity_strata import certificate, next_cell, station_capacity
from crowd_control_agent.experiments import benchmark_sites
from crowd_control_agent.experiments.benchmark_history_extension import extension
from crowd_control_agent.provenance import digest, exclusive, freeze, read, sha, write
from .comparison import native_identity


def stratify(args, workers):
    if any((args.policy,args.initializer,args.assessment,args.config,args.reference,args.bank_dir)):
        raise ValueError("Stratification uses the registered development panel")
    root = args.workspace.resolve()
    protocol = root/"config/experiments/protocols"
    spec = read(protocol/"trc_sites.json")
    rule = read(protocol/"trc_development_strata.json")
    extra = extension(root,spec)
    storage = (args.out or root/"artifacts/unified").resolve()/spec["id"]
    output = storage/rule["id"]
    templates = {r["scene"]:r for r in read(root/spec["base_protocol"])["tasks"]}
    sites = spec["sites"]
    extended = deepcopy(spec)
    extended["sites"][extra["site"]].update(history_parameter="warm_arrivals",
        levels=[None]*(extra["first_history"]-1)+extra["warm_arrivals"])
    sys.path.insert(0,str(root/"scripts"))
    completion_lock = Lock()
    remaining = set()

    def history(job):
        name,h = job
        site = sites[name]
        count = len(benchmark_sites.worlds(site))
        controls = site["controls"]
        parent = storage/name/f"h{h:02d}"
        anchor = read(parent/"w00"/controls[0]/"result.json")
        rows, capacity, evidence, demands = {}, {}, {}, {}
        path = output/name/(parent.name+".json")

        def accept(branch):
            row = read(branch/"result.json")
            w,a = row["world"],row["control"]
            dbname = {"station":"station","gorge":"gorge","bund_waterfront":"waterfront"}[name]+".mmdb"
            if (branch != parent/f"w{w:02d}"/a or a not in controls or not 0 <= w < count
                or row["site"] != name or row["history"] != h or row["order"] != site["first_order"]+h-1
                or row["parameters"] != benchmark_sites.worlds(site)[w] or not row["nonzero"]
                or row["public"] != anchor["public"] or digest(read(branch/"observations.json")) != anchor["public"]
                or demands.setdefault(w,row["demand"]) != row["demand"] or sha(branch/dbname) != row["database"]):
                raise ValueError(f"Unregistered or unpaired native result at {branch}")
            rows[w,a] = row
            evidence[f"{w}/{a}"] = sha(branch/"result.json")
            if name == "station":
                if sha(branch/"frames.csv") != read(branch/"run_files.json")["frames.csv"]:
                    raise ValueError(f"Unverified station occupancy at {branch}")
                capacity[w,a] = station_capacity(branch,rule["station"])

        for file in sorted(parent.glob("w*/*/result.json")):
            accept(file.parent)
        current = extended if name==extra["site"] and h>=extra["first_history"] else spec

        def acquire(cell):
            w,a = cell
            try:
                benchmark_sites.materialize(root,storage,current,templates,(name,h-1,w,a))
            except ValueError as exc:
                if name != "station" or not str(exc).startswith("Unexplained path to street "):
                    raise
                from crowd_control_agent.evaluation.station_routes import verify_detour
                verify_detour(parent/f"w{w:02d}"/a,spec,templates[name],h,w,a)
            return parent/f"w{w:02d}"/a

        while True:
            result = certificate(name,controls,count,rows,capacity)
            result.update(site=name,history=h,public=anchor["public"],results=evidence)
            if capacity:
                result["station_capacity"] = {f"{w}/{a}":v for (w,a),v in capacity.items()}
            write(path,result)
            if result["category"] != "unresolved":
                return name,h,result["category"]
            w,a = next_cell(controls,count,rows,result,paired=name != "bund_waterfront")
            with completion_lock:
                sole_history = remaining == {job}
            batch = [(w,a)]
            if workers==2 and sole_history and name=="bund_waterfront":
                # These spatial tests are independent of a paired baseline. Reuse
                # the idle second slot, keeping both native witnesses in the panel.
                if a==controls[0]:
                    extra_cells = [(i,a) for i in range(count) if i!=w and (i,a) not in rows]
                else:
                    others = dict.fromkeys([site["pilot_action"],*controls[1:]])
                    extra_cells = [(w,b) for b in others if b!=a and (w,b) not in rows]
                batch.extend(extra_cells[:1])
            if len(batch)==1:
                accept(acquire(batch[0]))
            else:
                with ThreadPoolExecutor(2) as pair:
                    for folder in pair.map(acquire,batch):
                        accept(folder)

    with exclusive(storage):
        registration = read(storage/"registration.json")
        if (registration["protocol"] != spec or
            registration["native"] != native_identity(root,{"tasks":[templates[n] for n in sites]})
            or any(sha(root/"src/crowd_control_agent/experiments"/f) != v for f,v in registration["sources"].items())
            or read(storage/"extra_history_registration.json")["extension"] != extra
            or any(sha(storage/p) != v for p,v in read(storage/"gate_models.json").items())):
            raise ValueError("Native registration mismatch")
        freeze(output/"protocol.json",dict(rule=rule,parent_sha256=sha(storage/"registration.json"),
               extension_sha256=sha(storage/"extra_history_registration.json"),
               oracle_sha256=sha(Path(capacity_strata.__file__))))
        jobs = [(n,h) for n in sites for h in range(1,1+sites[n]["histories"]+
                        (len(extra["warm_arrivals"]) if n==extra["site"] else 0))]
        remaining.update(jobs)
        def recorded(job):
            try:
                result = history(job)
                with completion_lock:
                    remaining.remove(job)
                return result
            except Exception as exc:
                name,h = job
                write(output/"attempt_errors"/name/f"h{h:02d}.json",dict(error=repr(exc)))
                raise

        with ThreadPoolExecutor(workers) as pool:
            results = list(pool.map(recorded,jobs))
        summary = {n:dict(Counter(v for site,_,v in results if site==n)) for n in sites}
        freeze(output/"summary.json",summary)
        return summary
