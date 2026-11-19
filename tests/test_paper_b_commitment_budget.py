import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from decide_paper_b_advance_commitments import select


def test_all_samplers_buy_same_start_and_agree_with_exhaustive_regret():
    actions = ["baseline", "allocate_a", "allocate_b"]
    worlds = [8, 9, 10]
    for method in ["boundary", "stratified", "random"]:
        calls = []
        def read(w, action):
            calls.append((w, action))
            idx = actions.index(action)
            return {"g": [-1, 1 if idx == 2 else -1], "J": [20, 5, 0][idx], "elapsed": 1.5}
        decision = select(method, worlds, actions, read, 9, [8, 2], 3)
        assert decision["action"] == "allocate_a"
        assert calls[:5] == [(8, "baseline"), (9, "baseline"), (10, "baseline"),
                             (9, "allocate_a"), (9, "allocate_b")]
        assert calls == decision["queries"] and len(set(calls)) == len(calls) <= 9
        assert decision["cost_s"] == 1.5 * len(calls)


def test_no_paid_queries_for_rule_and_insufficient_mean_budget():
    def no_access(*args):
        raise AssertionError("Policy read an unpurchased cell")
    args = ([2, 3, 4], ["baseline", "allocate_a", "allocate_b"], no_access, 7, [2, 8], 0)
    assert select("rule", *args)["action"] == "allocate_b"
    assert select("mean", *args)["state"] == "undecided"
