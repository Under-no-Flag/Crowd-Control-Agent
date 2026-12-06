"""Project a two-clock observation onto a calibrated affine physical domain."""

import numpy as np
from scipy.linalg import solve_triangular
from scipy.optimize import LinearConstraint, linprog, lsq_linear, minimize
from scipy.stats import chi2, qmc


def available_values(rows, issue):
    """Build the visible vector from released readings; missing readings stay missing."""
    values = {}
    for row in rows:
        observed, available = row["observed_at"], row["available_at"]
        if not np.isfinite(observed) or not np.isfinite(available) or observed > available:
            raise ValueError("Invalid observation clocks")
        if available > issue or row["value"] is None:
            continue
        value = row["value"]
        key = (row["channel"], observed)
        if key in values or not np.isfinite(value) or value < 0:
            raise ValueError("Duplicate or invalid released observation")
        values[key] = value
    return values


def _projection(A, b, G, upper, ranges):
    args = dict(A_ub=G if len(G) else None, b_ub=upper if len(G) else None, bounds=ranges, method="highs")
    bounds = np.asarray(ranges, dtype=float)
    lo, span = bounds[:, 0], bounds[:, 1] - bounds[:, 0]
    A_z, b_z = A * span, b - A @ lo
    G_z, upper_z = G * span, upper - G @ lo
    normalized = [(0.0, 1.0)] * A.shape[1]
    normalized_args = dict(A_ub=G_z if len(G) else None, b_ub=upper_z if len(G) else None,
                           bounds=normalized, method="highs")
    witness = linprog(np.zeros(A.shape[1]), **normalized_args)
    if not witness.success:
        raise ValueError("The registered physical domain has no feasible state")

    def squared_error(z):
        error = A_z @ z - b_z
        return 0.5 * (error @ error), A_z.T @ error

    def certificate(z):
        x = lo + span * z
        value, gradient = squared_error(z)
        if not np.all(np.isfinite(z)) or not np.isfinite(value):
            return x, value, np.inf
        lower = linprog(gradient, **normalized_args)
        feasible = (lower.success
                    and np.all(z >= -1e-9) and np.all(z <= 1 + 1e-9)
                    and np.all(G @ x <= upper + 1e-7))
        gap = max(0.0, float(gradient @ z - lower.fun)) if feasible else np.inf
        return x, value, gap

    if not len(G):
        fit = lsq_linear(A_z, b_z, bounds=(0.0, 1.0), method="trf",
                         lsmr_tol="auto", tol=1e-13)
    else:
        constraints = [LinearConstraint(G_z, -np.inf, upper_z)]
        scale = 1.0 / max(1.0, float(np.linalg.norm(A_z, "fro") ** 2))

        def scaled_error(z):
            value, gradient = squared_error(z)
            return scale * value, scale * gradient

        fit = minimize(scaled_error, witness.x, jac=True, bounds=normalized, constraints=constraints,
                       method="SLSQP", options={"ftol": 1e-16, "maxiter": 500})

    x, value, gap = certificate(fit.x)
    if len(G) and gap > 1e-6 * max(1.0, value):
        fit = minimize(squared_error, fit.x, jac=True, hess=lambda z: A_z.T @ A_z,
                       bounds=normalized, constraints=constraints, method="trust-constr",
                       options={"gtol": 1e-12, "xtol": 1e-13, "barrier_tol": 1e-13,
                                "initial_barrier_parameter": 1e-4, "initial_barrier_tolerance": 1e-4,
                                "maxiter": 1000})
        x, value, gap = certificate(fit.x)
    if not np.isfinite(gap):
        raise ArithmeticError("Missing feasible minimum-relaxation witnesses")
    if gap > 1e-6 * max(1.0, value):
        raise ArithmeticError("Minimum relaxation was unresolved")
    return x, 2 * value, max(0.0, 2 * (value - gap)), args


