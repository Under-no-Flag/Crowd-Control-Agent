"""Experimental FIFO at an existing directional connection entrance."""


APPROACH_M = 2.0


class DirectedFifo:
    """Hold unselected walkers in place and let the engine move one head at a time.

    Manual control freezes positions without replacing underlying native tasks.
    The caller still closes the physical gate in red phases and exhausted seconds.
    Approach membership is diagnostic and does not assert a formal B catchment.
    """

    def __init__(self, upstream_id, gate_id, approach_m=APPROACH_M):
        self.upstream_id = str(upstream_id)
        self.gate_id = gate_id
        self.approach_m = approach_m
        self.waiting = {}
        self.held = set()
        self.authorized = None
        self.arrivals = []
        self.crossings = []
        self.unissued_crossings = []

    def _hold(self, aid, agent):
        if aid not in self.held:
            agent.assume_control()
            # Overlap correction can otherwise move a stationary walker onto an open link.
            agent.disallow_adjustment()
            self.held.add(aid)

    def _release(self, aid, agent):
        if aid in self.held:
            agent.allow_adjustment()
            agent.release_control()
            self.held.remove(aid)

    def apply(self, frame, live, allowance, used):
        """Return whether the native gate may open in this frame."""
        self.authorized = None
        if allowance is None:
            for aid in sorted(self.held & live.keys()):
                self._release(aid, live[aid])
            self.held.clear()
            self.waiting.clear()
            return True

        for aid in sorted(self.held - self.waiting.keys()):
            if aid in live:
                self._release(aid, live[aid])
            else:
                self.held.remove(aid)
        for aid in list(self.waiting):
            if aid not in live or str(live[aid].get_current_floor_id()) != self.upstream_id:
                if aid in live:
                    self._release(aid, live[aid])
                else:
                    self.held.discard(aid)
                del self.waiting[aid]

        arrivals = []
        for aid, agent in live.items():
            if aid in self.waiting or str(agent.get_current_floor_id()) != self.upstream_id:
                continue
            if (agent.has_target_waypoint() and agent.get_target_waypoint_id() == self.gate_id
                    and agent.has_path_to_target_waypoint()):
                distance = agent.get_distance_to_target_waypoint()
                if 0 <= distance <= self.approach_m:
                    arrivals.append((distance, aid))
        for distance, aid in sorted(arrivals):
            self.waiting[aid] = frame
            self.arrivals.append({"frame": frame, "agent": aid, "distance_m": float(distance)})

        if used < allowance:
            self.authorized = next(iter(self.waiting), None)
        for aid in self.waiting:
            if aid == self.authorized:
                self._release(aid, live[aid])
            else:
                self._hold(aid, live[aid])
        return self.authorized is not None

    def observe_entry(self, frame, aid):
        """Compare an actual transition with the admission permission for its frame."""
        entry = {"frame": frame, "agent": aid, "authorized": aid == self.authorized}
        self.crossings.append(entry)
        if aid != self.authorized:
            self.unissued_crossings.append(entry)
        else:
            self.authorized = None
        self.waiting.pop(aid, None)

    def finish(self):
        return {"approach_capture_m": self.approach_m, "arrivals": self.arrivals, "crossings": self.crossings,
                "unissued_crossings": self.unissued_crossings, "held_at_end": sorted(self.held)}
