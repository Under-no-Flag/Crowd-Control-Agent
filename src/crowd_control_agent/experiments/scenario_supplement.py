"""Register the scenario inputs separately from future oracle outcomes."""
from ..provenance import exclusive, freeze, read, sha
from ..simulation.scenario_prefix import capture, native_folder
from ..simulation.scenario_outages import models, new_outages


def geometry_bank(root,store,reference):
    folder = store/"models"
    with exclusive(folder/"build"):
        from inspect import getsource
        from .bund_common import reopening_model
        from .bund_controls import paired_gate_model
        from ..simulation.scenario_outages import narrow_stair
        from ..simulation.massmotion import INSTALL
        from ..provenance import digest
        source = root/read(root/"config/experiments/bund_waterfront.json")["model"]
        freeze(folder/"sources.json",dict(station=sha(root/"models/anonymous_station/station.mm"),
               bund=sha(source),operations=digest([getsource(f) for f in (models,narrow_stair,reopening_model,paired_gate_model)]),
               widths=[[s,w] for s,w,_,_ in reference["station_outages"]],
               event_template=sha(INSTALL/"Examples/PlatformCapacityManagement.mm"),
               clock_template=sha(INSTALL/"Examples/TransitHub.mm")))
        if (folder/"identity.json").exists():
            expected = read(folder/"identity.json")
            values = {k:folder/(k+".mm") for k in expected}
            if any(sha(path)!=expected[k] for k,path in values.items()):
                raise ValueError("Changed registered geometry")
            return values
        geometry = models(root,folder,reference)
        freeze(folder/"identity.json",{k:sha(v) for k,v in geometry.items()})
    return geometry


def command(args,preset):
    root = args.workspace.resolve()
    store = (args.out or root/"artifacts/unified").resolve()/preset["id"]
    if args.stage=="inspect" and args.config and not any((args.workers,args.reference,args.policy,args.assessment,
                                                          args.initializer,args.bank_dir)):
        from .scenario_cell import inspect
        return inspect(root,store,read(args.config))
    protocol = read(root/preset["protocol"])
    heldout = read(root/preset["holdout"])
    parent = read(root/protocol["parent_protocol"])
    templates = {c["scene"]:c for c in read(root/parent["base_protocol"])["tasks"]}
    selected_site = None
    if args.stage=="collect" and args.config:
        selection = read(args.config)
        if set(selection)!={"site"} or selection["site"] not in protocol["sites"]:
            raise ValueError("The prefix collection filter requires a registered site")
        selected_site = selection["site"]
    if args.stage=="bank" and args.reference and read(args.reference)==heldout and not any(
            (args.workers,args.config,args.initializer,args.policy,args.assessment,args.bank_dir)):
        return {k:str(v) for k,v in geometry_bank(root,store,heldout).items()}
    if args.stage=="verify" and args.reference and read(args.reference)==heldout and not any(
            (args.workers,args.config,args.initializer,args.policy,args.assessment,args.bank_dir)):
        from ..simulation.scenario_outages import check_directional_reopening
        return check_directional_reopening(root,store,parent,templates)
    if args.stage not in ("collect","register","plan") or args.workers not in (None,1) or any(
            x is not None for x in (args.reference,args.initializer,args.policy,args.assessment,args.bank_dir)) or (
                args.config is not None and not selected_site):
        raise ValueError("Use plan, collect (camera prefixes) or register (scenario inputs)")
    if args.stage == "collect":
        result = []
        # Interleave sites so the first three receipts exercise all native models.
        with exclusive(store/("capture_"+selected_site if selected_site else "capture")):
            for index in range(max(len(s["cases"]) for s in protocol["sites"].values())):
                for i,(site,settings) in enumerate(protocol["sites"].items()):
                    if index >= len(settings["cases"]) or (selected_site and site!=selected_site):
                        continue
                    history = settings["cases"][index]
                    seed = heldout["history_seed_base"]+100*i+index
                    folder = native_folder(store,settings,history[0])
                    with exclusive(folder/"capture_lock"):
                        receipt,_ = capture(root,folder,site,settings,history,seed,templates,parent)
                    result.append(receipt["database_sha256"])
            if selected_site:
                return dict(site=selected_site,captured=len(result),distinct=len(set(result)))
            geometry = geometry_bank(root,store,heldout)
            for site,history,seed,_,model in new_outages(heldout):
                receipt,_ = capture(root,store/"native"/history[0],site,protocol["sites"][site],
                                    history,seed,templates,parent,geometry[model])
                result.append(receipt["database_sha256"])
        return dict(captured=len(result),distinct=len(set(result)),output=str(store))
    from .scenario_pool import register
    if args.stage=="register":
        with exclusive(store/"registration_lock"):
            return register(root,store,preset,protocol,heldout,args.stage)
    return register(root,store,preset,protocol,heldout,args.stage)
