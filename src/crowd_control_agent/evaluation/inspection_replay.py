"""Conservative new-camera bounds on the original, early-stopped reversal certificates."""
from pathlib import Path

from crowd_control_agent.analysis.inspection_observations import packet, series
from crowd_control_agent.evaluation.conditional_test import compatible
from crowd_control_agent.provenance import digest, exclusive, freeze, read, sha


def diagnose(root,store,spec,base,templates):
    archive = store.parent/spec["original_inspection"]
    release = read(archive/"final.json")
    if sha(archive/"final.json") != spec["original_release_sha256"] or release["completed"]!=17:
        raise ValueError("The original reversal cohort differs")
    prior = read(archive/"registration/native_roots.json")
    roots = (store.parent/prior["serial"], archive.parent)
    statuses,detail = {},{}
    options = [v for v in spec["variants"] if v!="issue"]
    for case,meta in release["cases"].items():
        f = archive/case/"result.json"
        if sha(f) != meta["receipt"] or read(f.parent/"seal.json")["result"] != meta["receipt"]:
            raise ValueError("Changed inspection outcome")
        result = read(f)
        site = result["site"]
        star = (result["realized_world"],result["realized_order"])
        arms = base["sites"][site]["controls"]
        evidence = {(x["world"],x["order"],x["action"]):x["passes"] for x in result["paired_evidence"]}
        if not all((*star,a) in evidence for a in arms[1:]):
            raise ValueError("Incomplete realized action menu")
        viable = [a for a in arms[1:] if evidence[*star,a]]
        clean = {v:{} for v in options}
        noisy = {}
        if viable:
            clocks = templates[site]
            states = read(archive.parent/"oracle/test"/case/"r0.json")["states"]
            for item in result["examined"]:
                wr = item["world"],item["order"]
                rel = Path("test")/case/digest(states[wr[0]])/f"r{wr[1]}"/"t0"/arms[0]
                loc = next((p/rel for p in roots if (p/rel/"branch.json").is_file()
                            and read(p/rel/"branch.json")["database"]==item["database"]),None)
                if loc is None:
                    raise ValueError(f"Registered ordinary branch unavailable at {case}, {wr}")
                reg = read(loc/"branch.json")
                if reg["result"] != sha(loc/"result.json") or reg["inspection"] != sha(loc/"inspection.json"):
                    raise ValueError("Changed usual branch")
                now = result["decision_s"]
                frames = series(root,store/"camera_cache",loc,site,spec,now-clocks["lag"])
                seed = read(loc/"result.json")["history_seed"]
                for opt in options:
                    args = (frames,seed,now,clocks["lag"],base["sites"][site]["inspection"],
                            spec["sites"][site]["upstream"],spec["window_offsets_s"],opt)
                    clean[opt][wr] = packet(*args)
                    if opt=="original_single" and clean[opt][wr]!=item["clean"]:
                        raise ValueError("Old signed inspection is not reproducible")
                    if wr==star:
                        for err in spec["tracks"]:
                            noisy[opt,str(err)] = packet(*args,error=err)
                            if opt=="original_single" and noisy[opt,str(err)]!=result["at_inspection"][str(err)]:
                                raise ValueError("Released reference count differs")
        result_map = {}
        for err in spec["tracks"]:
            k = str(err)
            result_map[k] = {}
            for opt in options:
                keep = [wr for wr,p in clean[opt].items() if compatible(noisy[opt,k],p,err)]
                if viable and star not in keep:
                    raise ValueError("Reference world was excluded")
                possible = [a for a in viable if all(evidence.get((*wr,a)) is not False for wr in keep)]
                certified = [a for a in possible if result["exhaustive"] and all(evidence.get((*wr,a)) is True for wr in keep)]
                status = "solved" if certified else "undetermined" if possible else "refuted"
                if opt=="original_single" and (status=="undetermined" or set(certified)!=set(result["common"][k])):
                    raise ValueError("Failed to reproduce the original positive or negative certificate")
                if not viable:
                    keep = [star]
                result_map[k][opt] = dict(status=status,compatible_examined=len(keep),possible=possible,certified=certified)
                counts = statuses.setdefault(k,{}).setdefault(opt,dict(solved=0,refuted=0,undetermined=0))
                counts[status] += 1
        detail[case] = result_map
    output = dict(source=spec["original_release_sha256"],histories=17,counts=statuses,cases=detail,
                  original_hashes={key:meta["receipt"] for key,meta in release["cases"].items()},
                  camera=sha(Path(__file__).parents[1]/"analysis/bund_inspection_camera.py"),
                  replay=sha(Path(__file__)),reader=sha(Path(__file__).parents[1]/"analysis/inspection_observations.py"))
    with exclusive(store/"retrospective"):
        freeze(store/"retrospective/cases.json",output)
    return dict(histories=17,counts=statuses,receipt=sha(store/"retrospective/cases.json"))
