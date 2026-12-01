"""Export field measurements without curator assignments, scores, or future readings."""
from crowd_control_agent.experiments.inspection_timing import branch_folder
from crowd_control_agent.provenance import digest, freeze, read, sha, write


def public_path(root, spec):
    record = root/spec["record"]
    return record.with_name(record.stem+"_公开观测.json")


def publish(root,store,spec,base,templates,draws,selection):
    splits = {}
    for split,sites in draws.items():
        rows = {}
        for site,items in sites.items():
            cases = read(store/split/(site+"_cases.json"))
            observations = []
            delay = selection["clocks"][site]
            cut = templates[site]["cut"]
            for h,(_,_,index) in enumerate(items,1):
                loc = branch_folder(store,split,site,h,0,index,0,base["sites"][site]["controls"][0])
                if sha(loc/"observations.json")!=read(loc/"seal.json")["observations"]:
                    raise ValueError("Changed public history")
                prefix = read(loc/"observations.json")
                tracks = {}
                for key,early in prefix.items():
                    latest = cases[h-1]["clocks"][str(delay)]["tracks"][key][spec["selected_variant"]]["packet"]
                    if any(t>a or a>cut for t,a,_,_ in early) or any(t>a or a>cut+delay for t,a,_,_ in latest):
                        raise ValueError("Public packet contains observations after its issue time")
                    tracks[key] = dict(at_issue=early,at_inspection=latest)
                observations.append(dict(history=h,cut_s=cut,decision_s=cut+delay,tracks=tracks))
            rows[site] = observations
        splits[split] = rows
    public = dict(design=spec["id"],selection=sha(store/"qualification/selection.json"),
                  variant=spec["selected_variant"],splits=splits)
    file = public_path(root,spec)
    freeze(store/"publication/public_input.json",public)
    write(file,public)
    return dict(path=file.relative_to(root).as_posix(),sha256=sha(file),content_digest=digest(public))


def field_reading(public, request):
    allowed = {"split","site","history","sensor_error","as_of_s"}
    if set(request)-allowed or not {"split","site","history"}<=set(request):
        raise ValueError("Select split, site, history, and optionally sensor_error and as_of_s")
    split,site,h = request["split"],request["site"],request["history"]
    if not isinstance(split,str) or not isinstance(site,str) or split not in public["splits"] or site not in public["splits"][split]:
        raise ValueError("Unknown inspection split or scene")
    group = public["splits"][split][site]
    if type(h) is not int or not 1<=h<=len(group):
        raise ValueError("Unknown inspection history")
    row = group[h-1]
    now = request.get("as_of_s",row["decision_s"])
    error = request.get("sensor_error",0.15)
    if type(error) not in (float,int) or error not in (0,0.15) or type(now) is not int or now<row["cut_s"]:
        raise ValueError("Use a registered sensor error and an issue time at or after the cutoff")
    track = row["tracks"]["0" if error==0 else "0.15"]
    ready = now >= row["decision_s"]
    return dict(site=site,history=h,split=split,cut_s=row["cut_s"],as_of_s=now,inspection_s=row["decision_s"],
                sensor_error=error,ready=ready,at_issue=track["at_issue"],at_inspection=track["at_inspection"] if ready else [])


def command(args,spec):
    if not args.config or any((args.reference,args.bank_dir,args.initializer,args.assessment,args.policy,args.workers)):
        raise ValueError("Inspect the published field input using --config and a case selection")
    root = args.workspace.resolve()
    shipped = public_path(root,spec)
    if args.out:
        archived = args.out.resolve()/spec["id"]/"publication"
        path,record = archived/"public_input.json", archived/"release.json"
    else:
        path,record = shipped,root/spec["record"]
    receipt = read(record)["public_input"]
    if sha(path)!=receipt["sha256"] or shipped.relative_to(root).as_posix()!=receipt["path"]:
        raise ValueError("Published field measurements differ from their release")
    return field_reading(read(path),read(args.config))
