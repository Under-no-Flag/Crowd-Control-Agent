"""Plot the 45-second control switch using the verified B5 replicate."""
import csv
import sys

import matplotlib.pyplot as plt
import numpy as np

from predict_paper_b_b5_network import read_events
from run_paper_b_b5_conservation_retest import DEFAULT, Experiment
from run_paper_b_b5_network import ROOT, cells, key, load, locations, sha

sys.path.insert(0, str(ROOT/"Writing/figures"))
from experiment_style import INK, LINE, apply_style, figure_size


def meter_series(tasks, experiment, results):
    length = experiment.spec["bund"]["control_s"]
    totals = np.zeros((3, length+1), dtype=int)
    for cell in tasks:
        folder, branch = locations(cell, experiment)
        cfg = load(folder/"effective_config.json")
        cut, study = cfg["cutoff_s"], cfg["study_channel"]
        receipt = load(experiment.output/"receipts/evaluation"/(key(cell)+".json"))
        for name in ("b5_events.csv", "b5_crossings.csv"):
            if sha(branch/name) != receipt["outputs"][name]:
                raise ValueError("Plot input differs from the audited branch")
        permits = {aid:(t,target,side) for t,aid,kind,side,_,target in read_events(branch) if kind=="admit"}
        for t,ch,_ in permits.values():
            if cut <= t < cut+length and ch == study:
                totals[0,t-cut+1] += 1
        per_branch = 0
        with (branch/"b5_crossings.csv").open(newline="") as stream:
            for r in csv.DictReader(stream):
                t = int(r["second"])
                if not (cut < t <= cut+length and r["target"] == str(study) and r["origin"] in ("lower","upper")):
                    continue
                per_branch += 1
                totals[1,t-cut] += 1
                permit = permits.get(int(r["agent"]))
                if permit and permit[0] < cut and permit[1:] == (study, int(r["origin"]=="upper")):
                    totals[2,t-cut] += 1
        if per_branch != results["cases"][key(cell)]["sections"]["study_entries"]:
            raise ValueError("Plotted physical entries differ from independent native count")
    return np.cumsum(totals,axis=1)


def main():
    exp = Experiment.from_preset(DEFAULT)
    data = load(exp.output/"results.json")
    if sha(exp.output/"evaluation_seal.json") != data["evaluation_seal"]:
        raise ValueError("Unverified results")
    tasks = [c for c in cells("evaluation",exp) if c[0]=="bund"]
    branches = [data["cases"][key(c)]["conservation"] for c in tasks if c[-1] in ("up_only","down_only","closed")]
    actual = np.mean([r["actual_walking"] for r in branches], axis=0)
    estimate = np.mean([r["forecasts"]["revised"]["walking"] for r in branches],axis=0)
    curves = meter_series([c for c in tasks if c[-1]=="metered"], exp, data)
    switch = exp.spec["bund"]["control_s"]
    blue, ochre, teal = "#26516a", "#966337", "#26716d"
    apply_style()
    plt.rcParams["svg.hashsalt"] = "b5-45-second-control"
    fig, (a,b) = plt.subplots(1,2,figsize=figure_size("full",height_mm=75))
    fig.subplots_adjust(left=.086, right=.986, bottom=.18, top=.86, wspace=.32)
    t = np.arange(len(actual)+1)
    a.axvspan(0,switch,color=INK["band"],lw=0)
    a.axvline(switch,color=INK["axis"],ls=":",lw=LINE["axis"])
    a.plot(t,np.r_[0,actual],color=blue,label="Native walking census")
    a.plot(t,np.r_[0,estimate],color=ochre,ls="--",label="Delayed B5 forecast")
    a.set(xlim=(0,len(actual)),ylim=(0,None),xlabel="Time since control began (s)",ylabel="Walkers per branch")
    a.set_xticks([0,switch,100,150,len(actual)])
    a.set_title("(a) Detours during control and recovery")
    a.legend(loc="upper right")
    for series,label,col,style in zip(curves,("Permits issued","Physical entries","Entries with a pre-control permit"),
                                       (ochre,blue,teal),("--","-","-."),strict=True):
        b.step(np.arange(switch+1),series,where="post",label=label,color=col,ls=style)
    b.set(xlim=(0,switch),ylim=(0,None),xlabel="Time since metering began (s)",ylabel="Cumulative people across branches")
    b.set_xticks([0,15,30,switch])
    b.set_title("(b) Metering at channel 7")
    b.legend(loc="upper left")
    destination = ROOT/"doc/record/assets/2026-11-25_B5绕行恢复与限流断面"
    destination.parent.mkdir(parents=True,exist_ok=True)
    fig.savefig(destination.with_suffix(".png"), dpi=600)
    svg = destination.with_suffix(".svg")
    fig.savefig(svg, metadata={"Date": None})
    svg.write_bytes(b"\n".join(line.rstrip(b" \t\r") for line in svg.read_bytes().split(b"\n")))
    plt.close(fig)


if __name__ == "__main__":
    main()
