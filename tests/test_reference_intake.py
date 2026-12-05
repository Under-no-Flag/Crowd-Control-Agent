import pytest

from crowd_control_agent.experiments.single_scene_reference_intake import audit_unique, visible_fingerprint


def test_reference_fingerprint_checks_public_content_instead_of_history_name_or_row_order():
    def row(camera, time):
        return {"camera": camera, "observed_at": time, "available_at": time + 1, "occupancy_people": 2,
                "forward_crossings_people": 1, "reverse_crossings_people": 0}

    first, second, late = row("a", 3), row("b", 4), row("c", 10)
    key = visible_fingerprint([first, second], 10)
    assert visible_fingerprint([second, late, {**first, "history": "another-id"}], 10) == key
    assert visible_fingerprint([first, {**second, "occupancy_people": 3}], 10) != key
    with pytest.raises(ValueError, match="Invalid issued"):
        visible_fingerprint([first, first], 10)


def test_cross_split_recipe_reuse_is_detected_under_different_history_ids():
    rows = [{"id": "h1", "split": "calibration", "family": "parent"},
            {"id": "h2", "split": "validation", "family": "parent"}]
    with pytest.raises(ValueError, match="Duplicate family"):
        audit_unique(rows, ("id", "family"))
