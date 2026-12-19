"""Tango (1998) paired score limits and exact conditional McNemar test."""

from math import comb, isfinite, sqrt
from numbers import Integral
from statistics import NormalDist, median

from ..experiments.qualification_replay import binomial_upper


def _counts(*values):
    if any(isinstance(v, bool) or not isinstance(v, Integral) or v < 0 for v in values):
        raise ValueError("Expected nonnegative integer counts")
    return tuple(map(int, values))


def _variance(b, c, n, delta):
    # Reflect the table for negative differences. This avoids cancellation
    # at p10=0. The larger root is the constrained MLE of p01.
    if delta < 0:
        return _variance(c, b, n, -delta)
    A = 2 * n
    B = -b - c + (2 * n - b + c) * delta
    C = -c * delta * (1 - delta)
    root = sqrt(B * B - 4 * A * C)
    p01 = -2 * C / (B + root) if B > 0 else (root - B) / (2 * A)
    return 2 * p01 + delta * (1 - delta)


def _lower(b, c, n, z):
    lo, hi = -1., (b - c) / n
    for _ in range(64):
        d = (lo + hi) / 2
        if (b - c - n * d) ** 2 > z * z * n * _variance(b, c, n, d):
            lo = d
        else:
            hi = d
    return hi


def tango_paired_ci(b, c, n, *, alpha=0.05, one_sided=True):
    """Invert eq. 34. With one_sided=True return two separate one-sided limits."""
    b, c, n = _counts(b, c, n)
    if not n or b + c > n or not 0 < alpha < (0.5 if one_sided else 1):
        raise ValueError("Invalid paired table or significance level")
    z = -NormalDist().inv_cdf(alpha if one_sided else alpha / 2)
    if b == c == 0:
        # n |delta| = z² (1 - |delta|) at either nonzero root.
        upper = z * z / (n + z * z)
        return -upper, upper
    return _lower(b, c, n, z), -_lower(c, b, n, z)


def mcnemar_exact_p(b, c):
    b, c = _counts(b, c)
    return min(1., 2 * sum(comb(b + c, i) for i in range(min(b, c) + 1)) / (1 << (b + c)))


def non_inferiority_verdict(simple_eir_vec, ref_eir_vec, simple_hair_vec, ref_hair_vec,
                            speedups, *, margin=0.06, min_speedup=3.0):
    rows = list(zip(simple_eir_vec, ref_eir_vec, simple_hair_vec, ref_hair_vec, speedups, strict=True))
    if not rows or any(any(v not in (0, 1) for v in r[:4]) or not isfinite(r[4]) or r[4] < 0
                       for r in rows):
        raise ValueError("Expected paired binary outcomes and finite speedups")
    n = len(rows)
    b = sum(1 for x, y, *_ in rows if x > y)
    c = sum(1 for x, y, *_ in rows if x < y)
    lower, _ = tango_paired_ci(b, c, n)
    simple, ref = (sum(int(r[i]) for r in rows) for i in (2, 3))
    us, ur = binomial_upper(simple, n), binomial_upper(ref, n)
    speed = median(float(r[4]) for r in rows)
    return dict(n=n, b=b, c=c, delta_eir=(b-c)/n, tango_lower_95=lower,
                delta_hair=(simple-ref)/n, simple_hair_upper_95=us, ref_hair_upper_95=ur,
                median_speedup=speed, mcnemar_p=mcnemar_exact_p(b, c),
                non_inferior=bool(lower > -margin and simple <= ref and us <= ur + 1e-12
                                  and speed >= min_speedup))