def compatible_pool(rows, issue, calibration, *, seed, size=96, alpha=.05, lambda_max=1.5, gamma=1.1):
    """Screen LHS and marginal boundary supports using the visible covariance submatrix."""
    features = tuple(calibration["feature_bounds"])
    bounds = np.asarray(list(calibration["feature_bounds"].values()), dtype=float)
    dim = len(features)
    if (dim not in (4, 5) or bounds.shape != (dim, 2) or np.any(~np.isfinite(bounds))
            or np.any(bounds[:, 0] >= bounds[:, 1]) or size <= 2 * dim or not 0 < alpha < 1
            or not 1 <= lambda_max or not 1 <= gamma):
        raise ValueError("Invalid physical bounds or compatibility settings")
    G = np.asarray(calibration.get("constraint_matrix", []), dtype=float).reshape(-1, dim)
    upper = np.asarray(calibration.get("constraint_upper", []), dtype=float)
    if upper.shape != (len(G),) or np.any(~np.isfinite(G)) or np.any(~np.isfinite(upper)):
        raise ValueError("Invalid physical inequalities")

    visible = available_values(rows, issue)
    operator = [(item["channel"], item["observed_at"]) for item in calibration["observables"]]
    if len(set(operator)) != len(operator):
        raise ValueError("Duplicate calibrated observables")
    indices = [i for i, key in enumerate(operator) if key in visible]
    if not indices:
        return {"status": "no_released_observation", "worlds": [], "lambda_star": None, "sample_shortfall": size}
    offset = np.asarray(calibration["offset"], dtype=float)
    response = np.asarray(calibration["response"], dtype=float)
    if offset.shape != (len(operator),) or response.shape != (len(operator), dim):
        raise ValueError("The observation operator does not match the latent and visible variables")
    covariance = np.zeros((len(operator), len(operator)))
    for name in ("observation", "discrepancy", "simulation"):
        part = np.asarray(calibration["covariance"][name], dtype=float)
        if part.shape != covariance.shape or not np.all(np.isfinite(part)) or not np.allclose(part, part.T):
            raise ValueError(f"Invalid {name} covariance")
        if np.linalg.eigvalsh(part).min() < -1e-8:
            raise ValueError(f"Non-positive-semidefinite {name} covariance")
        covariance += part
    try:
        chol = np.linalg.cholesky(covariance[np.ix_(indices, indices)])
    except np.linalg.LinAlgError as exc:
        raise ValueError("Visible covariance must be positive definite") from exc
    A = solve_triangular(chol, response[indices], lower=True)
    b = solve_triangular(chol, [visible[operator[i]] - offset[i] for i in indices], lower=True)
    centre, squared, lower_bound, lp_args = _projection(A, b, G, upper, bounds)
    threshold = float(np.sqrt(chi2.ppf(1 - alpha, len(indices))))
    lam = max(1.0, float(np.sqrt(squared)) / threshold)
    result = {"status": "nominal" if lam <= 1 + 1e-8 else "relaxed", "lambda_star": lam,
              "minimum_squared": squared, "lower_bound_squared": lower_bound,
              "visible_dimension": len(indices), "threshold": threshold}
    if lam > lambda_max + 1e-8:
        return {**result, "status": "severe_mismatch", "worlds": [], "sample_shortfall": size}

    radius = threshold if result["status"] == "nominal" else threshold * lam * gamma
    # Convex contraction from the projection keeps both the physical and Mahalanobis constraints.
    def contract(point):
        residual = A @ centre - b
        direction = point - centre
        movement = A @ direction
        denominator = movement @ movement
        weight = 1.0
        if denominator > 1e-20:
            cross = residual @ movement
            limit = max(0.0, radius**2 - residual @ residual)
            weight = min(weight, (-cross + np.sqrt(cross**2 + denominator * limit)) / denominator)
        outbound = G @ direction
        increasing = outbound > 1e-12
        if np.any(increasing):
            slack = np.maximum(0.0, upper - G @ centre)
            weight = min(weight, float(np.min(slack[increasing] / outbound[increasing])))
        return centre + weight * direction

    worlds, seen = [], set()

    def keep(point, support):
        point = contract(point)
        key = tuple(np.round(point, 10))
        distance = float(np.linalg.norm(A @ point - b))
        if key not in seen and distance <= radius + 1e-7 and np.all(G @ point <= upper + 1e-7):
            seen.add(key)
            worlds.append({"state": dict(zip(features, map(float, point), strict=True)),
                           "distance": distance, "support": support})

    for j, name in enumerate(features):
        for direction, end in ((1, "lower"), (-1, "upper")):
            objective = np.zeros(dim)
            objective[j] = direction
            extremum = linprog(objective, **lp_args)
            if not extremum.success:
                raise ArithmeticError("Could not derive physical boundary support")
            keep(extremum.x, f"{name}/{end}")

    lh = qmc.LatinHypercube(d=dim, seed=seed)
    # Sample each feature in the physical domain's normalized box; report degeneracies.
    for _ in range(4):
        for point in qmc.scale(lh.random(size), bounds[:, 0], bounds[:, 1]):
            if len(worlds) == size:
                break
            keep(point, "latin_hypercube")
        if len(worlds) == size:
            break
    return {**result, "radius": radius, "worlds": worlds, "sample_shortfall": size - len(worlds)}
