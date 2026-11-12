"""Image-mass-conditioned positions, with baseline counts and motion held fixed.

No neural network, reference trajectories, hidden destinations or future input.
Sample image mass first, then ray-intersect head-offset walkable surfaces. This
pushforward automatically accounts for perspective; pixel mass is not m^-2.
"""
import collections
import copy
import hashlib
import json
import shutil
from pathlib import Path

import numpy as np
from shapely.geometry import Point

from hybrid_geometry import HybridGeometry, ROOT
from platform_geometry import Geometry


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def latest_density_record(records, issue_time):
    eligible = [r for r in records if r['observed_at_s'] <= issue_time + 1e-6
                and r['available_at_s'] <= issue_time + 1e-6 and r.get('success')]
    row = max(eligible, key=lambda r: r['observed_at_s'])
    assert abs(row['observed_at_s'] - issue_time) < 1e-6
    return row


class DensityPlacement:
    def __init__(self, h, record, cfg):
        self.h = h
        self.cfg = cfg
        path = Path(record['density_file'])
        assert sha(path) == record['density_sha256']
        with np.load(path, allow_pickle=False) as f:
            self.mass = f['count_mass'].astype(np.float64)
            self.stride = int(f['stride'])
        assert self.stride == 8 and self.mass.shape == (270, 480)
        assert np.isfinite(self.mass).all() and (self.mass >= 0).all()
        # Stored Blender rotation is rounded float32; use its true inverse for
        # a numerically exact round trip rather than assuming R^-1 == R.T.
        self.invR = np.linalg.inv(h.R)
        self.origin = -self.invR @ h.t
        self.invK = np.linalg.inv(h.K)
        # Native floors flatten the visual mesh. Reuse calibration-only SDK
        # measurements from the baseline, never reference pedestrian locations.
        baseline_injection = json.loads((ROOT/'artifacts/platform_dmcount/injection_report.json').read_text())
        self.native_floor_y = {}
        for name in ['MainPlatform', 'Platform34Raised']:
            heights = [a['position'][1] for a in baseline_injection['estimated']['checks'] if a['actual_surface'] == name]
            assert heights and max(heights)-min(heights) < 1e-5
            self.native_floor_y[name] = float(np.median(heights))
        self.native_geometry = Geometry()
        for name, height in self.native_floor_y.items():
            self.native_geometry.tri[self.native_geometry.surface_ids[name], :, 1] = height
        self.native_geometry.a = self.native_geometry.tri[:, 0]
        self.native_geometry.e1 = self.native_geometry.tri[:, 1]-self.native_geometry.a
        self.native_geometry.e2 = self.native_geometry.tri[:, 2]-self.native_geometry.a
        self.safe = {name: poly.buffer(-cfg['sampler_body_wall_clearance_m'])
                     for name, poly in h.g.polygons.items()}
        for name in ['MainPlatform', 'Platform34Raised']:
            for stair, poly in h.g.polygons.items():
                if stair.startswith('Stair'):
                    self.safe[name] = self.safe[name].difference(poly.buffer(cfg['sampling_floor_stair_clearance_m']))
        self.proposals = {}
        support = json.loads((ROOT/'artifacts/platform_dmcount/region_support.json').read_text())
        self.area_proposals = {}
        for rid, region in support.items():
            weights = np.array([cell['area_m2'] for cell in region['cells']])
            self.area_proposals[rid] = (np.cumsum(weights/weights.sum()) if weights.sum() else np.array([]), region['cells'])
        for r in range(4):
            for c in range(8):
                x0, x1 = h.xe[c:c+2]
                y0, y1 = h.ye[r:r+2]
                yy, xx = np.indices(self.mass.shape)
                lo_x = np.maximum(xx*self.stride, x0)
                hi_x = np.minimum((xx+1)*self.stride, x1)
                lo_y = np.maximum(yy*self.stride, y0)
                hi_y = np.minimum((yy+1)*self.stride, y1)
                weight = self.mass*np.maximum(hi_x-lo_x, 0)*np.maximum(hi_y-lo_y, 0)/self.stride**2
                keep = weight > 0
                w = weight[keep]
                self.proposals[f'roi_{r}_{c}'] = (
                    np.cumsum(w/w.sum()) if w.sum() else np.array([]),
                    np.column_stack([lo_x[keep], hi_x[keep], lo_y[keep], hi_y[keep]]))

    def legal_candidates(self, uv, rid):
        direction = self.invR @ (self.invK @ [uv[0], uv[1], 1.])
        result = []
        for name, native_p, tri in self.native_geometry.candidates(self.origin, direction, self.cfg['head_anchor_m']):
            hit = self.h.g.on_surface(name, native_p[0], native_p[2])
            if hit is None:
                continue
            p, tri = hit
            if not self.safe[name].covers(Point(p[0], p[2])):
                continue
            if name.startswith('Stair'):
                row = self.h.g.rows[name]
                if min(abs(p[1]-row['low_m']), abs(p[1]-row['high_m'])) < self.cfg['sampling_stair_end_height_margin_m']:
                    continue
            if self.h.owner(p) != rid or not self.h.visible(p) or self.h.owner(native_p) != rid or not self.h.visible(native_p):
                continue
            projected, _ = self.h.project(native_p)
            assert np.linalg.norm(projected-uv) < 1e-5
            result.append((name, p, tri))
        return result

    def propose_area(self, rid, rng):
        cumulative, cells = self.area_proposals[rid]
        if not len(cumulative):
            return None, []
        cell = cells[min(int(np.searchsorted(cumulative, rng.random())), len(cells)-1)]
        x, y, z = cell['centre']
        q = [x+rng.uniform(-cell['half_width'], cell['half_width']), y, z+rng.uniform(-cell['half_width'], cell['half_width'])]
        hit = self.h.g.on_surface(cell['surface'], q[0], q[2])
        if hit is None:
            return None, []
        p, tri = hit
        native_p = p.copy()
        if cell['surface'] in self.native_floor_y:
            native_p[1] = self.native_floor_y[cell['surface']]
        uv, _ = self.h.project(native_p)
        candidates = [a for a in self.legal_candidates(uv, rid) if a[0] == cell['surface']]
        return uv, candidates

    def propose(self, rid, rng):
        cumulative, bounds = self.proposals[rid]
        if not len(cumulative):
            raise RuntimeError('No positive DM-Count mass in '+rid)
        k = min(int(np.searchsorted(cumulative, rng.random())), len(cumulative)-1)
        x0, x1, y0, y1 = bounds[k]
        uv = np.array([rng.uniform(x0, x1), rng.uniform(y0, y1)])
        candidates = self.legal_candidates(uv, rid)
        return uv, candidates


