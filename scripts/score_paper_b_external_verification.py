"""Freeze the B16 signal-arm executions, then audit against independent prospective futures."""
import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

import register_paper_b_external_verification as protocol


def expect(value, message):
    if not value:
        raise ValueError(message)


def write_once(path, value):
    if path.exists():
        expect(protocol.load(path) == value, f"Previously frozen file differs: {path}")
    else:
        with path.open("x", encoding="utf8") as f:
            json.dump(value, f, indent=2, allow_nan=False)


def freeze(config):
    spec = protocol.load(config)
    out = protocol.ROOT / spec["output"]
    registration_path = out/"external_verification_registration.json"
    registration = protocol.load(registration_path)
    seal = protocol.load(out/"decision_seal.json")
    expect(registration["source_sha256"] == protocol.sha(Path(protocol.__file__)), "B16 source changed")
    expect(registration["public_sha256"] == seal["public"] == protocol.sha(out/"public.json"), "Public packet changed")
    expect(registration["design_sha256"] == seal["design"] == protocol.sha(out/"design_seal.json"), "Design changed")
    expect(protocol.sha(out/"decisions.json") == seal["decisions"], "Decisions changed")
    cases = []
    for row in protocol.load(out/"decisions.json"):
        if row["panel"] != "prospective":
            continue
        event = row["event"]
        plan = registration["schedules"][event]
        decision = row["decision"]
        conditional = decision["status"] == "conditional" and bool(decision["conditions"]) and decision["action"] is None
        for endpoint, assignment in plan["assignments"].items():
            for arm, publications in assignment["arms"].items():
                issued = protocol.apply_signal(decision, event, plan["issue"], plan["total"], plan["booked"], publications)
                cases.append(dict(event=event, method=row["method"], budget_name=row["budget_name"], endpoint=endpoint,
                    arm=arm, conditional=conditional, signed_status=decision["status"], **issued))
    expected = {(m,b["name"],e,ep,a) for m in spec["methods"] for b in spec["budgets"]
                for e in registration["schedules"] for ep in ("low","high") for a in protocol.ARMS}
    keys = {(c["method"],c["budget_name"],c["event"],c["endpoint"],c["arm"]) for c in cases}
    expect(len(cases) == len(keys) and keys == expected, "Incomplete matched execution design")
    path = out/"external_verification_executions.json"
    receipt = out/"external_verification_seal.json"
    if not receipt.exists():
        expect(not (out/"reference.json").exists(), "Prospective reference published before executions sealed")
    write_once(path,cases)
    result = dict(registration=protocol.sha(registration_path), source=protocol.sha(Path(__file__)),
        main_decision_seal=protocol.sha(out/"decision_seal.json"), executions=protocol.sha(path))
    write_once(receipt,result)
    print(receipt,protocol.sha(receipt),flush=True)
    return cases


def ratio(num, denom):
    return num/denom if denom else None


def summarize(cases):
    conditional = [c for c in cases if c["conditional"]]
    triggers = [c for c in cases if c["triggered"]]
    fallback = [c for c in conditional if not c["triggered"]]
    all_defaults = [c for c in cases if c["reason"] not in ("verified","direct")]
    def consequences(rows):
        return dict(n=len(rows), violation_rate=ratio(sum(r["violation"] for r in rows),len(rows)),
            service_harm_rate=ratio(sum(r["service_harm"] for r in rows),len(rows)),
            harmful_rate=ratio(sum(r["harmful"] for r in rows),len(rows)),
            mean_delta_J=mean(r["delta_J"] for r in rows) if rows else None)
    return dict(histories=len({c["event"] for c in cases}), endpoints=len(cases),
        conditional_histories=len({c["event"] for c in conditional}), conditional_endpoints=len(conditional),
        triggers=len(triggers), fraction_endpoints_triggered=ratio(len(triggers),len(cases)),
        trigger_rate_given_conditional=ratio(len(triggers),len(conditional)),
        erroneous_triggers=sum(c["harmful"] for c in triggers),
        erroneous_rate_given_trigger=ratio(sum(c["harmful"] for c in triggers),len(triggers)),
        reasons=dict(Counter(c["reason"] for c in cases)), conditional_default=consequences(fallback),
        all_default=consequences(all_defaults), all_tasks=consequences(cases))


def score(config):
    cases = freeze(config)
    # Independent data are first accessed after the execution receipt exists.
    from score_paper_b_residual_validation import verified_design, verified_prospective
    spec = protocol.load(config)
    out,bank = (protocol.ROOT/spec[k] for k in ("output","bank"))
    packets,_ = verified_design(out,bank,spec,config)
    truth = verified_prospective(out,spec,bank,packets)
    terminal = spec["loss"]["terminal_pending_s"]
    groups = defaultdict(list)
    for c in cases:
        actions = truth[c["event"]][c["endpoint"]]
        actual,baseline = actions[c["action"]],actions["baseline"]
        delta = actual["J"]-baseline["J"] + terminal*(actual["pending_at_end"]-baseline["pending_at_end"])
        violation = max(actual["peaks"]) > spec["risk"]["queue_limit_people"]
        service_harm = delta > spec["loss"]["material_person_s"]
        groups[c["method"],c["budget_name"],c["arm"]].append(
            dict(**c,delta_J=delta,violation=violation,service_harm=service_harm,harmful=violation or service_harm))
    data = dict(execution_seal=protocol.sha(out/"external_verification_seal.json"),
        reference_sha256=protocol.sha(out/"reference.json"),
        groups=[dict(method=m,budget_name=b,arm=a,**summarize(rows)) for (m,b,a),rows in groups.items()],
        cases=[row for rows in groups.values() for row in rows])
    write_once(out/"external_verification_scores.json",data)
    print(out/"external_verification_scores.json",flush=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("phase",choices=("freeze","score"))
    cli.add_argument("--config",type=Path,default=protocol.CONFIG)
    args = cli.parse_args()
    (freeze if args.phase == "freeze" else score)(args.config)
