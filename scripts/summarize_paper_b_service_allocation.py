"""Independently check completed native results and export a compact decision table."""
import argparse
import csv
import gzip
import json
import sqlite3
from pathlib import Path


def summarize(exp):
    cfg = json.loads((exp/"effective_config.json").read_text())
    rows = json.loads((exp/"summary.json").read_text())
    verification = json.loads((exp/"replay_verification.json").read_text())
    assert verification["success"] and len(verification["branches"]) == len(rows)
    with gzip.open(exp/"public_positions.csv.gz", "rt") as stream:
        assert sum(1 for _ in csv.DictReader(stream)) == rows[0]["public_rows"]
    table = []
    for row in rows:
        directory = (exp/row["replay"]).parent
        with (directory/"frames.csv").open() as stream:
            frames = [{k:int(v) for k, v in record.items()} for record in csv.DictReader(stream)]
        with sqlite3.connect((directory/"result.mmdb").as_uri()+"?mode=ro", uri=True) as conn:
            end_counts = dict(conn.execute(
                "SELECT o.ObjectName, COUNT(*) FROM AgentEndpoints e "
                "JOIN ObjectDB o ON o.GlobalID=e.EndActorID GROUP BY o.ObjectName"))
            native_state = dict(conn.execute("SELECT EndState,COUNT(*) FROM AgentInfo GROUP BY EndState"))
            population = dict(conn.execute("SELECT FrameNumber, PopulationCount FROM Population"))
        assert [end_counts.get(s, 0) for s in ("A", "B")] == row["completions"]
        assert native_state == {0:frames[-1]["active"], 1:sum(row["completions"])}
        assert len(population) == row["final_second"] and min(population.values()) > cfg["minimum_active_exclusive"]
        # DB frame t includes births requested at t; the controller record at t precedes those requests.
        for record in frames[:-1]:
            t = record["second"]
            incoming = 2*cfg["external_people_per_direction_per_s"] if (
                cfg["cutoff_s"] <= t < cfg["cutoff_s"]+cfg["external_arrival_window_s"]) else 0
            assert population[t] == record["active"]+incoming
        data = {k:row[k] for k in ["world", "measure", "min_active", "peak_queue", "overflow_seconds",
                                    "exposure_person_s", "last_queue", "peak_reception_cell"]}
        data.update(db_minimum=min(population.values()), exits_a=end_counts.get("A", 0),
                    exits_b=end_counts.get("B", 0))
        if cfg.get("service_location") == "receiver":
            data.update(peak_one_strip=row["peak_any_strip"], queued_outside_peak=row["queued_outside_peak"],
                        physical_queue_peak_lower_bound=max(
                            max(r["q_a"], r["q_b"])-r["queued_outside_strip"] for r in frames))
        table.append(data)
    with (exp/"checked_decisions.csv").open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(table[0]))
        writer.writeheader()
        writer.writerows(table)
    return table


def plot_receiver(exp, target):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.family": "Microsoft YaHei", "axes.unicode_minus": False})
    cfg = json.loads((exp/"effective_config.json").read_text())
    fig, axes = plt.subplots(2, 2, figsize=(10.5, 6.3), sharex=True, sharey="row", layout="constrained")
    styles = [("support_a", "定向增援 A", "#1869a4", "-"), ("support_b", "定向增援 B", "#aa5624", "-"),
              ("support_both", "均分增援", "#66528f", "--"), ("queue_feedback", "按已观测队长分配", "#16816e", ":")]
    maxima = [0, 0]
    for col, (world, title) in enumerate([("prefer_a", "目的地偏 A"), ("prefer_b", "目的地偏 B")]):
        axes[0, col].set_title(title)
        for measure, label, color, style in styles:
            with (exp/world/measure/"frames.csv").open() as stream:
                rows = list(csv.DictReader(stream))
            t = [int(r["second"])-cfg["cutoff_s"] for r in rows]
            for i, fields in enumerate([("q_a", "q_b"), ("strip_a", "strip_b")]):
                values = [max(int(r[key]) for key in fields) for r in rows]
                maxima[i] = max(maxima[i], max(values))
                axes[i, col].plot(t, values, label=label, color=color, ls=style, lw=1.8)
        limit = cfg["queue_limit_per_direction_people"]
        axes[0, col].axhline(limit, color="#333333", ls="--", lw=.9)
        axes[0, col].text(1, limit+5, "研究上限 %d 人" % limit, fontsize=9)
        axes[1, col].set_xlabel("干预后时间（秒）")
        for ax in axes[:, col]:
            ax.grid(axis="y", alpha=.15)
            ax.spines[["right", "top"]].set_visible(False)
    for i, label in enumerate(["两侧中较大的待服务人数", "两侧中较大的实测区内人数"]):
        axes[i, 0].set_ylabel(label)
        axes[i, 0].set_ylim(0, maxima[i]*1.08)
    axes[0, 0].set_xlim(0, cfg["evaluation_s"])
    fig.legend(*axes[0, 0].get_legend_handles_labels(), loc="outside lower center", ncol=4, frameon=False)
    fig.suptitle("6600 人接收区实验 · 相同历史下的措施比较", fontsize=16)
    fig.savefig(target, dpi=155, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("experiment", type=Path, nargs="+")
    parser.add_argument("--receiver-plot", type=Path)
    args = parser.parse_args()
    if args.receiver_plot and len(args.experiment) != 1:
        parser.error("--receiver-plot requires one physical receiver experiment")
    for directory in args.experiment:
        print(directory, len(summarize(directory.resolve())), "verified branches")
    if args.receiver_plot:
        plot_receiver(args.experiment[0], args.receiver_plot)
