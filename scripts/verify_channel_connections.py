"""Audit actual 2--10 passage traversal from the native run and saved CSV."""
import argparse
import csv
import hashlib
import json
import math
import sqlite3
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument('--directory', type=Path, default=ROOT/'artifacts/bund_reference')
args = parser.parse_args()
out = args.directory.resolve()
load = lambda p: json.loads(p.read_text(encoding='utf-8'))
cfg = load(ROOT/'config/bund_reference.json')
network = load(Path(cfg['network_layout']))
run = load(out/'run_report.json')
build = load(out/'build_report.json')
assert build['success'] and run['success'], (build.get('error'), run)
assert all(int((out/(stage+'_exit_code.txt')).read_text().strip()) == 0 for stage in ['build','run'])
assert run['native_done'] and run['time_s'] == cfg['duration']
assert not run['issues'], run['issues']
assert run['all_channels_02_10_both_directions']
assert run['created'] == sum(r['count'] for r in cfg['routes'])
assert run['exit_status_counts'].get('error', 0) == 0
execution_cfg=load(out/'effective_config.json')['configuration']
simulation_settings=lambda c:{k:v for k,v in c.items() if k not in ['cameras','camera_setup_provenance']}
assert simulation_settings(execution_cfg) == simulation_settings(cfg)
assert {(r['channel_id'],r['direction']) for r in run['channel_checks']} == {(c,d) for c in range(2,11) for d in ['up','down']}
assert all(r['expected'] == r['observed'] == r['crossed'] == r['successful_exits'] for r in run['channel_checks'])

def canonical(node):
    return (node.tag, sorted(node.attrib.items()), (node.text or '').strip(), [canonical(c) for c in node])

original = ET.parse(cfg['source_project']).getroot().find('Objects')
built = ET.parse(out/'bund_reference.mm').getroot().find('Objects')
replay_tree = ET.parse(out/'bund_reference_replay.mm')
replay = replay_tree.getroot().find('Objects')
modified = set(network['revision']['modified_original_objects'])
preserved = [ob for ob in original if ob.tag not in modified]
assert all(canonical(ob) == canonical(built.find(ob.tag)) for ob in preserved)
assert all(canonical(ob) != canonical(built.find(ob.tag)) for ob in original if ob.tag in modified)
assert all(canonical(ob) == canonical(replay.find(ob.tag)) for ob in built)
assert all(built.find(n) is not None for n in network['revision']['added_objects'])
db_paths = [e.get('v') for e in replay.iter('Data') if (e.get('v') or '').lower().endswith('.mmdb')]
assert str(out/'reference.mmdb').replace('\\','/').lower() in [p.replace('\\','/').lower() for p in db_paths], db_paths
with sqlite3.connect('file:'+str(out/'reference.mmdb').replace('\\','/')+'?mode=ro', uri=True) as db:
    assert db.execute('PRAGMA quick_check').fetchone()[0] == 'ok'

# Reconstruct ordered surface transitions independently from the saved CSV.
routes = {r['destination']:r for r in cfg['routes'] if r.get('channel_id') is not None}
tracks = {}
ids = set()
rows = 0
last = -1
for row in csv.DictReader((out/'trajectories.csv').open(newline='')):
    t = float(row['time_s'])
    assert t >= last
    last = t
    assert all(math.isfinite(float(row[k])) for k in ['x_m','y_m','z_m','vx_mps','vy_mps','vz_mps','speed_mps'])
    assert float(row['speed_mps']) >= 0
    aid = row['agent_id']
    ids.add(aid)
    rows += 1
    if row['initial_goal'] not in routes:
        continue
    tr = tracks.setdefault(aid, dict(goal=row['initial_goal'], surfaces=[], first_y=float(row['y_m'])))
    if not tr['surfaces'] or tr['surfaces'][-1] != row['floor']:
        tr['surfaces'].append(row['floor'])
    tr['last_y'] = float(row['y_m'])
assert rows == run['trajectory_rows'] and len(ids) == run['created']
by_connection = {r['name']:r for r in network['connections']}
checks = []
for destination, route in routes.items():
    components = route.get('expected_connections', [route.get('expected_connection')])
    sequence = [cfg['portals'][route['origin']]['floor']]
    for name in components:
        conn = by_connection[name]
        other = (conn['upper_floor'] if sequence[-1] == conn['lower_floor'] else conn['lower_floor']) if 'lower_floor' in conn else cfg['portals'][destination]['floor']
        sequence.extend([name, other])
    group = [tr for tr in tracks.values() if tr['goal'] == destination]
    def passed(tr):
        cursor = iter(tr['surfaces'])
        ordered = all(any(got == want for got in cursor) for want in sequence)
        delta = tr['last_y'] - tr['first_y']
        return ordered and (delta > 2 if route['direction'] == 'up' else delta < -2)
    crossed = sum(passed(tr) for tr in group)
    assert crossed == len(group) == route['count'], (route['name'], crossed, len(group), sequence, group)
    checks.append(dict(channel_id=route['channel_id'], direction=route['direction'], expected=route['count'],
                       csv_observed=len(group), csv_passed=crossed, ordered_surfaces=sequence,
                       height_change_range_m=[min(tr['last_y']-tr['first_y'] for tr in group), max(tr['last_y']-tr['first_y'] for tr in group)]))

before = ROOT/'artifacts/channel_connections_02_10/before/bund_reference.json'
if before.exists():
    old_cameras = {r['channel_id']:r for r in load(before)['cameras']}
    assert all(all(c[k] == old_cameras[c['channel_id']][k] for k in ['eye','target','up','vertical_fov_deg']) for c in cfg['cameras'] if c.get('channel_id') in old_cameras)

def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()

assert sha(Path(cfg['source_project'])) == '4087f2865136d700ec0b05037398ba4836d6245c4e9143f9f06d1ef2500acf39'
files = [Path(cfg['source_project']), ROOT/'config/bund_reference.json', Path(cfg['network_layout'])]
files += [out/n for n in ['bund_reference.mm','bund_reference_replay.mm','reference.mmdb','trajectories.csv','run_report.json']]
report = dict(success=True, massmotion_version='11.0.12.0', native_exit_codes=dict(build=0,run=0),
              source_objects_preserved=len(preserved), source_objects_revised=sorted(modified),
              added_objects=network['revision']['added_objects'], sqlite_quick_check='ok',
              duration_s=run['time_s'], created_agents=len(ids), trajectory_rows=rows,
              channel_cases=len(checks), channel_agent_traversals=len(tracks), channel_checks=checks,
              approved_camera_poses_preserved=True, replay_databases=db_paths,
              sha256={str(p):sha(p) for p in files},
              scope='Low-demand synthetic passage connectivity; not calibrated capacity or field validation')
(out/'channel_connections_verification.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
print(json.dumps({k:report[k] for k in ['success','created_agents','channel_cases','channel_agent_traversals','trajectory_rows']}))
