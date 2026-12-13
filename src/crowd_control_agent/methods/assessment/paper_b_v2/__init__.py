"""Scene-independent comparison baselines for Paper B §5.1.4."""

from .adaptive import B6PureCboSk, B7CocbaCrn, b6_pure_cbo_sk, b7_cocba_crn
from .comparisons import b2_macro_rmpc, b3_map_crn, b4_cvar_saa, empirical_cvar
from .decision import omniscient_oracle, status_quo
from .deep_ens import B5PretrainedDeepEns, DeepEnsCalibrationRecord, b5_pretrained_deep_ens, train_b5_deep_ensemble
from .feedback import (
    B1Calibration, B1SmoothedFeedback, FeedbackBand, FeedbackCalibrationRecord,
    b1_smoothed_feedback, fit_b1_calibration,
)
from .physres_active import PhysResActive, ours_physres_active
from .physres_v22 import PhysResActiveV22
from .registry import MethodRegistry, build_method, builtin_method_registry, run_method
from .sampling import maximin_worlds, split_online
from .sk_search import StochasticKriging

__all__ = [
    "MethodRegistry", "build_method", "builtin_method_registry", "run_method",
    "status_quo", "omniscient_oracle", "B1Calibration", "B1SmoothedFeedback",
    "FeedbackBand", "FeedbackCalibrationRecord", "b1_smoothed_feedback", "fit_b1_calibration",
    "b2_macro_rmpc", "b3_map_crn", "b4_cvar_saa", "empirical_cvar",
    "B5PretrainedDeepEns", "DeepEnsCalibrationRecord", "b5_pretrained_deep_ens",
    "train_b5_deep_ensemble", "B6PureCboSk", "B7CocbaCrn", "b6_pure_cbo_sk", "b7_cocba_crn",
    "maximin_worlds", "split_online", "StochasticKriging",
    "PhysResActive", "ours_physres_active", "PhysResActiveV22",
]
