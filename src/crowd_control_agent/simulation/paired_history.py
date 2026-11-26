"""Split demand randomness at issue time while preserving native geometry and operations."""
from dataclasses import replace


def street_schedule(generate, config, scene, arrival, order, history):
    cut = config["opening_s"]
    before = generate(config, scene, "steady", history)
    after = generate(config, scene, arrival, order)
    return [r for r in before if r.at < cut] + [r for r in after if r.at >= cut]


def gorge_schedule(generate, config, arrival, dwell, order, history):
    """Only visitors already viewing at the cutoff change residual dwell.

    Warm-up arrivals and all later visitors keep their normal viewing durations.
    """
    cut = config["cutoff_s"]
    warm = generate(config, "even", "short", history)
    residual = generate(config, "even", dwell, order)
    after = generate(config, arrival, "short", order)
    before = [replace(r, dwell=residual[i].dwell) if r.initial else r
              for i, r in enumerate(warm) if r.at < cut]
    return before + [r for r in after if r.at >= cut]
