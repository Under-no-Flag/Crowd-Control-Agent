"""Portable development inputs and site-level evidence from verified native histories."""
from statistics import fmean, stdev

from crowd_control_agent.experiments.benchmark_history_extension import extension
from crowd_control_agent.provenance import digest, read, sha, write
from .benchmark import report
from .benchmark_strata import diagnose


def publish(args):
    summary = report(args)
    root = args.workspace.resolve()
    spec = read(root/"config/experiments/protocols/trc_sites.json")
    storage = (args.out or root/"artifacts/unified").resolve()/spec["id"]
    extra = extension(root,spec)
    if not (storage/"extra_histories.json").exists():
        return {**summary, "additional_histories": "pending"}
    history = read(storage/"collect.json")+read(storage/"extra_histories.json")
    public = {str(e):{} for e in spec["relative_sensor_errors"]}
    assigned = set()
    for name,site in spec["sites"].items():
        base = [r for r in history if r["site"] == name]
        expected = site["histories"]+(len(extra["warm_arrivals"]) if name == extra["site"] else 0)
        if sorted(r["history"] for r in base) != list(range(1,expected+1)):
            raise ValueError("Missing or repeated independent history at "+name)
        stamps = {}
        for r in base:
            key = f'{name}/h{r["history"]:02d}'
            path = storage/key/"w00"/site["controls"][0]
            obs = read(path/"observations.json")
            if read(path/"result.json") != r or digest(obs) != r["public"] or r["history_seed"] in assigned:
                raise ValueError("Changed history or repeated seed at "+key)
            assigned.add(r["history_seed"])
            stamps[key] = r["database"]
            for e,packet in obs.items():
                public[e][key] = packet
        values = [r["exit"] if name == "gorge" else r["cost_by_terminal_weight"]["60"]
                  if name == "bund_waterfront" else r["cost"] for r in base]
        summary["sites"][name].update(n_histories=expected, mean=fmean(values), sample_sd=stdev(values),
            range=[min(values),max(values)], baseline_databases=stamps,
            distinct_prefixes={e:len({digest(v) for k,v in samples.items() if k.startswith(name+"/")})
                               for e,samples in public.items()},
            nonzero_readings=[min(r["nonzero"] for r in base), max(r["nonzero"] for r in base)])
    summary["additional_history_registration"] = sha(storage/"extra_history_registration.json")
    summary["oracle_evidence"] = diagnose(args)
    heldout = storage/"independent/scores.json"
    if heldout.exists():
        s = read(heldout)
        overlap = {}
        for r in s["rows"]:
            path = heldout.parent/r["site"]/"h01"/f'w{r["world"]:02d}'/r["control"]
            clean = read(path/"observations.json")["0"]
            overlap[r["site"]] = [k for k,v in public["0"].items() if k.startswith(r["site"]+"/") and v == clean]
        summary["independent"] = {"registration":s["registration"], "sites":s["sites"],
                                  "development_histories_with_same_clean_prefix":overlap,
                                  "native_cells":len(s["rows"]), "archive_sha256":sha(heldout)}
    destination = root/"doc/record/assets"
    for e,samples in public.items():
        write(destination/f"2026-11-26_TRC公开计数_{e}.json",samples)
    write(destination/"2026-11-26_TRC三场景开发基准核验.json",summary)
    return {"sites": {k: {"histories":v["n_histories"], "distinct_prefixes":v["distinct_prefixes"]}
                      for k,v in summary["sites"].items()}, "independent_cells":summary.get("independent",{}).get("native_cells")}