def main():
    protocol_path = ROOT/'config/dmcount_density_placement.json'
    protocol = json.loads(protocol_path.read_text())
    base = ROOT/protocol['baseline_directory']
    out = ROOT/protocol['output_directory']
    out.mkdir(parents=True, exist_ok=True)
    baseline_files = ['hybrid_initial_state.json', 'state_ensemble.json', 'injection_report.json', 'initialized_prediction.json', 'count_responses.jsonl',
                      'roi_definitions.json', 'region_support.json', 'count_report.json']
    original_hashes = {name: sha(base/name) for name in baseline_files}
    for name in ['count_responses.jsonl', 'roi_definitions.json', 'region_support.json', 'count_report.json']:
        shutil.copy2(base/name, out/name)
    state = json.loads((base/'hybrid_initial_state.json').read_text())
    ensemble = json.loads((base/'state_ensemble.json').read_text())
    cfg = state['protocol']
    assert state['state_time_s'] == protocol['state_time_s'] and state['camera_id'] == protocol['camera_id']
    records = list(map(json.loads, (base/'count_responses.jsonl').read_text().splitlines()))
    rec = latest_density_record(records, state['state_time_s'])
    # Test that unavailable/future records are ignored before accessing their payloads.
    poison = [dict(observed_at_s=90., available_at_s=90., success=True, density_file=None),
              dict(observed_at_s=89.8, available_at_s=90., success=True, density_file=None)]
    assert latest_density_record(records+poison, state['state_time_s']) == rec
    h = HybridGeometry()
    placement = DensityPlacement(h, rec, cfg)
    distance = cfg['minimum_body_distance_m']
    samples = []
    audit = []
    for original in ensemble['samples']:
        sample = copy.deepcopy(original)
        rng = np.random.default_rng(np.random.SeedSequence([protocol['position_seed'], sample['sample']]))
        occupied = collections.defaultdict(list)
        region_audit = collections.defaultdict(collections.Counter)

        def register(p):
            occupied[(int(np.floor(p[0]/distance)), int(np.floor(p[2]/distance)))].append(np.asarray(p))

        def separated(p):
            key = int(np.floor(p[0]/distance)), int(np.floor(p[2]/distance))
            return all(np.linalg.norm(p-q) >= distance for dx in [-1, 0, 1] for dz in [-1, 0, 1]
                       for q in occupied[(key[0]+dx, key[1]+dz)])

        for a in sample['agents']:
            if a['source_kind'] == 'observed_individual':
                register(a['position_m'])
        for a, old in zip(sample['agents'], original['agents']):
            if a['source_kind'] == 'observed_individual':
                assert a == old
                continue
            rid = a['ownership_region']
            counters = region_audit[rid]
            for _ in range(protocol['max_proposals_per_agent']):
                area_prior = rng.random() < protocol['legal_area_regularization_fraction']
                component = 'legal_area_regularization' if area_prior else 'dm_count_mass'
                counters[component+'_proposals'] += 1
                uv, candidates = placement.propose_area(rid, rng) if area_prior else placement.propose(rid, rng)
                if not candidates:
                    counters['no_legal_head_ray_intersection'] += 1
                    continue
                counters['multiple_surface_proposals'] += int(len(candidates) > 1)
                name, p, tri = candidates[int(rng.integers(len(candidates)))]
                if not separated(p):
                    counters['body_spacing_rejections'] += 1
                    continue
                break
            else:
                raise RuntimeError(f'Cannot retain regional count with density weights: {rid}, {a["estimated_id"]}; no uniform fallback')
            a['position_m'] = p.tolist()
            a['surface'] = name
            a['density_source_pixel'] = uv.tolist()
            a['spatial_proposal_component'] = component
            vx, _, vz = a['velocity_mps']
            normal = h.g.normals[tri]
            a['velocity_mps'][1] = float(-(normal[0]*vx+normal[2]*vz)/normal[1])
            assert a['goal'] == old['goal'] and np.array_equal(np.array(a['velocity_mps'])[[0, 2]], np.array(old['velocity_mps'])[[0, 2]])
            register(p)
            counters['accepted_agents'] += 1
            counters[component+'_accepted'] += 1
        assert sample['group_counts'] == original['group_counts']
        samples.append(sample)
        audit.append(dict(sample=sample['sample'], regions={k: dict(v) for k, v in region_audit.items()}))
        print('DENSITY_WEIGHTED_SAMPLE', sample['sample'], len(sample['agents']), flush=True)
    for g in state['groups']:
        g['position_detail_source'] = 'DM-Count image-mass-conditioned camera rays with explicit 5% legal-area regularization, legal surfaces and body-spacing rejection; not individual identity recovery'
    state['spatial_initialization'] = dict(protocol=protocol, density_file=rec['density_file'], density_sha256=rec['density_sha256'],
                                         observed_at_s=rec['observed_at_s'], available_at_s=rec['available_at_s'],
                                         baseline_state_sha256=original_hashes['hybrid_initial_state.json'], baseline_ensemble_sha256=original_hashes['state_ensemble.json'])
    (out/'hybrid_initial_state.json').write_text(json.dumps(state, indent=2))
    ensemble.update(samples=samples, note='Density-weighted anonymous positions with explicit 5% legal-area proposal mixture; baseline counts, observed individuals, horizontal motion and goals held fixed. Vertical velocity follows chosen surface. No adaptive uniform fallback. Not calibrated intervals.')
    (out/'state_ensemble.json').write_text(json.dumps(ensemble, indent=2))
    agents = [dict(estimated_id=a['estimated_id'], position_mean_m=a['position_m'], velocity_mean_mps=a['velocity_mps'],
                   surface=a['surface'], source_kind=a['source_kind'], ownership_region=a['ownership_region']) for a in samples[0]['agents']]
    estimated = dict(issue_time_s=state['state_time_s'], availability_model=cfg['availability_model'], scope='camera_02_hybrid_observed_support',
                     coverage_status='partial', unobserved_population=None, agents=agents, goals=state['goals'], protocol=cfg,
                     provenance=dict(reference_truth_read=False, authoritative_state='hybrid_initial_state.json', anonymous_positions_are_samples=True,
                                     spatial_source='dm-count image mass pushforward', density_sha256=rec['density_sha256']))
    (out/'estimated_state.json').write_text(json.dumps(estimated, indent=2))
    assert original_hashes == {name: sha(base/name) for name in baseline_files}
    report = dict(success=True, reference_truth_read=False, protocol=protocol, protocol_sha256=sha(protocol_path),
                  density_sha256=rec['density_sha256'], baseline_hashes_unchanged=original_hashes, samples=audit,
                  counts_individuals_horizontal_motion_and_goals_preserved=True, future_or_unavailable_density_ignored=True,
                  uniform_fallback_applied=False, native_floor_y_calibration=placement.native_floor_y,
                  ambiguity_prior='Uniform over legal surface intersections; not observed floor membership',
                  rejection_note='Geometry and spacing condition the raw mass. False-positive mass is not subtracted; fixed regional budgets are retained.')
    (out/'spatial_sampling_report.json').write_text(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
