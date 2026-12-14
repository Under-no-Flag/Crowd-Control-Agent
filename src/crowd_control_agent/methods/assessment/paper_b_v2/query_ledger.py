"""Per-method online billing and read-only deterministic outcome sources."""

from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
import re
from threading import RLock
from types import MappingProxyType
from typing import Protocol

from ....analysis.facility_exceedance import signed_facility_margins
from ....evaluation.urban_oracle_v2 import validate_facility_exceedance_summary
from ....provenance import digest, read, sha
from .contracts import BASELINE, BenchmarkTask, BranchOutcome, WorldID


QueryKey = tuple[WorldID, str, int]
ArchiveKey = tuple[str, WorldID, str, int]


class BudgetExhaustedError(RuntimeError):
    """A first purchase would exceed the registered online budget."""


class OutcomeBackend(Protocol):
    def __call__(self, history_id: str, world_id: WorldID, action: str, seed: int) -> BranchOutcome: ...


def _outcome(row, facilities=None):
    if isinstance(row, BranchOutcome):
        return row
    return BranchOutcome(row["margin"], row["J"], row["effective"], row.get("facility_margins", {}),
                         facilities if facilities is not None else row.get("facility_summaries"))


def signed_archive_outcome(outcome: BranchOutcome, duration_thresholds) -> BranchOutcome:
    """Project one sealed outcome to physical margins without changing evidence."""
    margin, facility_margins = signed_facility_margins(
        outcome.facility_summaries or (), duration_thresholds=duration_thresholds,
        legacy_margin=outcome.margin)
    return BranchOutcome(margin, outcome.J, outcome.effective, facility_margins,
                         outcome.facility_summaries)


class SharedOutcomeCache:
    """A read-only snapshot scoped to a single common archive/model version.

    Cache provenance never changes the price, purchase order or QFC of an
    individual method. Populate the snapshot outside the online methods.
    """

    def __init__(self, outcomes: Mapping[ArchiveKey, BranchOutcome | Mapping] = ()):
        self._outcomes = MappingProxyType({k: _outcome(v) for k, v in dict(outcomes).items()})

    def get(self, key: ArchiveKey) -> BranchOutcome | None:
        return self._outcomes.get(key)


@dataclass(frozen=True, slots=True)
class QueryRecord:
    key: QueryKey
    source: str
    charged: int
    query_index: int
    outcome: BranchOutcome | None
    error: str | None = None


class PricedQueryLedger:
    """One ledger per method and task; repeated paid keys are free.

    Only registered online search seeds are accepted. Reserve any independent
    *online* rechecks within that stream; the bank's label-certification and
    final-evaluation streams are not observable by the method.
    """

    def __init__(self, task: BenchmarkTask, backend: OutcomeBackend, *,
                 shared_cache: SharedOutcomeCache | None = None):
        self._task = task
        self._backend = backend
        self._shared = shared_cache
        self._worlds = {w.world_id for w in task.pool}
        self._paid: dict[QueryKey, QueryRecord] = {}
        self._log: list[QueryRecord] = []
        self._first_counterexample = None
        self._lock = RLock()

    @property
    def budget(self):
        return self._task.budget

    @property
    def queries_used(self):
        return len(self._paid)

    @property
    def remaining(self):
        return self._task.budget - self.queries_used

    @property
    def call_log(self) -> tuple[QueryRecord, ...]:
        return tuple(self._log)

    @property
    def first_counterexample(self) -> int | None:
        return self._first_counterexample

    def _validate(self, key):
        w, a, seed = key
        if (type(w) not in (int, str) or w not in self._worlds or a not in self._task.actions
                or type(seed) is not int or seed not in self._task.search_seeds):
            raise ValueError(f"Unregistered online query: {key!r}")

    def can_afford(self, keys, *, ceiling=None) -> bool:
        """Check novel keys against the task budget and an optional phase ceiling."""
        with self._lock:
            unseen = set()
            for key in keys:
                self._validate(key)
                if key not in self._paid:
                    unseen.add(key)
            limit = self.budget if ceiling is None else min(ceiling, self.budget)
            return self.queries_used + len(unseen) <= limit

    def query(self, world_id: WorldID, action: str, seed: int) -> BranchOutcome:
        key = world_id, action, seed
        with self._lock:
            self._validate(key)
            if key in self._paid:
                paid = self._paid[key]
                self._log.append(QueryRecord(key, "ledger", 0, paid.query_index, paid.outcome, paid.error))
                if paid.error is not None:
                    raise RuntimeError(f"Previously failed paid query {key!r}: {paid.error}")
                return paid.outcome
            if not self.remaining:
                raise BudgetExhaustedError(f"Online budget exhausted before {key!r}")
            archive_key = self._task.history_id, *key
            outcome = self._shared.get(archive_key) if self._shared is not None else None
            source = "shared" if outcome is not None else "backend"
            index = self.queries_used + 1
            # Reserve the charge before executing; failure is not a free retry.
            self._paid[key] = QueryRecord(key, source, 1, index, None, "query in progress")
            try:
                if outcome is None:
                    outcome = self._backend(*archive_key)
                if not isinstance(outcome, BranchOutcome):
                    raise TypeError("Backend must return a BranchOutcome")
            except Exception as exc:
                record = QueryRecord(key, source, 1, index, None, type(exc).__name__)
                self._paid[key] = record
                self._log.append(record)
                raise
            record = QueryRecord(key, source, 1, index, outcome)
            self._paid[key] = record
            self._log.append(record)
            if action != BASELINE and outcome.margin > 0 and self._first_counterexample is None:
                self._first_counterexample = index
            return outcome


