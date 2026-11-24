"""Online observation-consistent histories for the T10 two-receiver hall (B1–B3)."""
import hashlib
from math import ceil

import numpy as np
from scipy.optimize import LinearConstraint, linprog, lsq_linear, minimize
from scipy.stats import chi2, qmc


class HallHistory:
    """Affine cohort transport until receiving service saturates; a linear capacity gate enforces that domain."""

    def __init__(self, cfg, preset):
        self.cut = cfg["cutoff_s"]
        self.n = cfg["grid_columns"] * cfg["grid_rows"]
        self.cap = cfg["admission_capacity_per_s"]["baseline"][0]
        if (cfg["layout"] != "rectangle" or cfg["service_location"] != "receiver" or
                cfg["admission_capacity_per_s"]["baseline"] != [self.cap, self.cap] or cfg["frame_rate"] != 1):
            raise ValueError("Unsupported historical geometry or service schedule")
        self.maximum = preset["history_max_people_per_side_per_s"]
        self.dwell = preset["dwell_range_s"]
        self.future_window = preset["future_internal_window_s"]
        self.external = dict(per_side_s=cfg["external_people_per_direction_per_s"], duration_s=cfg["external_arrival_window_s"])
        self.min_active = cfg["minimum_active_exclusive"]
        step = preset["bin_seconds"]
        if (self.cut-1) % step or not 0 < step <= self.cut-1:
            raise ValueError("Incompatible history bin size")
        self.expand = np.repeat(np.eye((self.cut-1)//step), step, axis=0)
        gap, nr, nc = cfg["grid_spacing_m"], cfg["grid_rows"], cfg["grid_columns"]
        x = (np.arange(nc)-(nc-1)/2)*gap
        z = (np.arange(nr)-(nr-1)/2)*gap
        self.f = float(np.mean(abs(x) <= preset["camera_half_width_m"]))
        self.v1 = round(self.f*self.n)
        edge = nr*gap/2 + 15 - cfg["receiver_strip_depth_m"]
        speed = preset["free_speed_m_s"]
        steps = np.arange(1, self.cut+1)[:, None] - np.arange(1, self.cut)[None, :]
        arrival_lags = np.maximum(1, np.ceil((edge-z)/speed)).astype(int)
        crossing_lags = np.maximum(1, np.ceil(-z[z < 0]/speed)).astype(int)
        self.released = (steps >= 1).astype(float)
        self.flow = sum((steps == lag).astype(float) for lag in arrival_lags)/nr
        self.arrived = np.cumsum(self.flow, axis=0)
        self.served = np.vstack([np.zeros(self.cut-1), self.arrived[:-1]])
        exit_lag = max(1, ceil(cfg["receiver_strip_depth_m"]/speed))
        self.exited = np.zeros_like(self.arrived)
        self.exited[exit_lag:] = self.arrived[:-exit_lag]
        self.cross = sum((steps[-1] >= lag).astype(float) for lag in crossing_lags)*self.f/nr
        self.beta = None

    def fit(self, records):
        design, response, crossings, observed = [], [], [], []
        for rates, counts, y in records:
            r = np.array(rates)
            design.append(np.column_stack([2*self.released@r, 2*self.arrived@r]))
            response.append(counts - self.v1 + 2*self.f*self.exited@r)
            crossings.append(self.cross@r)
            observed.append(y[1:3])
        beta = np.linalg.lstsq(np.vstack(design), np.concatenate(response), rcond=None)[0]
        scales = np.linalg.lstsq(np.array(crossings)[:, None], np.array(observed), rcond=None)[0][0]
        return np.r_[beta, scales].tolist()

    def set_operator(self, beta):
        self.beta = np.asarray(beta)
        self.visible = -2*self.f*self.exited + 2*beta[0]*self.released + 2*beta[1]*self.arrived
        self.H = np.vstack([self.visible.mean(axis=0), self.cross*beta[2], self.cross*beta[3], self.visible[-1]])
        self.intercept = np.array([self.v1, 0., 0., self.v1])
        # Constraints apply at every second, including when the motion prior moves people into the camera strip.
        eye = np.ones(self.cut-1)
        self.constraints = np.vstack([self.flow, -self.visible, self.visible+2*self.exited, 2*eye])
        self.bounds = np.r_[np.full(self.cut, self.cap), np.full(self.cut, self.v1),
                            np.full(self.cut, self.n-self.v1), self.n]

    def physical(self, profile):
        return (len(profile) == self.cut-1 and np.all(np.isfinite(profile)) and min(profile) >= -1e-8
                and max(profile) <= self.maximum+1e-8 and np.all(self.constraints@profile <= self.bounds+1e-8))

    def observation(self, profile):
        return self.intercept + self.H@profile

    def state(self, profile):
        requested = float(sum(profile))
        arrived, served, exited = (float(m[-1]@profile) for m in (self.arrived, self.served, self.exited))
        active = self.n-2*exited
        visible = float(self.v1+self.visible[-1]@profile)
        values = dict(active=active, visible=visible, blind=active-visible, idle=self.n-2*requested,
                      released_per_side=requested, approaching=2*(requested-arrived),
                      receiving_queue_per_side=arrived-served, walking=2*(served-exited), exited=2*exited)
        if (min(values.values()) < -1e-7 or active <= self.min_active or
                abs(active-values["idle"]-values["approaching"]-2*(arrived-served)-values["walking"]) > 1e-6):
            raise ValueError("Historical terminal mass balance failed")
        return values


def total_covariance(replicates, residuals, shrinkage, floor):
    """Same-input repeats estimate microscopic variation; subtract it before estimating discrepancy."""
    centred = np.vstack([np.asarray(g)-np.mean(g, axis=0) for g in replicates])
    sim = centred.T@centred / (len(centred)-len(replicates))
    resid = np.asarray(residuals)
    # Second moment retains systematic held-out model bias.
    raw = resid.T@resid/len(resid)
    eig, vectors = np.linalg.eigh(raw-sim)
    disc = (vectors*np.maximum(0, eig))@vectors.T
    def shrink(x):
        return (1-shrinkage)*x + shrinkage*np.diag(np.diag(x))
    sim = shrink(sim)
    disc = shrink(disc) + floor*np.eye(len(disc))
    return dict(observation=np.zeros_like(sim).tolist(), simulation=sim.tolist(),
                discrepancy=disc.tolist(), total=(sim+disc).tolist())


def check_packet(p, hall, dimension=4):
    y = np.asarray(p["values"][:dimension], dtype=float)
    bookings = p["booked"]
    if (p["observed_at"] > p["origin"] or p["available_at"] > p["issue"] or
            p["origin"] != hall.cut or p["issue"] < p["origin"]):
        raise ValueError("A measurement is outside the two-clock information set")
    if (y.shape != (dimension,) or not np.all(np.isfinite(y)) or min(y) < 0 or
            type(p["total"]) != int or len(bookings) != 2 or
            any(type(v) != int or v < 0 for v in bookings) or sum(bookings) > p["total"]):
        raise ValueError("Invalid observed counts or advance commitments")
    return y


class ConsistencySet:
    def __init__(self, hall, covariance, dimension, spec):
        self.hall, self.dim, self.spec = hall, dimension, spec
        self.chol = np.linalg.cholesky(np.asarray(covariance)[:dimension, :dimension])
        self.tau = float(np.sqrt(chi2.ppf(1-spec["alpha"], dimension)))
        self.A = np.linalg.solve(self.chol, hall.H[:dimension]@hall.expand)
        self.G = hall.constraints@hall.expand
        self.range = [(0., hall.maximum)]*self.A.shape[1]

    def distance(self, observation, y):
        return float(np.linalg.norm(np.linalg.solve(self.chol, np.asarray(observation)[:self.dim]-y[:self.dim])))

    def project(self, y):
        target = np.linalg.solve(self.chol, y[:self.dim]-self.hall.intercept[:self.dim])
        fit = lsq_linear(self.A, target, bounds=(0, self.hall.maximum), tol=1e-12, method="bvls")
        x = fit.x
        b = self.hall.bounds
        if np.max(self.G@x-b) > 1e-8:
            def objective(v):
                err = self.A@v-target
                return float(err@err/2), self.A.T@err
            con = LinearConstraint(self.G, -np.inf, b)
            fit = minimize(objective, np.zeros_like(x), jac=True, bounds=self.range, constraints=[con],
                           method="SLSQP", options=dict(ftol=1e-12, maxiter=500))
            x = fit.x
        residual = self.A@x-target
        q = float(residual@residual)
        grad = 2*self.A.T@residual
        # Convex first-order lower bound certifies the minimum independently of the optimizer's status.
        lp = linprog(grad, A_ub=self.G, b_ub=b, bounds=self.range, method="highs")
        if not lp.success or not self.hall.physical(self.hall.expand@x):
            raise ArithmeticError("Continuous projection lacks a physical primal or dual witness")
        lower = max(0., min(q, q+lp.fun-grad@x))
        if q-lower > 1e-5*max(1., q):
            raise ArithmeticError("Unresolved minimum; cannot classify this task as anomalous")
        lam = max(1., np.sqrt(q)/self.tau)
        if lam <= 1+1e-9:
            status, effective = "nominal", 1.
        elif lam <= self.spec["lambda_max"]+1e-9:
            status, effective = "relaxed", float(self.spec["gamma"]*lam)
        else:
            status, effective = "severe_mismatch", None
        return x, target, dict(status=status, lambda_star=float(lam), lambda_effective=effective,
                               minimum_squared=q, lower_bound_squared=lower)

    def sample(self, packet, seed):
        y = check_packet(packet, self.hall, self.dim)
        centre, target, gate = self.project(y)
        if gate["lambda_effective"] is None:
            return dict(**gate, worlds=[], proposals=0)
        hall = self.hall
        radius = gate["lambda_effective"]*self.tau
        r0 = self.A@centre-target
        slack = np.maximum(0., hall.bounds-self.G@centre)
        points = qmc.Sobol(len(centre)+3, scramble=True, seed=seed).random_base2(self.spec["sobol_power"])
        worlds, seen = [], set()
        lo, hi = packet["booked"][0], packet["total"]-packet["booked"][1]
        for attempts, u in enumerate(points, 1):
            direction = hall.maximum*u[:len(centre)]-centre
            g = self.G@direction
            outward = g > 1e-10
            scale = min(1., float(np.min(slack[outward]/g[outward], initial=1.)))
            dr = self.A@direction
            a, b = float(dr@dr), float(r0@dr)
            if a > 1e-15:
                scale = min(scale, (-b+np.sqrt(max(0., b*b+a*(radius**2-r0@r0))))/a)
            rates = centre + max(0.,scale)*u[-3]**(1/len(centre))*direction
            # Cumulative rounding preserves nonnegative integer releases and bounds cumulative error by half a person.
            profile = np.diff(np.r_[0, np.floor(np.cumsum(hall.expand@rates)+0.5)]).astype(int)
            if not hall.physical(profile):
                continue
            observed = hall.observation(profile)
            distance = self.distance(observed, y)
            if distance > radius+1e-8:
                continue
            share = lo+(hi-lo)*u[-2]
            split = int(np.floor(share+0.5))
            dwell = int(np.floor(hall.dwell[0]+(hall.dwell[1]-hall.dwell[0]+1)*u[-1]))
            state = hall.state(profile)
            if state["idle"] < packet["total"]*hall.future_window:
                continue
            signature = tuple(profile)
            if signature in seen:
                continue
            seen.add(signature)
            worlds.append(dict(history_bins=rates.tolist(), history_rates=profile.tolist(), state=state,
                predicted=observed.tolist(), distance=distance, history_digest=hashlib.sha256(profile.astype("<i4").tobytes()).hexdigest(),
                intent_continuous_a=float(share), intent_rates=[split, packet["total"]-split], dwell_s=dwell,
                initial_external_queue=[0,0], external_arrivals=hall.external, downstream="open_portals"))
            if len(worlds) == self.spec["pool_size"]:
                break
        return dict(**gate, worlds=worlds, proposals=attempts, sample_shortfall=self.spec["pool_size"]-len(worlds))
