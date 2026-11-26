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
    after = generate(config, arrival, config.get("new_visitor_dwell", "short"), order)
    before = [replace(r, dwell=residual[i].dwell) if r.initial else r
              for i, r in enumerate(warm) if r.at < cut]
    return before + [r for r in after if r.at >= cut]


def platform_stock(config, second, history_seed):
    """Unobserved passengers physically alighting during the final warm-up seconds."""
    import random
    stock = config.get("platform_stock", 0)
    offset = second - (config["cutoff_s"] - 2)
    if not stock or not 0 <= offset < 2:
        return []
    rng = random.Random(history_seed * 2 + offset)
    requests = []
    for i in range(offset, stock, 2):
        north = i % 2 == 0
        car = config["car_centres_x_m"][(i // 2) % len(config["car_centres_x_m"])]
        side = int(rng.random() >= 0.5)
        requests.append(("NorthPlatform" if north else "SouthPlatform",
                         car + rng.uniform(-2, 2), 0, (1 if north else -1) * rng.uniform(13.25, 14.22), side))
    return requests
