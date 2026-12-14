"""Replay pre-crossing projects only with the exact compatible router and gate code."""
from ...provenance import digest, read


def previous_waterfront(plan, out, phase, bind):
    keys = {
        "src/crowd_control_agent/experiments/waterfront/runner.py": (
            "80dd425842086c30ce40f499427cf72f6b28471b15a6f01b2e31c9e46cf64e85",
            "26537699e5155840d440f57b0efd253a45ead50bbbcc172cbd78e971037dd3da"),
        "src/crowd_control_agent/simulation/waterfront/rules.py": (
            "719ca81b8b33f6bfd462adf2b5498aef8ff8bdeca69cdfe385ffdbc74b76c653",
            "d24c171f0372164a3f4459ae74a90ede4d479fe6abb35f50169313b2f43f6a1d")
    }
    if any(plan["sources"].get(k) != old for k, (old, _) in keys.items()):
        return plan
    prior = dict(plan, sources={**plan["sources"], **{k:v for k, (_,v) in keys.items()}})
    bound = bind(prior, out, phase)
    return bound if digest(bound) == digest(read(out/"probe_plan.json")) else plan


def previous_crossing(plan, out):
    """Accept an existing R3/R3b plan only if every generated job still matches."""
    key = "src/crowd_control_agent/experiments/waterfront/crossing.py"
    # 4d1cf3e changed only Wine slot scheduling. Keep the exact archived
    # plan comparison below, including job digests and all other sources.
    compatible = {
        "aadaf63916cde6fe6ab4c65175ba7d3a7d6f32e15d58a6e0fbb9dd8ccf43d33e",
        "a3990d1f204e1697bd1f491fe04d0c63c74c8c262a950b17134014b1258d60d4",
    }
    if "waves" in plan["preset"] or plan["sources"].get(key) not in compatible:
        return plan
    old = "80cd57a89323bbaa2ffffcb22665d40558ff30643838c861f96063905f6c97d1"
    prior = dict(plan, sources={**plan["sources"], key: old})
    return prior if digest(prior) == digest(read(out/"probe_plan.json")) else plan