def _history_id(history_id):
    if not isinstance(history_id, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", history_id):
        raise ValueError("Invalid archive history ID")
    return history_id


class ArchiveTableBackend:
    """Read a table or existing sealed bank cells without a simulator dependency.

    Table keys are (history ID, world ID, action, seed). Native banks use
    zero-based pool indices and store *label-certification* scores, not online
    search or held-out scores. Read native-bank rows directly for offline
    checks; an online ledger will reject those certification seeds.
    """

    def __init__(self, table: Mapping[ArchiveKey, BranchOutcome | Mapping], *,
                 duration_thresholds=None, adapter=None):
        if adapter is not None:
            if duration_thresholds is not None:
                raise ValueError("Specify duration_thresholds or adapter, not both")
            duration_thresholds = adapter.duration_thresholds
        self._duration_thresholds = (None if duration_thresholds is None else
                                     MappingProxyType(dict(duration_thresholds)))
        self._table = {k: self._archive_outcome(v) for k, v in table.items()}
        self._root = None

    def _archive_outcome(self, row, summaries=None):
        outcome = _outcome(row, summaries)
        return (outcome if self._duration_thresholds is None else
                signed_archive_outcome(outcome, self._duration_thresholds))

    @classmethod
    def from_bank(cls, bank_dir, *, duration_thresholds=None, adapter=None):
        """Open registration and optional release; validate each cell on demand."""
        self = cls({}, duration_thresholds=duration_thresholds, adapter=adapter)
        self._root = Path(bank_dir)
        registration = self._root / "registration.json"
        self._registration = read(registration)
        if self._registration.get("schema") != 2:
            raise ValueError("Expected native dual-track schema 2")
        self._registration_digest = digest(self._registration)
        self._histories = {row["id"]: row for row in self._registration["track_a"]}
        self._actions = {row["id"] for row in self._registration["scene"]["actions"]}
        self._manifest = None
        release = self._root / "release.json"
        if release.is_file():
            box = read(release)
            if box["registration_sha256"] != sha(registration):
                raise ValueError("Changed native bank registration")
            self._manifest = box["score_sha256"]
        self._pools = {}
        self._cells = {}
        return self

    def _check_manifest(self, path):
        if self._manifest is not None and self._manifest.get(path.relative_to(self._root).as_posix()) != sha(path):
            raise ValueError(f"Changed or unlisted native bank file: {path}")

    def _bank_cell(self, history_id, world_id, seed):
        row = self._histories[_history_id(history_id)]
        seeds = row["streams"]["label_certification"][:self._registration["preset"]["certification_orders"]]
        if type(seed) is not int or seed not in seeds or type(world_id) is not int or world_id < 0:
            raise KeyError((history_id, world_id, seed))
        order = seeds.index(seed)
        if history_id not in self._pools:
            path = self._root / "pools" / f"{history_id}.json"
            self._check_manifest(path)
            box = read(path)
            data = box["data"]
            if box["sha256"] != digest(data) or data["spec_sha256"] != digest(row["pool_spec"]):
                raise ValueError(f"Changed or misbound native pool: {path}")
            self._pools[history_id] = tuple(map(digest, data["pool"]["worlds"]))
        pool = self._pools[history_id]
        if world_id >= len(pool):
            raise KeyError((history_id, world_id))
        key = history_id, world_id, seed
        if key not in self._cells:
            path = self._root / "scores" / history_id / f"o{order}" / f"w{world_id}.json"
            self._check_manifest(path)
            box = read(path)
            seal = box.pop("content_sha256")
            expected = {"registration_sha256": self._registration_digest, "history_id": history_id,
                        "member": world_id, "order": order, "seed": seed, "world_sha256": pool[world_id]}
            quality = {"initialization_complete", "accounting_valid", "prefix_compatible", "paired_inputs",
                       "safety_complete", "cost_complete", "actuation_audited"}
            if (seal != digest(box) or box["binding"] != expected
                    or set(box["quality"]) != quality or not all(v is True for v in box["quality"].values())
                    or set(box["scores"]) != self._actions or set(box["facility_summaries"]) != self._actions):
                raise ValueError(f"Changed, misbound or quality-failed native score: {path}")
            outcomes = {}
            for a in self._actions:
                summaries = box["facility_summaries"][a]
                if self._duration_thresholds is None:
                    validate_facility_exceedance_summary(summaries)
                    if not summaries or len({(r["facility"], r["metric"]) for r in summaries}) != len(summaries):
                        raise ValueError(f"Missing or duplicated native facility evidence: {path}")
                try:
                    outcomes[a] = self._archive_outcome(box["scores"][a], summaries)
                except ValueError as exc:
                    raise ValueError(f"{path}/{a}: {exc}") from exc
            self._cells[key] = outcomes
        return self._cells[key]

    def __call__(self, history_id: str, world_id: WorldID, action: str, seed: int) -> BranchOutcome:
        if self._root is None:
            return self._table[history_id, world_id, action, seed]
        return self._bank_cell(history_id, world_id, seed)[action]
