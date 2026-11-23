"""Compare signed decisions at the observed coverage and verify whole-run populations across the three presets."""
import argparse
import sqlite3
from pathlib import Path
from statistics import mean

from experiment_paper_b_baselines import load
from paper_b_pilot import ROOT, dump, sha
from score_paper_b_residual_validation import verify_files


def same_coverage(rows, budget):
    methods = {}
    for method in ("residual", "uniform"):
        methods[method] = {r["event"]:r for r in rows if r["method"]==method and r["budget_name"]==budget}
    ours, standard = methods["residual"], methods["uniform"]
    if not ours or set(ours)!=set(standard):
        raise ValueError("Different task panels")
    cohort = {m:{e for e,r in events.items() if r["direct_new"]} for m,events in methods.items()}
    def harm(events, selected):
        return mean(mean(float(v["harmful"]) for v in events[e]["outcomes"].values()) for e in selected)
    rates = {m:harm(methods[m],selected) if selected else None for m,selected in cohort.items()}
    matched = len(cohort["residual"]) == len(cohort["uniform"])
    return dict(events=len(ours), new_recommendations={m:len(s) for m,s in cohort.items()},
        equal_coverage=matched, same_recommended_histories=cohort["residual"]==cohort["uniform"],
        harm=rates, harm_difference=(rates["residual"]-rates["uniform"]
            if matched and rates["residual"] is not None else None),
        differing_issued_actions=sum(r["issued"]!=standard[e]["issued"] for e,r in ours.items()))


def run(configs, output):
    document = {}
    for panel, path in configs.items():
        spec = load(path)
        folder = ROOT/spec["output"]
        verification = load(folder/"score_audit.json")
        verify_files(folder, verification["outputs"])
        rows=load(folder/"scored_events.json")
        panel_rows=[r for r in rows if r["panel"]=="prospective"]
        native = Path(spec["native_root"])/"reference"
        minima, frame_counts, ledger_minima = [], [], []
        signed=load(folder/"reference.json")
        for event in spec["prospective"]:
            for world,actions in signed[event["id"]].items():
                for action,cell in actions.items():
                    db=native/event["id"]/world/action/"result.mmdb"
                    if sha(db)!=cell["database_sha256"]:
                        raise ValueError(f"Native reference changed: {db}")
                    with sqlite3.connect(db.resolve().as_uri()+"?mode=ro",uri=True) as connection:
                        count,lowest=connection.execute("SELECT COUNT(*), MIN(PopulationCount) FROM Population").fetchone()
                    frame_counts.append(count)
                    minima.append(lowest)
                    ledger_minima.append(cell["minimum_population"])
        expected=load(ROOT/spec["bank"]/"design.json")["physical_config"]
        if min(min(minima),min(ledger_minima))<=5000 or any(n!=expected["cutoff_s"]+expected["evaluation_s"] for n in frame_counts):
            raise ValueError("Whole-run population or time coverage failed")
        result=dict(source=sha(folder/"score_audit.json"),reference_branches=len(minima),
            min_database_population=min(minima),min_ledger_population=min(ledger_minima),
            min_native_population=min(min(minima),min(ledger_minima)),frames_per_branch=min(frame_counts),
            matched_coverage={b["name"]:same_coverage(panel_rows,b["name"]) for b in spec["budgets"]})
        document[panel]=result
        if panel=="F":
            transfer=[r for r in rows if r["panel"]=="transfer"]
            document["T10"]={b["name"]:same_coverage(transfer,b["name"]) for b in spec["budgets"]}
    dump(output,document)
    return document


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,default=ROOT/"artifacts/paper_b_baselines/residual_validation_20261123_v1/panel_audit.json")
    args=parser.parse_args()
    configs={k:ROOT/"config"/f"paper_b_residual_{v}.json" for k,v in
             (("F","experiment"),("G","matched_load"),("P","known_direction"))}
    print(run(configs,args.output))
