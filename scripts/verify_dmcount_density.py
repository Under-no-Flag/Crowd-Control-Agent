"""Verify the paired spatial intervention and native projection round trips."""
import collections
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree
from hybrid_geometry import ROOT, HybridGeometry


def main():
    cfg = json.loads((ROOT/'config/dmcount_density_placement.json').read_text())
    out, base = ROOT/cfg['output_directory'], ROOT/cfg['baseline_directory']
    s = json.loads((out/'spatial_sampling_report.json').read_text())
    assert s['protocol'] == cfg
    assert s['protocol_sha256'] == hashlib.sha256((ROOT/'config/dmcount_density_placement.json').read_bytes()).hexdigest()
    for name, digest in s['baseline_hashes_unchanged'].items():
        assert hashlib.sha256((base/name).read_bytes()).hexdigest() == digest, name
    old = json.loads((base/'state_ensemble.json').read_text())['samples']
    new = json.loads((out/'state_ensemble.json').read_text())['samples']
    assert len(old) == len(new) == 20
    changed = 0
    for a, b in zip(old, new):
        assert a['group_counts'] == b['group_counts'] and a['group_direction_mixtures'] == b['group_direction_mixtures']
        for x, y in zip(a['agents'], b['agents']):
            assert x['estimated_id'] == y['estimated_id'] and x['goal'] == y['goal']
            assert x['ownership_region'] == y['ownership_region']
            assert np.array_equal(np.array(x['velocity_mps'])[[0, 2]], np.array(y['velocity_mps'])[[0, 2]])
            if x['source_kind'] == 'observed_individual':
                assert x == y
            else:
                changed += int(x['position_m'] != y['position_m'])
    h = HybridGeometry()
    native = json.loads((out/'injection_report.json').read_text())
    assert native['success']
    checks = {c['estimated_id']: c for c in native['estimated']['checks']}
    pixel_errors = []
    wanted, actual = collections.Counter(), collections.Counter()
    for a in new[0]['agents']:
        c = checks[a['estimated_id']]
        wanted[a['ownership_region']] += 1
        rid = h.owner(c['position'])
        assert rid == a['ownership_region'] and h.visible(c['position']), a['estimated_id']
        actual[rid] += 1
        if a['source_kind'] == 'anonymous_group_sample':
            uv, _ = h.project(c['position'])
            pixel_errors.append(float(np.linalg.norm(uv-a['density_source_pixel'])))
    assert wanted == actual and max(pixel_errors) < .02
    P = [c['position'] for c in checks.values()]
    minimum = float(cKDTree(P).query(P, k=2)[0][:, 1].min())
    assert minimum >= .45-1e-5
    report = dict(success=True, reference_truth_read=False, baseline_hashes_unchanged=True,
                  all_twenty_samples_paired_motion_and_counts=True, changed_anonymous_positions=changed,
                  native_initial_population=len(checks), native_observed_support_population=sum(actual.values()),
                  native_roi_counts_equal_requested=True, native_minimum_body_distance_m=minimum,
                  native_head_ray_round_trip_max_error_px=max(pixel_errors),
                  native_head_ray_round_trip_mean_error_px=float(np.mean(pixel_errors)),
                  native_floor_y_calibration=s['native_floor_y_calibration'],
                  future_or_unavailable_density_ignored=s['future_or_unavailable_density_ignored'])
    (out/'density_verification.json').write_text(json.dumps(report, indent=2))
    print('DENSITY_NATIVE_VERIFIED', json.dumps(report))


if __name__ == '__main__':
    main()
