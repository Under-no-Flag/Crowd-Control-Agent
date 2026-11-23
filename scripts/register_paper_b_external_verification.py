"""Register a controlled B16 advance booking confirmation before any prospective reference."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config/paper_b_residual_experiment.json"
SOURCE = "scheduled_booking_dispatch"
ARMS = ("timely", "late", "missing", "conflict")


def load(path):
    return json.loads(path.read_text(encoding="utf8"))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def schedule(event, packet):
    """Both endpoint bookings are assigned in advance using only the public request envelope."""
    a, b = packet["booked"]
    total, issue = packet["total"], packet["issue"]
    if packet["available_at"] > issue or min(a, b) < 0 or a + b > total:
        raise ValueError(f"Invalid public booking for {event}")
    assignments = {}
    for endpoint, rates in (("low", [a, total-a]), ("high", [total-b, b])):
        def publication(side, value, when):
            return dict(event=event, source=SOURCE, side=side, rate_per_s=value, available_at=when)
        timely = [publication(side, v, issue) for side,v in zip(("a","b"), rates, strict=True)]
        assignments[endpoint] = dict(assigned_booking=rates, arms={
            "timely": timely,
            "late": [timely[0], publication("b", rates[1], issue+1)],
            "missing": [timely[0]],
            "conflict": [*timely, publication("b", rates[1]+1, issue)],
        })
    return dict(issue=issue, total=total, booked=[a,b], assignments=assignments)


def apply_signal(decision, event, issue, total, booked, publications):
    """Issue only a frozen clause that a complete, unambiguous on-time booking verifies."""
    if decision["action"] is not None:
        return dict(action=decision["action"], reason="direct", triggered=False)
    default = "baseline"
    def fallback(reason):
        return dict(action=default, reason=reason, triggered=False)
    if decision["status"] != "conditional" or not decision["conditions"]:
        return fallback("no_condition")
    values = {"a": set(), "b": set()}
    late = set()
    for item in publications:
        if item["event"] != event or item["source"] != SOURCE or item["side"] not in values:
            continue
        side = item["side"]
        if item["available_at"] > issue:
            late.add(side)
        else:
            value = item["rate_per_s"]
            if type(value) is not int or value < 0:
                return fallback("invalid")
            values[side].add(value)
    if any(len(v) > 1 for v in values.values()):
        return fallback("conflict")
    missing = {side for side,v in values.items() if not v}
    if missing:
        return fallback("late" if missing <= late else "missing")
    rates = [next(iter(values[side])) for side in ("a", "b")]
    if sum(rates) != total or any(x < y for x, y in zip(rates, booked, strict=True)):
        return fallback("conflict")
    matching = {c["action"] for c in decision["conditions"] if c["exact_confirmed_rates_per_s"] == rates}
    if len(matching) == 0:
        return fallback("no_matching_clause")
    if len(matching) > 1:
        return fallback("action_tie")
    return dict(action=matching.pop(), reason="verified", triggered=True)


def register(config):
    spec = load(config)
    out = ROOT / spec["output"]
    packets = load(out/"public.json")
    if set(packets) != {f"F{i:02}" for i in range(1,7)}:
        raise ValueError("All six public packets required")
    registration = dict(version=1, producer=SOURCE, source_sha256=sha(Path(__file__)),
        public_sha256=sha(out/"public.json"), design_sha256=sha(out/"design_seal.json"),
        policy="Frozen conditional actions only. Direct actions persist. Ambiguous or absent confirmation executes baseline.",
        estimand="Within each arm and method-budget, equal histories, two equal booked endpoints per history; arms are matched signal deliveries on the same futures.",
        endpoints="Assigned from published minima and total before the reference. Each endpoint dispatches the scheduled booked allocation. Latent dwell is never transmitted.",
        outcomes="Conditional history count; triggers per all endpoints and per conditional endpoint; reference-inadmissible recommendations per trigger (queue or material harm); fallback violation, material service harm and mean delta vs baseline. Undefined denominators are null.",
        arms=list(ARMS), schedules={event:schedule(event,p) for event,p in sorted(packets.items())})
    path = out/"external_verification_registration.json"
    if path.exists():
        previous = load(path)
        previous.pop("registration_timing")
        if previous != registration:
            raise ValueError("Registered delivery design changed")
    else:
        if (out/"reference.json").exists():
            raise ValueError("Prospective reference already published")
        registration["registration_timing"] = dict(decision_already_sealed=(out/"decision_seal.json").exists(),
            native_reference_directory_exists=(Path(spec["native_root"])/"reference").exists(),
            published_reference_exists=False)
        with path.open("x", encoding="utf8") as handle:
            json.dump(registration, handle, ensure_ascii=False, indent=2, allow_nan=False)
    print(path, sha(path))
    return path


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--config", type=Path, default=CONFIG)
    register(cli.parse_args().config)
