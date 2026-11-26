"""Per-method development queries with immutable task registration and native-call accounting."""
from argparse import Namespace

from crowd_control_agent.config.experiment import identifier
from crowd_control_agent.experiments.benchmark_sites import command, worlds
from crowd_control_agent.experiments.benchmark_history_extension import collect_extra, extension
from crowd_control_agent.provenance import digest, exclusive, freeze, read, sha, write


def price(trace, limit, world, control, baseline):
    key = f"{world}/{control}"
    if key in trace:
        return key
    if len(trace) >= limit:
        raise ValueError("Registered physical query budget exhausted")
    if control != baseline and f"{world}/{baseline}" not in trace:
        raise ValueError("Purchase the paired baseline for this world first")
    return key


def access(args):
    if not args.config or any(getattr(args, n) is not None for n in ("policy","assessment","initializer")):
        raise ValueError("Supply the benchmark trial settings via --config")
    root = args.workspace.resolve()
    spec = read(root/"config/experiments/protocols/trc_sites.json")
    extra = extension(root,spec)
    storage = (args.out or root/"artifacts/unified").resolve()/spec["id"]
    req = read(args.config)
    name = identifier(req.get("trial"))
    folder = storage/"trials"/name
    with exclusive(folder):
        if args.stage == "register":
            if set(req) != {"trial","site","history","budget","sensor_error"} or req["site"] not in spec["sites"]:
                raise ValueError("Expected a registered site, history, budget and sensor_error")
            site = spec["sites"][req["site"]]
            total = site["histories"] + (len(extra["warm_arrivals"]) if req["site"] == extra["site"] else 0)
            if (type(req["history"]) != int or not 1 <= req["history"] <= total
                    or req["budget"] not in spec["proposed_query_budgets"]
                    or req["sensor_error"] not in spec["relative_sensor_errors"]):
                raise ValueError("Invalid history, budget or observation track")
            source = storage/req["site"]/f'h{req["history"]:02d}'/"w00"/site["controls"][0]
            packet = read(source/"observations.json")
            if digest(packet) != read(source/"result.json")["public"]:
                raise ValueError("Public history failed verification")
            track = next(str(e) for e in spec["relative_sensor_errors"] if e == req["sensor_error"])
            freeze(folder/"registration.json", {**req, "protocol":digest([spec,extra]), "prefix":digest(packet[track])})
            return {"at_issue":packet[track], "controls":site["controls"], "worlds":worlds(site), "budget":req["budget"]}
        if set(req) != {"trial","world","control"}:
            raise ValueError("Expected trial, world and control")
        reg = read(folder/"registration.json")
        if reg["protocol"] != digest([spec,extra]):
            raise ValueError("Trial was registered against a different protocol")
        site = spec["sites"][reg["site"]]
        w, a = req["world"], req["control"]
        if type(w) != int or not 0 <= w < len(worlds(site)) or a not in site["controls"]:
            raise ValueError("Unregistered query")
        ledger = folder/"ledger.json"
        trace = read(ledger) if ledger.exists() else {}
        key = price(trace, reg["budget"], w, a, site["controls"][0])
        if key not in trace:
            # The curator materializes or verifies a cell. Only its response crosses the trial interface.
            selection = folder/f"cell_{w}_{a}.json"
            freeze(selection, {"site":reg["site"], "history":reg["history"], "world":w, "control":a})
            options = Namespace(**{**vars(args), "stage":"run", "config":selection, "workers":1})
            if reg["history"] > site["histories"]:
                collect_extra(options,read(selection))
            else:
                command(options)
            base = storage/reg["site"]/f'h{reg["history"]:02d}'/f"w{w:02d}"
            result = read(base/a/"result.json")
            paired = read(base/site["controls"][0]/"result.json")
            if (paired["public"], paired["demand"]) != (result["public"], result["demand"]):
                raise ValueError("Queried arm differs from its matched baseline")
            fields = {"station": ("cost","peak","exit"), "gorge": ("cost","streak","exit"),
                      "bund_waterfront": ("blocked","terminal_blocked","entrance_peaks","local_streaks",
                                          "spatial_pass","cost_by_terminal_weight","exits")}
            trace[key] = {"result_sha256":sha(base/a/"result.json"),
                          "response":{k:result[k] for k in fields[reg["site"]]}}
            write(ledger, trace)
        return {"used":len(trace), "limit":reg["budget"], "response":trace[key]["response"]}
