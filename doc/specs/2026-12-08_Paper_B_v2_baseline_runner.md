# Paper B §5.1.4 baseline runner

`paper_b_v2_baselines` runs registered baseline methods against public task
packets. It does not build a scene bank, label ground truth, or launch a native
simulator itself. Configure an online backend and provide independent
final-evaluation evidence separately.

## Preset schema (version 1)

Create a **new** named JSON preset under `config/experiments/presets/`:

```json
{
  "schema": 1,
  "benchmark": "paper_b_v2_baselines",
  "scene_id": "itaewon_2022_v2_cal",
  "tasks": "artifacts/example/public_tasks.json",
  "backend": {"kind": "archive", "path": "artifacts/example/online_outcomes.json"},
  "methods": {
    "status_quo": {},
    "b1_smoothed_feedback": {"calibration": "artifacts/example/feedback_calibration.json"},
    "b2_macro_rmpc": {},
    "b3_map_crn": {},
    "b4_cvar_saa": {},
    "b5_pretrained_deep_ens": {"checkpoint": "artifacts/example/b5_scene.pt"},
    "b6_pure_cbo_sk": {},
    "b7_cocba_crn": {}
  }
}
```

The scene adapter defines feature order, scene-wide physical bounds, action
menu and activation hurdles. Paths in the preset are relative to `--workspace`
unless absolute. `--config` may replace `tasks`, `backend`, or `methods` as
whole fields. Only listed methods run. B1's calibration JSON has the fields
`scene_id`, `actions`, `scales`, `bands` (action → `{signal, off, on}`), and
`history_ids`. Its calibration must use the same published observation
resolution as online B1. To train B5 offline, call
`train_b5_deep_ensemble(records, checkpoint, adapter=adapter)` with calibration
records only. The checkpoint binds the scene menu and scene-wide scaler, not
the forecast-clipped bounds of an individual history.

## Input files

- **Public tasks:** `{"schema": 1, "tasks": [...]}`. Each task contains
  `history_id`, `track` (`"A"` or `"B"`), `issue_s`, `readings`,
  `feature_bounds` (the history's clipped domain), `pool`, `search_seeds`,
  `certification_seeds`, `final_evaluation_seeds`, `budget`,
  `epsilon_loss` and `tau_cond`. Pool rows contain `world_id`, `features`,
  `distance` (distance used for the MAP centre), and optionally `support`.
  Readings carry `observed_at` and `available_at` plus the adapter's public
  sensor and value fields. Optional `metadata` may contain **public** adapter
  inputs only (e.g., Itaewon's `macro_preissue` demand schedule and
  `macro_demand` forecast). Five registered final-evaluation seeds must be
  disjoint from search and certification; they are never passed to the methods.
- **Online archive:** `{"schema": 1, "outcomes": [...]}`. Each outcome row
  contains `history_id`, `world_id`, `action`, `seed`, `margin`, `J`, and
  `effective`, optionally `facility_margins` and `facility_summaries`.
  Only registered search-stream keys may appear. Older banks containing
  only label-certification branches cannot supply this archive.
- **Independent reference:** `{"schema": 1, "tasks": [...]}` supplied only to
  `evaluate` and `verify`. Each row has `history_id`, the independently
  determined `regime` (or null), `expected_facilities` (list of
  `[facility, metric]` pairs), and `branches` (action → list of five
  `NativeOrderV2` records). Each record contains `seed`, `roster_sha256`,
  `facility_summaries`, `cost`, and `effective`. Every action must contain
  the exact registered seeds with a matching roster for each paired order.
  Summaries must already be qualified under Table 5-2; peak-only legacy
  products are not a substitute.

For an embedded run, `command(..., backend_factories={"name": factory})`
supports `{"kind": "callable", "id": "name", "settings": {...}}`. A scene may
implement `open_outcome_backend(**settings)` for
`{"kind": "native", "settings": {...}}`. Either factory returns an outcome
callable accepting `(history_id, world_id, action, seed)`. Freeze any external
model/archive identity in the backend settings. Neither factory is opened
outside `run`; new methods and scenes are resolved via their registries.

## Run and audit

```text
crowd-control plan     --preset my_v2_baselines
crowd-control register --preset my_v2_baselines --out artifacts/my_v2_run
crowd-control run      --preset my_v2_baselines --out artifacts/my_v2_run
crowd-control evaluate --preset my_v2_baselines --out artifacts/my_v2_run --reference artifacts/example/final_evaluation.json
crowd-control verify   --preset my_v2_baselines --out artifacts/my_v2_run --reference artifacts/example/final_evaluation.json
```

`register` freezes the effective inputs; use a fresh output directory after
changing them. `run` uses a separate priced ledger per method and history,
and reuses the sealed decision file on a completed retry. `evaluate` applies
Table 5-3 scoring to those decisions and summarizes each method and track
separately. `verify` checks the seals and recomputes scores from the same
reference without running any methods or querying the backend.
