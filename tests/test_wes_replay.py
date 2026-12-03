from crowd_control_agent.analysis.wes_replay import component, paired_summary


def test_short_spike_does_not_inherit_the_long_episode_in_its_cell():
    result = component("bridge", 20, [30, 20]+[21]*10+[20], start=60, dwell=10)
    assert (result["wes"], result["gated"]) == (50, 5)
    assert (result["peak_second"], result["peak_episode_s"], result["longest_s"], result["total_s"]) == (60, 1, 10, 11)


def test_pair_tasks_before_tail_and_keep_incomplete_history_in_bound():
    rows = []
    for history, action, base in [("h01", (0, 100), (10, 30)), ("h02", (0, 0), (0, 0)),
                                  ("h03", (60, None), (10, 40))]:
        for order, (x, y) in enumerate(zip(action, base)):
            rows.append(dict(history=history, order=order, wes=x, wes_high=x, gated=x,
                             usual_wes=y, usual_wes_high=y, usual_gated=y))
    result = paired_summary(rows)
    assert (result["registered"], result["paired"], result["worse"]) == (3, 2, 1)
    assert result["action"] == dict(mean=25, p95=47.5, max=50)
    assert result["tasks"][2]["wes"] is None
    assert result["tasks"][2]["wes_lower"] == 30
