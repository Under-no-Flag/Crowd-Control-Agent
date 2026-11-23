"""Original Paper B visible-occupancy threshold baseline, separated from the registered booking rule."""
import argparse
import csv
import gzip
import hashlib
import struct
from pathlib import Path

from register_paper_b_external_verification import ROOT, load, sha
from score_paper_b_external_verification import expect, write_once


CONFIG = ROOT / "config/paper_b_visible_count_rule.json"


def public_counts(path, issue, signature):
    """Reproduce the SDK hash for every public observation used and count visible tracks per frame."""
    counts = [0]*issue
    digest = hashlib.sha256()
    previous, seen = 0, set()
    with gzip.open(path,"rt",newline="",encoding="utf8") as f:
        rows = csv.reader(f)
        expect(next(rows) == ["available_second","track","x_m","z_m"], "Different public observation format")
        for s,track,x,z in rows:
            second, track_id = int(s), int(track)
            if second != previous:
                expect(second == previous+1 and second <= issue, "Missing, reordered or postissue frame")
                previous,seen = second,set()
            expect(1 <= second <= issue and track_id not in seen,"Duplicate track or bad frame")
            seen.add(track_id)
            digest.update(struct.pack("<iIdd",second,track_id,float(x),float(z)))
            counts[second-1] += 1
    expect(all(counts) and digest.hexdigest() == signature, "Public frame/support fingerprint mismatch")
    return counts


def threshold(counts):
    expect(len(counts)>0,"Empty development window")
    return sorted(counts)[(3*len(counts)+3)//4-1]


def action(value, registration):
    return registration["trigger_action"] if value > registration["threshold_people"] else registration["otherwise"]


def register(config):
    spec = load(config)
    out,bank = (ROOT/spec[k] for k in ("output","bank"))
    out.mkdir(parents=True, exist_ok=True)
    expect((spec["development_statistic"],spec["issue_feature"],spec["operator"]) ==
        ("nearest_rank_upper_quartile","last_available_frame_occupancy",">"),"Unsupported rule")
    info = load(bank/"public.json")
    original = bank/info["file"]
    expect(sha(original) == info["sha256"] and info["available_at_s"] <= info["issue_s"],"Development packet mismatch")
    counts = public_counts(original,info["issue_s"],info["history_sha256"])
    registered = dict(config_sha256=sha(config), source_sha256=sha(Path(__file__)), original_sha256=sha(original),
        development_history=info["history_sha256"], frames=len(counts), threshold_people=threshold(counts),
        trigger_action=spec["trigger_action"], otherwise=spec["otherwise"])
    path = out/"registration.json"
    write_once(path,registered)
    return registered


def decide(config):
    spec = load(config)
    out = ROOT/spec["output"]
    registered = register(config)
    results = []
    def issue(panel,event,packet,stream):
        result = dict(panel=panel,event=event,method="visible_count_rule",budget_name="zero_native",
                      cost=dict(search=0,confirmation=0,total=0))
        if not stream.is_file() and panel=="transfer":
            results.append(dict(**result,available=False,reason="Public frame series unavailable"))
            return
        expect(packet["available_at"]<=packet["issue"],"Late public panel")
        counts = public_counts(stream,packet["issue"],packet["history"])
        chosen = action(counts[-1],registered)
        results.append(dict(**result,available=True,visible_people=counts[-1],issue=packet["issue"],
            history=packet["history"],archive_sha256=sha(stream),
            decision=dict(status="direct",action=chosen,menu=[chosen],conditions=[])))
    for panel,source in spec["panels"].items():
        experiment = load(ROOT/source)
        panel_folder = ROOT/experiment["output"]
        expect(sha(panel_folder/"public.json")==load(panel_folder/"decision_seal.json")["public"],"Changed panel")
        for event,packet in load(panel_folder/"public.json").items():
            issue(panel,event,packet,Path(experiment["native_root"])/"public"/event/"public_positions.csv.gz")
    transfer = ROOT/spec["transfer"]
    archives = sorted((transfer/"public/evaluation").glob("*.json"))
    expect({p.name:sha(p) for p in archives} == load(transfer/"evaluation_seal.json")["packets"],"Changed transfer panel")
    for packet in archives:
        issue("transfer",packet.stem,load(packet),Path(spec["transfer_public_root"])/packet.stem/"public_positions.csv.gz")
    write_once(out/"decisions.json",results)
    write_once(out/"seal.json",dict(registration=sha(out/"registration.json"),decisions=sha(out/"decisions.json")))
    print(out/"seal.json",sha(out/"seal.json"),flush=True)


def score(config):
    from score_paper_b_residual_validation import aggregate, score_event, verified_design, verified_prospective, verified_transfer
    spec=load(config)
    out=ROOT/spec["output"]
    seal=load(out/"seal.json")
    registered=load(out/"registration.json")
    expect(seal["registration"]==sha(out/"registration.json") and seal["decisions"]==sha(out/"decisions.json")
        and registered["config_sha256"]==sha(config) and registered["source_sha256"]==sha(Path(__file__)), "Rule seal mismatch")
    decisions=load(out/"decisions.json")
    panels={}
    for panel,path in spec["panels"].items():
        source=ROOT/path
        experiment=load(source)
        folder,bank=(ROOT/experiment[k] for k in ("output","bank"))
        public,_=verified_design(folder,bank,experiment,source)
        panels[panel]=(verified_prospective(folder,experiment,bank,public),experiment)
    transfer,_=verified_transfer(ROOT/spec["transfer"])
    panels["transfer"]=(transfer,panels["F"][1])
    scores={}
    for panel,(truth,experiment) in panels.items():
        cohort=[row for row in decisions if row["panel"]==panel]
        rows=[score_event(row,truth[row["event"]],experiment["risk"]["queue_limit_people"],
            experiment["loss"]["material_person_s"],experiment["loss"]["terminal_pending_s"]) for row in cohort if row["available"]]
        scores[panel]=dict(histories=len(cohort),unavailable=[r["event"] for r in cohort if not r["available"]],
            metrics=aggregate(rows) if rows else None,events=rows)
    write_once(out/"scores.json",dict(seal_sha256=sha(out/"seal.json"),panels=scores))
    print(out/"scores.json",flush=True)


if __name__ == "__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("phase",choices=("register","decide","score"))
    cli.add_argument("--config",type=Path,default=CONFIG)
    args=cli.parse_args()
    {"register":register,"decide":decide,"score":score}[args.phase](args.config)
