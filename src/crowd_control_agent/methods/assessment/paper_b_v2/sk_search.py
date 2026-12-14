"""Small-budget stochastic kriging (Paper B B17–B20), with optional trend."""

from dataclasses import dataclass
from math import exp, fsum, sqrt
from statistics import mean, variance

from .contracts import finite
from .sampling import squared_distance


@dataclass(frozen=True)
class KPrediction:
    mean: float
    epistemic_variance: float
    intrinsic_variance: float

    @property
    def sd(self):
        return sqrt(self.epistemic_variance + self.intrinsic_variance)


def _zero(_):
    return 0.0


def _dot(a, b):
    return fsum(x*y for x, y in zip(a, b, strict=True))


def _cholesky(matrix):
    lower = []
    for i, row in enumerate(matrix):
        current = [0.] * len(matrix)
        for j in range(i + 1):
            rest = _dot(current[:j], current[:j] if i == j else lower[j][:j])
            current[j] = sqrt(row[j] - rest) if i == j else (row[j] - rest) / lower[j][j]
        lower.append(current)
    return lower


def _forward(lower, rhs):
    out = []
    for i, value in enumerate(rhs):
        out.append((value - _dot(lower[i][:i], out)) / lower[i][i])
    return out


class StochasticKriging:
    """RBF GP of replicate means; noise of a training mean is var(Y)/n.

    Predictive variance adds local intrinsic (individual run) variance to
    the posterior epistemic variance, instead of treating observations as
    noise-free. With no local replications, use pooled variance or a floor.
    Coordinates must already be normalized to the registered feature bounds.
    """

    def __init__(self, *, length_scale=.35, amplitude=1., noise_floor=.01, trend=_zero):
        if any(not finite(v) or v <= 0 for v in (length_scale, amplitude, noise_floor)):
            raise ValueError("Kriging scales must be finite and positive")
        self.length_scale, self.amplitude, self.noise_floor = length_scale, amplitude, noise_floor
        self.trend = trend
        self._points = []
        self._intrinsic = []
        self._pooled = noise_floor**2
        self._chol = self._whitened = []

    def _weight(self, x, y):
        return exp(-.5 * squared_distance(x, y) / self.length_scale**2)

    def fit(self, cells, *, trend_inputs=None):
        """Fit from an iterable of (normalized feature vector, replicate values)."""
        data = [(tuple(x), tuple(values)) for x, values in cells]
        if any(not v or any(not finite(y) for y in v) for _, v in data):
            raise ValueError("Kriging requires finite nonempty replicates")
        self._points = [x for x, _ in data]
        trends = self._points if trend_inputs is None else list(trend_inputs)
        local = [variance(v) if len(v) > 1 else None for _, v in data]
        dof = sum(len(v) - 1 for _, v in data)
        self._pooled = (max(self.noise_floor**2,
                            fsum(s * (len(v) - 1) for s, (_, v) in zip(local, data) if s is not None) / dof)
                        if dof else self.noise_floor**2)
        self._intrinsic = [self._pooled if s is None else max(s, self.noise_floor**2) for s in local]
        scale = self.amplitude**2
        matrix = [[scale * self._weight(x, y) for y in self._points] for x in self._points]
        for i, (_, values) in enumerate(data):
            matrix[i][i] += self._intrinsic[i] / len(values) + scale * 1e-10
        self._chol = _cholesky(matrix)
        self._whitened = _forward(self._chol, [
            mean(v) - self.trend(t) for t, (_, v) in zip(trends, data, strict=True)])
        return self

    def predict(self, x, *, trend_input=None):
        weights = [self._weight(x, p) for p in self._points]
        scale = self.amplitude**2
        projected = _forward(self._chol, [scale * w for w in weights])
        total = fsum(weights)
        noise = _dot(weights, self._intrinsic) / total if total > 1e-12 else self._pooled
        return KPrediction(self.trend(x if trend_input is None else trend_input) + _dot(projected, self._whitened),
                           max(0., scale - _dot(projected, projected)), noise)


def straddle_or_ucb(prediction, beta, *, straddle):
    return beta * prediction.sd + (-abs(prediction.mean) if straddle else prediction.mean)

