"""PhysRes-Active V5 and its closed-loop, no-dead-arm ablation for Track A."""

from collections import Counter
from dataclasses import KW_ONLY, dataclass, replace
from types import MappingProxyType

from ....evaluation.open_scene_metrics_v3 import Rule
from . import v5_gate
from .contracts import BenchmarkTask, MethodDecision, SceneAdapter, finite
from .interfaces import PricedLedger

METHOD_ID = "ours_physres_active_v5"
ACTIVE = ("V5", "V5a")
BUDGETS = (12, 16, 24, 32, 48, 64, 96)
_POLICIES = MappingProxyType({name: v5_gate.VARIANTS[name] for name in ACTIVE})


@dataclass(frozen=True)
class PhysResActiveV5:
    """Use the scene's public soft channels, decision rule and calibration radius."""

    variant: str = "V5"
    _: KW_ONLY
    soft: tuple[str, ...]
    rule: Rule
    calibrated: float
    focus_after: tuple[int, int] = (6, 3)
    focus_share: tuple[float, float] = (0.5, 1 / 3)

    def __post_init__(self):
        if self.variant not in ACTIVE:
            raise ValueError(f"Unknown PhysRes-Active V5 variant: {self.variant!r}")
        if not finite(self.calibrated) or not 0 < self.calibrated <= 4:
            raise ValueError("Expected a scene calibration radius in (0, 4]")
        if not isinstance(self.rule, Rule) or self.rule.rescue is None:
            raise ValueError("V5 requires a finite rescue threshold")
        if (
            isinstance(self.soft, str)
            or not self.soft
            or not all(isinstance(metric, str) and metric for metric in self.soft)
        ):
            raise ValueError("Expected scene soft metric names")
        if (
            len(self.focus_after) != 2
            or len(self.focus_share) != 2
            or any(type(n) is not int or n < 0 for n in self.focus_after)
            or any(not finite(x) or not 0 <= x <= 1 for x in self.focus_share)
        ):
            raise ValueError("Invalid focus settings")
        # Freeze sequences supplied by JSON configuration as well.
        for name in ("soft", "focus_after", "focus_share"):
            object.__setattr__(self, name, tuple(getattr(self, name)))

    def __call__(
        self, task: BenchmarkTask, adapter: SceneAdapter, ledger: PricedLedger
    ) -> MethodDecision:
        seeds = task.search_seeds[:3]
        if type(task.budget) is not int or task.budget not in BUDGETS or not task.pool:
            raise ValueError("Expected a registered V5 budget and a nonempty pool")
        if len(set(seeds)) != 3 or set(seeds).intersection(task.certification_seeds):
            raise ValueError(
                "V5 requires three distinct seeds disjoint from certification"
            )
        if ledger.queries_used or ledger.remaining != task.budget:
            raise ValueError("V5 requires a fresh ledger with the task budget")

        policy = _POLICIES[self.variant]
        public = replace(
            task,
            search_seeds=seeds,
            certification_seeds=(),
            tau_cond=min(1.0, policy.min_box_support / len(task.pool)),
        )
        settings = dict(
            soft=self.soft,
            rule=self.rule,
            calibrated=self.calibrated,
            focus_after=self.focus_after,
            focus_share=self.focus_share,
        )
        diag = {"attempts": []}
        result = v5_gate.decide(public, adapter, ledger, settings, policy, diag)

        # Count newly purchased keys, including shared-cache hits, exactly once.
        paid = [r.key for r in ledger.call_log if r.charged]
        if (
            len(paid) != ledger.queries_used
            or len(paid) > task.budget
            or any(seed not in seeds for _, _, seed in paid)
        ):
            raise ValueError("V5 budget or seed stream violation")
        search = Counter(a for _, a, seed in paid if seed == seeds[0])
        attempts = diag["attempts"]
        # A failed upgrade leaves the most recently confirmed incumbent in place.
        winner = next((a for a in reversed(attempts) if a["status"] == "pass"), None)
        diag.update(
            variant=self.variant,
            radius=self.calibrated,
            tau_cond=public.tau_cond,
            search_seeds=seeds[:1],
            confirmation_seeds=seeds[1:],
            search_by_action=dict(search),
            search_queries=search.total(),
            confirmation_queries=len(paid) - search.total(),
            queries_used=len(paid),
            status="pass" if winner else "reject" if attempts else "no_candidate",
            grade=winner["grade"] if winner else None,
        )
        # The shared Step 0 delivery routine stamps its V4 reference ID.
        return replace(result, method_id=METHOD_ID, diagnostics=diag)
