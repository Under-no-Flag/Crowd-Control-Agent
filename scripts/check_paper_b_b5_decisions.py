"""Summarize paired queue-effect errors and compare finite-world decisions on sealed B5 results."""
from collections import defaultdict
from statistics import mean

from run_paper_b_b5_network import OUT, SPEC, cells, key, load, save, sha


def paired_effects(candidates):
    errors = defaultdict(list)
    for _, _, intervention, baseline in candidates:
        actual = intervention["gate"]
        previous = baseline["gate"]
        for model, prediction in actual["errors"].items():
            # peak_errors stores forecast minus native. Reverse the sign for a native residual.
            values = zip(previous["errors"][model]["peak_errors"], prediction["peak_errors"], strict=True)
            errors[model].extend(base - changed for base, changed in values)
    return {
        model: {
            "directional_comparisons": len(values),
            "mean_absolute_residual": mean(abs(value) for value in values),
            "maximum_absolute_residual": max(abs(value) for value in values),
        }
        for model, values in errors.items()
    }


def compare_decisions(candidates, panel, threshold):
    groups = defaultdict(dict)
    for history, cell, actual, baseline in candidates:
        groups[history, cell[-1]][cell[-2]] = actual["peak"], actual["J"], baseline["J"]
    records = []
    nominal = panel["worlds"][0]
    for (history, action), worlds in groups.items():
        if set(worlds) != set(panel["worlds"]):
            raise ValueError("Incomplete paired-world menu")
        excess = {world: cost - base for world, (_, cost, base) in worlds.items()}
        unpaired = max(cost for _, cost, _ in worlds.values()) - min(base for _, _, base in worlds.values())
        if max(excess.values()) > unpaired:
            raise ValueError("Invalid bound on paired cost differences")
        accepted = {
            world: peak <= threshold and excess[world] <= panel["service_band_person_s"]
            for world, (peak, _, _) in worlds.items()
        }
        records.append(dict(
            history=history, action=action, nominal_world=nominal, nominal=accepted[nominal],
            paired=all(accepted.values()),
            unpaired=(max(peak for peak, _, _ in worlds.values()) <= threshold
                      and unpaired <= panel["service_band_person_s"]),
            accepted_worlds=accepted, paired_max_cost_increase=max(excess.values()),
            unpaired_cost_increase=unpaired,
        ))
    return dict(tested=len(records), accepted={method: sum(r[method] for r in records)
                for method in ("nominal", "unpaired", "paired")},
                nominal_fails_another_world=sum(r["nominal"] and not r["paired"] for r in records),
                records=records)


def main():
    source = OUT / "results.json"
    data = load(source)["cases"]
    result = {}
    for case, baseline in (("hall", "baseline"), ("bund", "two_way")):
        panel = SPEC[case]
        candidates = [
            (cell[1], cell, data[key(cell)], data[key((*cell[:-1], baseline))])
            for cell in cells("evaluation") if cell[0] == case and cell[-1] != baseline
        ]
        limits = [panel["queue_limit"]] if case == "hall" else panel["cell_limits"]
        result[case] = dict(paired_effects=paired_effects(candidates), decisions={
            str(limit): compare_decisions(candidates, panel, limit) for limit in limits
        })
    path = OUT / "paired/check.json"
    save(path, dict(native_results=sha(source), analysis=sha(__file__), cases=result))
    print(path)


if __name__ == "__main__":
    main()
