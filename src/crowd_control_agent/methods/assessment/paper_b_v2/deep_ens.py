"""B5 calibration and online UCB orchestration; torch stays in Alphapose."""

from contextlib import nullcontext
from dataclasses import dataclass, replace
import json
import os
from pathlib import Path
from queue import Empty, Queue
import subprocess
from threading import Thread

from ....provenance import digest, sha
from .confirmation import ScreenCell, confirm_screen, screen_eligibility, screen_rank, screen_rejections
from .contracts import (
    BASELINE, BenchmarkTask, BranchOutcome, WorldID, finite, public_task_context, scene_context_bounds,
)
from .decision import decision
from .sampling import buy_block, crn_keys, normalize_features, split_online


DEFAULT_ALPHAPOSE = "D:/Anaconda/envs/Alphapose/python.exe"


def alphapose_python():
    path = Path(os.environ.get("CROWD_ALPHAPOSE_PYTHON", DEFAULT_ALPHAPOSE)).expanduser().absolute()
    if path.parent.name.casefold() != "alphapose" or not path.is_file():
        raise ValueError("CROWD_ALPHAPOSE_PYTHON must name an executable inside the Alphapose environment")
    return path


class _AlphaposeWorker:
    def __enter__(self):
        self.interpreter = alphapose_python()
        worker = Path(__file__).with_name("deep_ens_worker.py").resolve()
        self.proc = subprocess.Popen([str(self.interpreter), "-I", "-u", str(worker)],
                                     stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                     encoding="utf-8", text=True,
                                     creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        self.output = Queue()

        def read_replies():
            try:
                for line in self.proc.stdout:
                    self.output.put(line)
            finally:
                self.output.put(None)

        self.reader = Thread(target=read_replies, daemon=True)
        self.reader.start()
        try:
            self.runtime = self.request("audit")
            reported = Path(self.runtime["interpreter"])
            if (reported.parent.name.casefold() != "alphapose"
                    or not reported.samefile(self.interpreter) or self.runtime["members"] != 5):
                raise RuntimeError("DeepEns worker did not use the requested Alphapose interpreter/ensemble")
        except BaseException:
            self.__exit__()
            raise
        return self

    def request(self, command, **data):
        try:
            self.proc.stdin.write(json.dumps({"command": command, **data}, allow_nan=False) + "\n")
            self.proc.stdin.flush()
        except OSError as exc:
            raise RuntimeError("Cannot communicate with Alphapose worker") from exc
        try:
            line = self.output.get(timeout=180)
        except Empty as exc:
            raise RuntimeError(f"Alphapose worker timed out during {command}") from exc
        if line is None:
            raise RuntimeError(f"Alphapose worker terminated during {command} (exit={self.proc.poll()})")
        reply = json.loads(line)
        if "error" in reply:
            raise RuntimeError(f"Alphapose {command}: {reply['error']}")
        return reply["ok"]

    def __exit__(self, *_):
        try:
            self.proc.stdin.close()
        except OSError:
            pass
        try:
            self.proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            self.proc.kill()
            self.proc.wait()
        self.reader.join(timeout=5)
        self.proc.stdout.close()


@dataclass(frozen=True)
class DeepEnsCalibrationRecord:
    task: BenchmarkTask
    world_id: WorldID
    action: str
    seed: int
    outcome: BranchOutcome


def _binding(adapter, bounds):
    binding = {"scene_id": adapter.scene_id, "actions": list(adapter.actions),
               "feature_bounds": [[name, list(pair)] for name, pair in bounds.items()]}
    context = scene_context_bounds(adapter)
    if context:
        binding["context_bounds"] = [[name, list(pair)] for name, pair in context.items()]
    return binding


def _context(adapter, task):
    return normalize_features(public_task_context(adapter, task), scene_context_bounds(adapter))


def _encode(task, world, action, bounds, context=()):
    x = normalize_features(world.features, bounds)
    return x + context + tuple(float(a == action) for a in task.actions)


def _target(outcome):
    return (outcome.margin, outcome.J, float(outcome.effective))


def _positive_int(value):
    return type(value) is int and value > 0


def train_b5_deep_ensemble(records, checkpoint, *, adapter, max_training_runs=1200, epochs=100, width=64,
                           learning_rate=.003, seed=2026):
    """Train on unique calibration archive branches; checkpoint travels with binding and provenance.

    Records are consumed in caller-supplied order up to the cap. The caller
    registers calibration records and never passes validation/final outcomes.
    Training is offline and does not construct an online ledger.
    """
    if (not all(_positive_int(x) for x in (max_training_runs, epochs, width))
            or not finite(learning_rate) or learning_rate <= 0 or type(seed) is not int
            or not 0 <= seed < 2**63 - 1005):
        raise ValueError("Invalid DeepEns calibration settings")
    from .contracts import SceneAdapterRegistry

    scenes = SceneAdapterRegistry((adapter,))
    bounds = {name: adapter.feature_bounds[name] for name in adapter.feature_names}
    data = []
    keys, histories = {}, {}
    pools = {}
    for row in records:
        if (row.task.metadata.get("split") != "calibration" or row.action not in row.task.actions
                or type(row.seed) is not int or row.seed < 0 or not isinstance(row.outcome, BranchOutcome)):
            raise ValueError("DeepEns pretraining requires calibration-only branch records")
        if id(row.task) not in pools:
            scenes.for_task(row.task)
            pools[id(row.task)] = row.task, {w.world_id: w for w in row.task.pool}, _context(adapter, row.task)
        world = pools[id(row.task)][1].get(row.world_id)
        key = (row.task.history_id, row.world_id, row.action, row.seed)
        if world is None or key in keys:
            raise ValueError("Unknown or repeated calibration branch")
        keys[key] = None
        histories[row.task.history_id] = None
        data.append((_encode(row.task, world, row.action, bounds, pools[id(row.task)][2]), _target(row.outcome)))
        if len(data) == max_training_runs:
            break
    if not data:
        raise ValueError("DeepEns requires nonempty calibration data")
    path = Path(checkpoint).absolute()
    metadata = {"binding": _binding(adapter, bounds), "calibration_histories": list(histories),
                "training_runs": len(data), "max_training_runs": max_training_runs,
                "training_runs_sha256": digest(list(keys)),
                "training_targets_sha256": digest([target for _, target in data]),
                "seed": seed, "epochs": epochs, "learning_rate": learning_rate,
                "width": width, "split": "calibration"}
    if "context_bounds" in metadata["binding"]:
        metadata["training_inputs_sha256"] = digest([x for x, _ in data])
    with _AlphaposeWorker() as worker:
        runtime = worker.request("train", records=data, path=str(path), epochs=epochs, width=width,
                                 lr=learning_rate, inputs=len(data[0][0]), metadata=metadata)
    return {**metadata, **runtime, "checkpoint": str(path), "checkpoint_sha256": sha(path)}


@dataclass(frozen=True)
class B5PretrainedDeepEns:
    checkpoint: str | Path
    beta: float = 1.5
    online_epochs: int = 12
    learning_rate: float = .001
    update_batch_size: int = 4
    # Optional serial replay session. Each load reconstructs all five models,
    # random streams and optimizers from the untouched calibration checkpoint.
    replay_worker: _AlphaposeWorker | None = None

    enable_confirmation: bool = False
    k_cert: int = 2
    reserve_fraction: float = .25
    confirmation_reps: int = 1

    def __call__(self, task, adapter, ledger):
        if (not finite(self.beta, nonnegative=True) or not _positive_int(self.online_epochs)
                or not finite(self.learning_rate) or self.learning_rate <= 0
                or not _positive_int(self.update_batch_size)
                or type(self.enable_confirmation) is not bool
                or type(self.k_cert) is not int or self.k_cert not in (2, 3)
                or not finite(self.reserve_fraction) or not 0 < self.reserve_fraction < 1
                or not _positive_int(self.confirmation_reps)):
            raise ValueError("Invalid DeepEns online settings")
        split = (split_online(task, reserve_fraction=self.reserve_fraction,
                              confirmation_reps=self.confirmation_reps, k=self.k_cert,
                              baseline_fallback=True) if self.enable_confirmation else None)
        seeds = split.search if split else task.search_seeds
        ceiling = split.search_budget if split else None
        path = Path(self.checkpoint).resolve(strict=True)
        checkpoint_sha256 = sha(path)
        world_ids = tuple(w.world_id for w in task.pool)
        bounds = {name: adapter.feature_bounds[name] for name in adapter.feature_names}
        context = _context(adapter, task)
        features = [_encode(task, w, a, bounds, context) for w in task.pool for a in task.actions]
        inputs = dict(zip(((w, a) for w in world_ids for a in task.actions), features, strict=True))
        observed, trace = {}, []
        seen_cells = set()
        updates = 0
        session = nullcontext(self.replay_worker) if self.replay_worker is not None else _AlphaposeWorker()
        with session as worker:
            loaded = worker.request("load", path=str(path), binding=_binding(adapter, bounds),
                                    inputs=len(features[0]))
            metadata = loaded["metadata"]
            if (metadata["split"] != "calibration" or task.history_id in metadata["calibration_histories"]
                    and task.metadata.get("split") != "calibration"):
                raise ValueError("DeepEns checkpoint overlaps the non-calibration online history")

            def predict():
                return worker.request("predict", features=features, arms=len(task.actions))

            posterior = predict()
            initial_posterior_sha256 = digest(posterior)
            while ledger.remaining and seeds:
                bought = 0
                for _ in range(self.update_batch_size):
                    options = []
                    for wi, w in enumerate(world_ids):
                        for ai, a in enumerate(task.actions):
                            s = next((s for s in sorted(seeds,
                                                       key=lambda s: (w, BASELINE, s) not in observed)
                                      if (w, a, s) not in observed
                                      and ledger.can_afford(crn_keys(w, a, s), ceiling=ceiling)), None)
                            if s is not None:
                                ucb = posterior["mean"][wi][ai][0] + self.beta * posterior["std"][wi][ai][0]
                                options.append(((w, a) not in seen_cells, ucb, a != BASELINE, w, a, s))
                    if not options:
                        break
                    _, ucb, _, w, a, s = max(options, key=lambda option: option[:3])
                    block = buy_block(ledger, crn_keys(w, a, s))
                    bought += sum(key not in observed for key in block)
                    observed.update(block)
                    seen_cells.update((w, a) for w, a, _ in block)
                    trace.append({"world": w, "action": a, "seed": s, "margin_ucb": ucb, "update": updates})
                if not bought:
                    break
                worker.request("update", records=[(inputs[w, a], _target(row))
                                                   for (w, a, _), row in observed.items()],
                               epochs=self.online_epochs, lr=self.learning_rate)
                updates += 1
                posterior = predict()
            runtime = worker.runtime

        panel = {}
        empirical = {}
        for (w, a, _), row in observed.items():
            empirical.setdefault((w, a), []).append(row)
        for wi, w in enumerate(world_ids):
            arms = panel[w] = {}
            for ai, a in enumerate(task.actions):
                m, j, logit = posterior["mean"][wi][ai]
                sm, sj, sl = posterior["std"][wi][ai]
                delta = posterior["delta_mean"][wi][ai] + self.beta * posterior["delta_std"][wi][ai]
                rows = empirical.get((w, a), ())
                # Lower bound on effectiveness = upper bound on no-effect.
                arms[a] = ScreenCell(max((m + self.beta*sm, *(r.margin for r in rows))),
                                     m - self.beta*sm, max(0., j + self.beta*sj), delta,
                                     logit - self.beta*sl > 0 and all(r.effective for r in rows),
                                     any(not r.safe for r in rows))
        eligible = screen_eligibility(task, panel)
        universal = [a for a in task.actions[1:] if len(eligible[a]) == len(panel)]
        rank, regret = screen_rank(panel, universal)
        all_unsafe = all(c.violated for row in panel.values() for c in row.values())
        diagnostics = {
            "rejection_counts": screen_rejections(task, panel, eligible),
            **runtime, "training_runtime": loaded["training_runtime"],
            "checkpoint_sha256": checkpoint_sha256,
            "offline_training_runs": metadata["training_runs"],
            "offline_training_runs_sha256": metadata["training_runs_sha256"],
            "online_updates": updates, "initial_posterior_sha256": initial_posterior_sha256,
            "final_posterior_sha256": digest(posterior),
            "input_dimension": len(features[0]), "search_trace": trace,
            "independent_confirmation": self.enable_confirmation, "eligible_worlds": eligible,
            "screen_safe_worlds": {a: tuple(w for w in panel if panel[w][a].safe)
                                   for a in task.actions},
            "worst_regret": regret,
        }
        if split:
            vetoed = {a for a in task.actions[1:] if any(
                not r.safe for (_, arm, _), r in observed.items() if arm == a)}
            return confirm_screen(
                "b5_pretrained_deep_ens", task, adapter, ledger, panel,
                replace(split, confirmation_budget=ledger.remaining if split.confirmation else 0),
                vetoed=vetoed, k=self.k_cert, beta=self.beta, export_thresholds=True,
                baseline_fallback=True, predictive_only=False,
                diagnostics={**diagnostics, "enable_confirmation": True})
        return decision("b5_pretrained_deep_ens", ledger=ledger,
                        action=rank[0] if rank else BASELINE, alert=all_unsafe,
                        regime="IV-a" if all_unsafe else None, diagnostics=diagnostics)


def b5_pretrained_deep_ens(task, adapter, ledger, **settings):
    return B5PretrainedDeepEns(**settings)(task, adapter, ledger)

