from crowd_control_agent.simulation.urban_gate2_fifo import DirectedFifo


class Walker:
    def __init__(self, distance, *, floor="south", target="mouth"):
        self.distance = distance
        self.floor = floor
        self.target = target
        self.held = False
        self.adjustable = True
        self.reachable = True

    def get_current_floor_id(self):
        return self.floor

    def get_target_waypoint_id(self):
        return self.target

    def has_target_waypoint(self):
        return self.target is not None

    def get_distance_to_target_waypoint(self):
        assert self.reachable
        return self.distance

    def has_path_to_target_waypoint(self):
        return self.reachable

    def assume_control(self):
        self.held = True

    def release_control(self):
        self.held = False

    def disallow_adjustment(self):
        self.adjustable = False

    def allow_adjustment(self):
        self.adjustable = True


def test_fifo_separates_same_frame_walkers_respects_quota_and_restores_motion():
    queue = DirectedFifo("south", "mouth")
    live = {4: Walker(0.5), 5: Walker(0.6), 7: Walker(0.1, target="other")}
    assert not queue.apply(0, live, allowance=0, used=0)
    assert queue.held == {4, 5}
    assert not live[4].adjustable and not live[5].adjustable and live[7].adjustable
    assert queue.apply(1, live, allowance=1, used=0)
    assert queue.authorized == 4 and queue.held == {5}
    assert live[4].adjustable and not live[5].adjustable
    queue.observe_entry(1, 4)
    live[4].floor = "landing"
    live[6] = Walker(0.1)
    assert not queue.apply(2, live, allowance=1, used=1)
    assert queue.held == {5, 6}
    assert queue.apply(3, live, allowance=1, used=0)
    assert queue.authorized == 5
    assert not queue.apply(4, live, allowance=0, used=0)
    assert queue.held == {5, 6}
    assert queue.apply(5, live, allowance=None, used=0)
    assert all(not agent.held and agent.adjustable for agent in live.values())


def test_second_same_frame_crossing_is_reported_as_unissued():
    queue = DirectedFifo("south", "mouth")
    live = {1: Walker(0.2), 2: Walker(0.3)}
    assert queue.apply(0, live, allowance=2, used=0)
    queue.observe_entry(0, 1)
    queue.observe_entry(0, 2)
    assert queue.finish()["unissued_crossings"] == [{"frame": 0, "agent": 2, "authorized": False}]


def test_approach_with_a_waypoint_but_no_path_waits_for_native_recovery():
    queue = DirectedFifo("south", "mouth")
    walker = Walker(0.5)
    walker.reachable = False
    assert not queue.apply(0, {1: walker}, allowance=1, used=0)
    walker.reachable = True
    assert queue.apply(1, {1: walker}, allowance=1, used=0)
    assert queue.authorized == 1 and queue.arrivals[0]["frame"] == 1
