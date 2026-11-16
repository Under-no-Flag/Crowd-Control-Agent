"""Extract a causal state snapshot and separate hidden destination truth."""
import argparse
import csv
import json
from pathlib import Path

parser=argparse.ArgumentParser()
parser.add_argument('--time',type=float,default=80)
parser.add_argument('--directory',type=Path,default=Path(__file__).resolve().parents[1]/'artifacts/bund_reference')
args=parser.parse_args()
latest={}; latest_t=None
with (args.directory/'trajectories.csv').open(newline='') as stream:
    for r in csv.DictReader(stream):
        t=float(r['time_s'])
        if t>args.time+1e-6:break
        if t!=latest_t:latest={};latest_t=t
        latest[int(r['agent_id'])]=r
if latest_t is None:raise RuntimeError('No frame available at or before issue time')
agents=[];hidden=[]
for aid,r in latest.items():
    agents.append(dict(agent_id=aid,position_m=[float(r[k]) for k in ['x_m','y_m','z_m']],velocity_mps=[float(r[k]) for k in ['vx_mps','vy_mps','vz_mps']],speed_mps=float(r['speed_mps']),surface=r['floor'],destination_posterior=None,destination_observed=False))
    hidden.append(dict(agent_id=aid,initial_goal=r.get('intended_final_goal',r['initial_goal']),current_goal=r['current_goal'],desired_speed_mps=float(r['desired_speed_mps'])))
metadata=dict(issue_time_s=args.time,observation_time_s=latest_t,available_at_s=latest_t,coordinate_system='MassMotion local metres; Y up; horizontal X,Z',source='synthetic_reference_sdk_truth',video_detection_implemented=False)
for name,data in [('initial_state',dict(metadata=metadata,agents=agents)),('hidden_truth',dict(metadata=metadata,agents=hidden))]:
    (args.directory/(name+'.json')).write_text(json.dumps(data,indent=2),encoding='utf8')
print('Snapshot',latest_t,'agents',len(agents))
