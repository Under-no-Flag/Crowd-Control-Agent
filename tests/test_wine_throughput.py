"""Timing and isolation tests. No native process or network access."""
from pathlib import Path

import pytest

from crowd_control_agent.cli import main
from crowd_control_agent.orchestration import urban_wine
from crowd_control_agent.orchestration import wine_throughput as bench
from crowd_control_agent.provenance import read


def test_default_wine_drive(monkeypatch):
    monkeypatch.delenv("CROWD_CONTROL_WINE_DRIVES", raising=False)
    path = Path("/mnt/data/people.mmdb")
    assert bench.win(path) == "Z:" + str(path.resolve()).replace("/", "\\")
    assert bench.posix_from_win(r"Z:\mnt\data\people.mmdb") == path


def test_wine_drive_round_trip(monkeypatch):
    root = "/media/administrator/本地磁盘"
    monkeypatch.setenv("CROWD_CONTROL_WINE_DRIVES", f"M={root}")
    monkeypatch.setattr(urban_wine, "WINE", True)
    path = Path(root) / "cca_nb/a/people.mmdb"
    mapped = r"M:\cca_nb\a\people.mmdb"
    assert bench.win(path) == mapped
    assert bench.posix_from_win(mapped) == urban_wine.host_path(mapped) == path
    assert urban_wine.wine_job({"folder": mapped, "model": root + "/model.mm"}) == {
        "folder": mapped, "model": r"M:\model.mm"}


def test_wine_drive_mount_boundaries(monkeypatch):
    monkeypatch.setenv("CROWD_CONTROL_WINE_DRIVES", "M=/mnt/data; n:= /mnt/data/sub/ ")
    assert bench.win("/mnt/data/sub") == "N:\\"
    assert bench.win("/mnt/data/sub/a") == r"N:\a"
    assert bench.win("/mnt/data/subdir") == r"M:\subdir"
    assert bench.posix_from_win("n:/a") == Path("/mnt/data/sub/a")
    assert bench.posix_from_win("X:/a") == Path("X:/a")


@pytest.mark.parametrize("letter", ["Z", "é", "AA"])
def test_invalid_wine_drive(monkeypatch, letter):
    monkeypatch.setenv("CROWD_CONTROL_WINE_DRIVES", f"{letter}=/mnt/data")
    with pytest.raises(ValueError, match="CROWD_CONTROL_WINE_DRIVES"):
        bench.win("/mnt/data")


def test_throughput_plan_and_platform_guard(tmp_path, monkeypatch, capsys):
    main(["plan", "--preset", "itaewon_wine_throughput"])
    assert "wine_native_throughput" in capsys.readouterr().out
    monkeypatch.setattr(bench.sys, "platform", "win32")
    with pytest.raises(ValueError, match="Linux"):
        bench.run(tmp_path, {})


def test_preset_rejects_invalid_trial():
    preset = read(Path("config/experiments/presets/itaewon_wine_throughput.json"))
    for change in ({"threads": 0}, {"groups": 9}, {"workers": True}, {"slots": 2}, {"workers": 7}):
        with pytest.raises(ValueError):
            bench.validate(dict(preset, trials=[{**preset["trials"][0], **change}]))


def sample():
    keys = [str(i) for i in range(12)]
    trial = dict(workers=6, threads=2, groups=2)
    rows, local = [], {}
    for i, key in enumerate(keys):
        group = i // 6
        start = group*10**9
        rows.append(dict(key=key, started_unix_ns=start, finished_unix_ns=start+10**9,
                         threads=2, exit_code=0, exit_errors=0, max_mass_residual=0,
                         seed=group, roster_sha256="r", preissue_state_sha256="p",
                         public_observation_sha256="o"))
        before = (group*10000 + i%6//2)*10**9
        local[key] = dict(threads=8, started_unix_ns=before, finished_unix_ns=before+10**9)
    return dict(trial=trial, records=rows, wall_s=2.5, **bench.summary(rows)), trial, keys, local


def test_rates_use_real_makespan_and_exclude_local_intergroup_gap():
    report = bench.compare_trial(*sample())
    assert report["local_group_seconds"] == 6
    assert report["branches_per_hour"] == 21600
    assert report["checked_per_hour"] == 17280
    assert report["mean_concurrency"] == 6
    assert report["rate_ratio"] == 3
    assert report["paired_prefix_groups"] == 2


@pytest.mark.parametrize("change", [{"key": "1"}, {"exit_errors": 1}, {"exit_code": 1},
                                    {"max_mass_residual": 1}, {"threads": 1}, {"finished_unix_ns": 0}])
def test_bad_trial_not_counted(change):
    args = sample()
    args[0]["records"][0].update(change)
    with pytest.raises(ValueError):
        bench.compare_trial(*args)


def test_different_prefix_is_visible():
    args = sample()
    args[0]["records"][0]["preissue_state_sha256"] = "other"
    assert bench.compare_trial(*args)["paired_prefix_groups"] == 1

def test_affinity_trial_requires_disjoint_cpus_while_running():
    data, trial, keys, local = sample()
    trial.update(threads=1, pin_main=True)
    for i, row in enumerate(data["records"]):
        row.update(threads=1, affinity={"cpu": i%6, "samples": 5, "last_mask": [i%6]})
    assert bench.compare_trial(data, trial, keys, local)["mean_concurrency"] == 6
    data["records"][1]["affinity"] = data["records"][0]["affinity"]
    with pytest.raises(ValueError, match="Overlapping CPU"):
        bench.compare_trial(data, trial, keys, local)


def test_rejects_pin_with_multiple_threads():
    preset = read(Path("config/experiments/presets/itaewon_wine_throughput.json"))
    preset["trials"][0]["pin_main"] = True
    with pytest.raises(ValueError, match="single-thread"):
        bench.validate(preset)
