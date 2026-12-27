"""Offline §5.5 regressions against the scored tables and the internal cohorts."""

import csv
import json
from collections import defaultdict
from io import StringIO
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from zipfile import ZipFile

from crowd_control_agent.evaluation import paper_b_sec55_report as report55


GOALS = {("weighted", 1), ("weighted", 0.1), ("time_cap", 120), ("time_cap", 180), ("exposure_floor", 20)}
METHODS = {"A4a", "A4a-direct", "A4a-C1", "uniform", "v2.2-C1", "v2.2-C12"}
COUNTS = (
    "hit",
    "acted",
    "direct_hits",
    "cond_hits",
    "c2_hit",
    "c2_unique_hit",
    "failed",
    "contract_fail",
    "unsafe",
    "hard",
    "unresolved",
    "unknown_harm",
)


def _setting(r):
    return (r["bank"], int(r.get("pool", r.get("n"))), int(r["confirm"]), r["axis"], float(r["level"]))


def _csv(name):
    with (report55.ROOT / name).open(encoding="utf-8-sig", newline="") as stream:
        yield from csv.DictReader(stream)


class TestSection55(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = report55.build_report()
        cls.primary = cls.report["component_ablations_5d"]
        cls.main = {_setting(r): r for r in cls.primary["settings"]}
        cls.supp = {_setting(r): r for r in cls.report["supplementary_2d_ablation"]["settings"]}
        cls.kernel = cls.report["kernel_solver_efficiency"]

    def test_contract_scope_and_checks(self):
        audit = self.report["audit"]
        self.assertEqual(audit["simulation_runs"], 0)
        self.assertEqual(audit["freeze"], {"freeze_sources_verified": 8})
        counts = {
            "ablation/results.csv": 384,
            "ablation/random_seeds.csv": 240,
            "ablation/contrasts.csv": 360,
            "ablation/paired.csv": 9888,
            "ablation/folds.csv": 10300,
            report55.RESIDUALS.name: 412,
            report55.SELECTION.name: 18,
            report55.TANGO.name: 10,
            report55.STAGE2.name: 36,
        }
        self.assertEqual(audit["csv_rows_compared"], sum(counts.values()))
        self.assertEqual(audit["csv_agreement_pct"], 100)
        for name, n in counts.items():
            self.assertEqual(audit["comparisons"][name], dict(rows_checked=n, matched=n, agreement_pct=100))
        catalog = self.report["method_catalog"]
        self.assertEqual(catalog["A5o"]["display_name"], "PhysRes-Active")
        self.assertEqual(catalog["A4a"]["display_name"], "PhysRes-Active (Fixed-R)")
        self.assertEqual(catalog["B3-Mitig"]["category"], "fair_criterion_baseline")
        self.assertEqual(catalog["A5o-lin"]["category"], "ablation")
        self.assertEqual(json.loads(json.dumps(self.report, allow_nan=False)), self.report)

    def test_exact_main_and_supplementary_grids(self):
        self.assertEqual(len(self.primary["settings"]), 11)
        self.assertEqual(len(self.report["supplementary_2d_ablation"]["settings"]), 10)
        self.assertEqual(
            set(self.main),
            {("fzm_p2_dev", p, 1, *g) for p, g in product((32, 96), GOALS)}
            | {("itw21_m5_vdi", 12, 1, "weighted", 1)},
        )
        self.assertEqual(set(self.supp), {("fzm_6r5o_vdi", 12, c, *g) for c, g in product((1, 2), GOALS)})
        for row in self.main.values():
            self.assertEqual(set(row["methods"]), METHODS | {"v3-hier-C12"})
            self.assertEqual(row["states"], 240 if row["pool"] == 12 else 6 * row["pool"])
        for row in self.supp.values():
            self.assertEqual(set(row["methods"]), METHODS)
            self.assertEqual(row["states"], 360)
            self.assertNotIn("deltas", row)

    def test_each_metric_and_seed_range_against_zip(self):
        with ZipFile(report55.ROOT / report55.ABLATION) as archive:

            def table(name):
                return csv.DictReader(StringIO(archive.read(f"scored/{name}.csv").decode("utf-8-sig")))

            scores = {(_setting(r), r["method"]): r for r in table("results")}
            contrasts = {(_setting(r), r["against"]): r for r in table("contrasts")}
            seeds = defaultdict(list)
            for r in table("random_seeds"):
                seeds[_setting(r)].append(r)
        for key, row in (self.main | self.supp).items():
            for method, values in row["methods"].items():
                with self.subTest(setting=key, method=method):
                    raw = scores[key, method]
                    self.assertEqual(row["opportunities"], int(raw["possible"]))
                    self.assertEqual(row["states"], int(raw["states"]))
                    for field in COUNTS:
                        self.assertAlmostEqual(values[field], float(raw[field]))
                    self.assertAlmostEqual(values["recall_pct"], 100 * float(raw["hit_rate"]))
                    if raw["precision"]:
                        self.assertAlmostEqual(values["precision_pct"], 100 * float(raw["precision"]))
                    else:
                        self.assertIsNone(values["precision_pct"])
                    self.assertAlmostEqual(
                        values["acted"], values["hit"] + values["failed"] + values["unresolved"]
                    )
                    self.assertAlmostEqual(values["hit"], values["direct_hits"] + values["cond_hits"])
            draws, uniform = seeds[key], row["methods"]["uniform"]
            self.assertEqual(len({r["method"] for r in draws}), uniform["seed_count"])
            self.assertEqual(uniform["seed_count"], 10)
            for k in COUNTS:
                self.assertEqual(uniform[k], sum(int(x[k]) for x in draws) / 10)
            for label, func in (("min", min), ("max", max)):
                self.assertEqual(uniform[label + "_hit"], func(int(x["hit"]) for x in draws))
                self.assertAlmostEqual(
                    uniform[label + "_recall_pct"], 100 * func(float(x["hit_rate"]) for x in draws)
                )
            self.assertEqual(uniform["seeds_with_harm"], sum(int(x["unsafe"]) > 0 for x in draws))
            self.assertEqual(uniform["seeds_with_hard"], sum(int(x["hard"]) > 0 for x in draws))
            if key in self.main:
                for delta, other in (
                    ("full_minus_no_conditional", "A4a-direct"),
                    ("full_minus_strict_c1", "A4a-C1"),
                    ("full_minus_uniform", "uniform"),
                ):
                    diff = row["deltas"][delta]
                    for field in COUNTS:
                        expected = float(scores[key, "A4a"][field]) - float(scores[key, other][field])
                        self.assertAlmostEqual(diff[field], expected)
                        if "diff_" + field in contrasts[key, other]:
                            self.assertAlmostEqual(diff[field], float(contrasts[key, other]["diff_" + field]))
                    self.assertAlmostEqual(diff["recall_pp"], 100 * diff["hit"] / row["opportunities"])

    def test_replanning_is_distinct_from_conditional_hits(self):
        row = self.main["fzm_p2_dev", 96, 1, "time_cap", 120]
        full = row["methods"]["A4a"]
        self.assertEqual(
            (row["opportunities"], full["hit"], full["direct_hits"], full["cond_hits"]), (571, 403, 288, 115)
        )
        self.assertEqual((full["c2_hit"], full["c2_unique_hit"]), (55, 7))
        self.assertEqual(row["deltas"]["full_minus_no_conditional"]["hit"], 117)
        self.assertEqual(row["deltas"]["full_minus_strict_c1"]["hit"], 114)
        self.assertEqual(row["deltas"]["full_minus_uniform"]["hit"], -17.9)
        u = row["methods"]["uniform"]
        self.assertEqual(
            (u["min_hit"], u["max_hit"], u["seeds_with_harm"], u["seeds_with_hard"]), (288, 561, 9, 1)
        )
        self.assertEqual((u["failed"], u["contract_fail"]), (21.9, 20.9))

    def test_unknowns_zero_actions_and_pooled_precision(self):
        row = self.main["itw21_m5_vdi", 12, 1, "weighted", 1]
        self.assertEqual((row["opportunities"], row["unknown_opportunities"]), (15, 6))
        self.assertEqual(row["methods"]["A4a"]["cond_hits"], 5)
        self.assertIsNone(row["methods"]["A4a-direct"]["precision_pct"])
        self.assertIsNone(row["deltas"]["full_minus_no_conditional"]["precision_pp"])
        u = row["methods"]["uniform"]
        self.assertEqual((u["unknown_harm"], u["unsafe"], u["unresolved"]), (0.6, 0.1, 0.6))
        self.assertAlmostEqual(u["precision_pct"], 100 * 36 / 55)
        self.assertEqual(u["recall_pct"], 24)

    def test_equal_weight_summary_and_hard_counts(self):
        s = self.primary["summary"]
        self.assertEqual(s["settings"], 11)
        self.assertEqual(s["total_hard"], {"A4a": 0, "uniform": 12})
        self.assertEqual(s["uniform_hard_all_seeds"], 120)
        for name, wins, ties, lift in (
            ("no_conditional", 11, 0, 35.35065977535472),
            ("strict_c1", 8, 1, 10.149989529199594),
            ("uniform", 9, 0, 12.242146099862568),
        ):
            stats = s["full_minus_" + name]
            self.assertEqual((stats["wins"], stats["ties"], stats["losses"]), (wins, ties, 11 - wins - ties))
            self.assertAlmostEqual(stats["mean_recall_lift_pp"], lift)

    def test_supplementary_confirmations(self):
        single, double = [self.supp["fzm_6r5o_vdi", 12, c, "time_cap", 120] for c in (1, 2)]
        self.assertEqual((single["methods"]["A4a"]["hit"], double["methods"]["A4a"]["hit"]), (75, 70))
        self.assertEqual(double["methods"]["A4a-direct"]["hit"], 60)
        self.assertEqual(double["methods"]["A4a-C1"]["hit"], 40)
        u = double["methods"]["uniform"]
        self.assertEqual((u["hit"], u["min_hit"], u["max_hit"]), (67.9, 57, 80))

    def test_residual_partitions_and_expansion_components(self):
        hierarchy = self.report["hierarchical_uncertainty_usage"]
        self.assertEqual(hierarchy["total_decisions"], 412)
        groups = hierarchy["main_5d"] | hierarchy["supplementary_2d"]
        for key, joint, fixed, h, s in (
            ("fzm_5d", 57, 3, 0, 0),
            ("itw_5d", 26, 22, 4, 0),
            ("combined_5d", 83, 25, 4, 0),
            ("fzm_2d", 282, 8, 0, 10),
        ):
            group = groups[key]
            n = joint + fixed + h + s
            self.assertEqual(group["decisions"], n)
            self.assertEqual(group["expansion_by_component"], {"H": h, "S": s, "both": 0})
            for label, count in (
                ("joint_fit", joint),
                ("per_action_fixed_r", fixed),
                ("per_action_expanded_r", h + s),
            ):
                self.assertEqual(group[label + "_count"], count)
                self.assertAlmostEqual(group[label + "_pct"], 100 * count / n)

    def test_selection_matches_only_target_protocol_and_correct_denominators(self):
        scenes = self.kernel["stage25_n15"]
        self.assertEqual(set(scenes), {"all", "fzm", "itw"})
        for scene, n, opp in (("all", 46, 13), ("fzm", 24, 10), ("itw", 22, 3)):
            self.assertEqual((scenes[scene]["n"], scenes[scene]["opportunities"]), (n, opp))
            methods = scenes[scene]["methods"]
            self.assertEqual(
                set(methods), {"A5o", "A4a", "A4a-lin", "A4a-noLR", "A5o-lin", "B3-Mitig", "B4-Mitig"}
            )
            lin = methods["A5o-lin"]
            self.assertEqual(lin["ok"], methods["A5o"]["ok"])
            self.assertEqual(lin["harm"], 0)
            self.assertEqual(lin["source"], "paired_zero_discordance")
            self.assertIsNone(lin["mean_queries"])
            self.assertIsNone(lin["mean_solver_ms"])
        checked = 0
        for r in _csv(report55.SELECTION):
            if (r["tax"], r["mode"], r["delivery"], r["tag"]) != (
                "Tax-S",
                "M-Mitig",
                "含即时条件触发",
                "n15",
            ):
                continue
            scene = scenes[r["scene"]]
            m = scene["methods"][r["method"]]
            self.assertEqual((m["n"], m["ok"], m["harm"]), (int(r["n"]), int(r["EIR"]), int(r["HAIR"])))
            self.assertAlmostEqual(m["recall_pct"], 100 * m["ok"] / scene["opportunities"])
            for field in ("mean_solver_ms", "mean_queries"):
                self.assertEqual(m[field], float(r[field]))
            checked += 1
        self.assertEqual(checked, 18)
        self.assertAlmostEqual(scenes["all"]["methods"]["A5o"]["recall_pct"], 600 / 13)

    def test_paired_limits_and_speedups_do_not_cross_tracks_or_references(self):
        tango = self.kernel["tango"]
        self.assertEqual(set(tango["n00"]), {"A4a-lin", "A4a-noLR", "A5o"})
        self.assertEqual(set(tango["n15"]), set(tango["n00"]) | {"A5o-lin"})
        for r in _csv(report55.TANGO):
            pair = tango[r["tag"]][r["simple"]]
            self.assertEqual((pair["ref"], pair["n"]), (r["ref"], 46))
            self.assertEqual((pair["b"], pair["c"]), (int(r["b"]), int(r["c"])))
            self.assertEqual(pair["tango_lower_95"], float(r["tango_lower_95"]))
            self.assertAlmostEqual(pair["tango_lower_95_pp"], 100 * float(r["tango_lower_95"]))
            self.assertEqual(pair["mcnemar_p"], float(r["mcnemar_p"]))
            prefix = {"win_1thread_clean": "single", "vdi_16threads": "sixteen"}[r["timing_mode"]]
            self.assertEqual(pair[prefix + "_thread_median_speedup"], float(r["median_speedup"]))
            self.assertFalse(pair["non_inferior"][r["timing_mode"]])
        self.assertIsNone(tango["n15"]["A5o-lin"]["sixteen_thread_median_speedup"])
        self.assertIsNone(tango["n00"]["A5o"]["single_thread_median_speedup"])
        self.assertEqual(tango["n15"]["A5o"]["delta_ok_pp"], 0)
        self.assertAlmostEqual(tango["n00"]["A5o"]["delta_ok_pp"], 100 / 46)

    def test_stage2_internal_only_and_low_rank_harm(self):
        groups = self.kernel["stage2_5d"]
        index = {(r["bank"], r["pool"], r["confirm"]): r for r in groups}
        self.assertEqual(len(groups), 6)
        self.assertEqual(
            set(index),
            {(bank, pool, 1) for bank, pool in product(("fzm_p2_dev", "i21_p2_dev"), (32, 96))}
            | {("itw21_m5_vdi", 12, 1), ("itw21_m5_vdi", 12, 2)},
        )
        for r in groups:
            self.assertEqual(set(r["methods"]), {"A5", "A5-lin", "A5-noLR", "A4a", "A3a", "A0"})
        checked = 0
        for raw in _csv(report55.STAGE2):
            if raw["开发库"] not in {"fzm_p2_dev", "i21_p2_dev", "itw21_m5_vdi"}:
                continue
            group = index[raw["开发库"], int(raw["状态数"]), int(raw["复核次序数"])]
            if raw["方法"] in group["methods"]:
                metrics = group["methods"][raw["方法"]]
                self.assertEqual(metrics["ok"], int(raw["合格状态数"]))
                self.assertEqual(metrics["harm"], int(raw["有害状态数"]))
                self.assertEqual(metrics["mean_solver_ms"], float(raw["平均决策毫秒"]))
                checked += 1
        self.assertEqual(checked, 36)
        for pool, before, after, ok, ms in ((96, 2, 5, 432, 665.4321), (32, 3, 4, 153, 94.1444)):
            group = index["fzm_p2_dev", pool, 1]
            self.assertEqual(
                group["signed_low_rank_removal"],
                dict(harm_before=before, harm_after=after, harm_delta=after - before),
            )
            self.assertEqual(group["methods"]["A5-noLR"]["ok"], ok)
            self.assertEqual(group["methods"]["A5-noLR"]["mean_solver_ms"], ms)

    def test_stage2_filters_before_numeric_parsing_and_rejects_duplicates(self):
        # Synthetic out-of-scope identifiers must not even reach numeric parsing.
        fields = (
            "开发库",
            "状态数",
            "复核次序数",
            "轨道",
            "方法",
            "轮换数",
            "评审泄露笔数",
            "平均决策毫秒",
            "触发状态数",
            "合格状态数",
            "消除越限或无事件降本C1",
            "受控缓解C2",
            "有害状态数",
            "有害性未决状态数",
        )
        rows = [
            [bank, p, c, "A", m, 20 if p == 12 else 6, 0, 1.25, 5, 3, 2, 1, 1, 0]
            for (bank, p, c), m in product(report55.STAGE2_GROUPS, report55.STAGE2_METHODS)
        ]
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "test.csv"
            with path.open("w", encoding="utf-8", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(fields)
                writer.writerows(rows)
                writer.writerow(["outside", 32, 1, "A", "A5", "1-invalid"])
                writer.writerow(["fzm_p2_dev", 12, 1, "A", "A5", "1-invalid"])
            self.assertEqual(len(report55._stage2(path, {"comparisons": {}})), 6)
            with path.open("a", encoding="utf-8", newline="") as f:
                csv.writer(f).writerow(rows[0])
            with self.assertRaisesRegex(ValueError, "Duplicate"):
                report55._stage2(path, {"comparisons": {}})

    def test_tango_rejects_changed_or_missing_measurements(self):
        rows = list(_csv(report55.TANGO))
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "test.csv"
            for trial in (rows[:-1], [dict(rows[0], tango_lower_95="0"), *rows[1:]]):
                with path.open("w", encoding="utf-8", newline="") as f:
                    writer = csv.DictWriter(f, fieldnames=rows[0])
                    writer.writeheader()
                    writer.writerows(trial)
                scenes = report55._selection(report55.ROOT / report55.SELECTION, {"comparisons": {}})
                with self.assertRaises(ValueError):
                    report55._tango(path, scenes, {"comparisons": {}})
