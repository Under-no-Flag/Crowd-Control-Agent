"""Close out a completed directional-control supplement from saved evidence."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]


def load(path):
    return json.loads(path.read_text(encoding='utf8'))


def verify(base):
    manifest = load(base / 'manifest.json')
    protocol = manifest['effective_protocol']
    summary = load(base / 'supplement_evaluation.json')
    replay = load(base / 'replay_sdk_verification.json')
    visibility = load(base / 'visibility/report.json')
    assert summary['engineering_checks_pass']
    assert summary['all_histories_equal']
    assert replay['success'] and replay['simulation_runs_started'] == 0
    assert len(replay['projects']) == len(manifest['branches'])
    assert visibility['status'] == 'complete'
    assert len(visibility['branches']) == len(manifest['branches'])
    assert not list(base.glob('native_run_*.lock')), 'Native run still active'
    claims = list((base / 'run_claims').glob('*.json'))
    assert len(claims) <= manifest['native_run_limit']
    source_ok = all(hashlib.sha256((ROOT / n).read_bytes()).hexdigest() == h
                    for n, h in manifest['input_hashes'].items())
    assert source_ok, 'Frozen input drift'
    manual = load(ROOT / 'config/reference_camera_overrides.json')
    camera_source_ok = hashlib.sha256(Path(manual['source_project']).read_bytes()).hexdigest() == manual['source_sha256']
    assert camera_source_ok, 'User camera source project changed'
    rows = []
    processes = []
    for spec_path in manifest['branches']:
        spec = load(Path(spec_path))
        branch = Path(spec['output_dir'])
        observation = load(branch / 'observation_contract_check.json')
        assert observation['passed'] and observation['cameras'] == 23
        run = load(branch / 'run_report.json')
        process = load(branch / 'process_report.json')
        assert run['success'] and process['exit_code'] == 0
        assert 0 < run['cohort_size'] <= protocol['cohort_limit']
        processes.append(process)
        passages = load(branch / 'physical_passages.json')
        duration = protocol['controls'][spec['control_id']]['duration_s']
        # Use the common 360-second diagnostic interval also for the reference.
        window = max(c['duration_s'] for c in protocol['controls'].values())
        t0 = spec['t0_s']
        dt = 1 / load(branch / 'behavior_config.json')['frame_rate']
        entries = passages['entries']
        counts = {}
        for ch in protocol['routes']['allowed_channels']:
            counts[str(ch)] = {}
            for direction in ['up', 'down']:
                selected = [e for e in entries if e['channel'] == ch and e['direction'] == direction]
                counts[str(ch)][direction] = {
                    'before_cutoff': sum(e['t'] - dt + 1e-7 < t0 for e in selected),
                    'common_control_window': sum(t0 <= e['t'] - dt + 1e-7 < t0 + window for e in selected),
                    'after_common_window': sum(e['t'] - dt + 1e-7 >= t0 + window for e in selected),
                }
        rows.append(dict(scenario=spec['scenario_id'], control=spec['control_id'],
                         actual_control_duration_s=duration, diagnostic_window_s=window,
                         native_entries=counts))
    code_names = ['evaluate_paper_b_channels.py', 'paper_b_observations.py',
                  'paper_b_visibility_blender.py', 'verify_paper_b_observation_contract.py',
                  'verify_paper_b_replays_sdk.py', 'verify_paper_b_channels_closeout.py']
    snapshot = base / 'analysis_source_snapshot'
    snapshot.mkdir(exist_ok=True)
    hashes = {}
    for name in code_names:
        source = ROOT / 'scripts' / name
        hashes[name] = hashlib.sha256(source.read_bytes()).hexdigest()
        shutil.copy2(source, snapshot / name)
    report = dict(success=True, frozen_inputs_unchanged=source_ok, user_camera_project_unchanged=camera_source_ok,
                  completed_branches=len(processes), native_attempts_claimed=len(claims),
                  interrupted_attempts=len(list((base / 'run_claims').glob('interrupted_*.json'))),
                  native_attempt_limit=manifest['native_run_limit'],
                  readonly_reopen_started_simulations=replay['simulation_runs_started'],
                  total_completed_process_seconds=sum(p['elapsed_s'] for p in processes),
                  peak_process_gib_range=[min(p['peak_working_set_bytes'] for p in processes) / 2**30,
                                          max(p['peak_working_set_bytes'] for p in processes) / 2**30],
                  minimum_system_free_gib=min(p['minimum_free_memory_bytes'] for p in processes) / 2**30,
                  analysis_code_sha256=hashes,
                  independent_validation_complete=False)
    (base / 'directional_gate_audit.json').write_text(json.dumps(rows, indent=2), encoding='utf8')
    (base / 'closeout_verification.json').write_text(json.dumps(report, indent=2), encoding='utf8')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--experiment', required=True, type=Path)
    verify(parser.parse_args().experiment.resolve())
