"""Method dispatch is independent of the scene registry and the outcome source."""

from collections.abc import Callable
from dataclasses import dataclass, replace
from time import perf_counter

from .adaptive import B6PureCboSk, B7CocbaCrn
from .comparisons import b2_macro_rmpc, b3_map_crn, b4_cvar_saa
from .contracts import MethodDecision, SceneAdapterRegistry
from .decision import status_quo
from .deep_ens import B5PretrainedDeepEns
from .feedback import B1SmoothedFeedback
from .physres_active import METHOD_ID as PHYSRES_ACTIVE_ID, PhysResActive
from .query_ledger import PricedQueryLedger
from .physres_v22 import METHOD_ID as V22_ID, PhysResActiveV22


def _fixed(method):
    def build():
        return method
    return build


@dataclass(frozen=True)
class _Entry:
    factory: Callable[..., Callable[..., MethodDecision]]
    online: bool


class MethodRegistry:
    """Factories take method settings; each run receives a fresh priced ledger."""

    def __init__(self):
        self._entries = {}

    def register(self, method_id, factory, *, online):
        if not isinstance(method_id, str) or not method_id or not callable(factory) or type(online) is not bool:
            raise ValueError("Invalid method registration")
        if method_id in self._entries:
            raise ValueError(f"Duplicate method ID: {method_id}")
        self._entries[method_id] = _Entry(factory, online)

    @property
    def method_ids(self):
        return tuple(self._entries)

    def build_method(self, method_id, **settings):
        return self._entries[method_id].factory(**settings)

    def run_method(self, method_id, task, adapter, backend=None, *, shared_cache=None, **settings):
        """Accept either a registered scene collection or a matching direct adapter."""
        scenes = adapter if isinstance(adapter, SceneAdapterRegistry) else SceneAdapterRegistry((adapter,))
        selected_adapter = scenes.for_task(task)
        method = self.build_method(method_id, **settings)
        ledger = None
        if self._entries[method_id].online:
            if backend is None and task.budget and task.search_seeds:
                raise ValueError(f"{method_id} requires an online outcome backend")
            ledger = PricedQueryLedger(task, backend, shared_cache=shared_cache)
        t0 = perf_counter()
        result = method(task, selected_adapter, ledger)
        elapsed = perf_counter() - t0
        if (not isinstance(result, MethodDecision) or result.method_id != method_id or not result.ranked
                or result.action not in task.actions
                or result.queries_used != (ledger.queries_used if ledger is not None else 0)
                or result.first_counterexample != (ledger.first_counterexample if ledger is not None else None)):
            raise ValueError("Method returned a decision inconsistent with the registered task or ledger")
        return replace(result, wall_s=elapsed)


def builtin_method_registry(*, include_v22=False, include_v3=False, include_v4=False,
                            include_v5=False, include_v5_1=False):
    registry = MethodRegistry()
    registry.register("status_quo", _fixed(status_quo), online=False)
    registry.register("b1_smoothed_feedback", B1SmoothedFeedback, online=False)
    registry.register("b2_macro_rmpc", _fixed(b2_macro_rmpc), online=False)
    registry.register("b3_map_crn", _fixed(b3_map_crn), online=True)
    registry.register("b4_cvar_saa", _fixed(b4_cvar_saa), online=True)
    registry.register("b5_pretrained_deep_ens", B5PretrainedDeepEns, online=True)
    registry.register("b6_pure_cbo_sk", B6PureCboSk, online=True)
    registry.register("b7_cocba_crn", B7CocbaCrn, online=True)
    registry.register(PHYSRES_ACTIVE_ID, PhysResActive, online=True)
    if include_v22:
        registry.register(V22_ID, PhysResActiveV22, online=True)
    if include_v3:
        def build_v3(**settings):
            from .physres_v3 import PhysResActiveV3
            return PhysResActiveV3(**settings)
        registry.register("ours_physres_active_v3", build_v3, online=True)
    if include_v4:
        from .comparisons import B3MapCrnMitig, B4CvarSaaMitig
        for method in (B3MapCrnMitig, B4CvarSaaMitig):
            registry.register(method.method_id, method, online=True)
        from .physres_v4 import METHOD_ID as V4_ID, PhysResActiveV4
        registry.register(V4_ID, PhysResActiveV4, online=True)
    if include_v5:
        from .physres_v5 import METHOD_ID as V5_ID, PhysResActiveV5
        registry.register(V5_ID, PhysResActiveV5, online=True)
    if include_v5_1:
        from .physres_v5_1 import METHOD_ID as V51_ID, PhysResActiveV51
        registry.register(V51_ID, PhysResActiveV51, online=True)
    # The offline oracle never belongs in this online registry.
    return registry


_DEFAULT = builtin_method_registry(include_v22=True, include_v3=True, include_v5=True, include_v5_1=True)


def build_method(method_id, **settings):
    return _DEFAULT.build_method(method_id, **settings)


def run_method(method_id, task, adapter, backend=None, *, shared_cache=None, **settings):
    return _DEFAULT.run_method(method_id, task, adapter, backend, shared_cache=shared_cache, **settings)

