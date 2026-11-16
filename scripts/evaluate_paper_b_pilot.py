"""Independent native trajectory checks and four-branch development contrasts."""
import argparse
import csv
import hashlib
import json
import math
import sqlite3
from pathlib import Path
import numpy as np
from shapely.geometry import shape,Point,box
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]

def load(path):return json.loads(Path(path).read_text(encoding='utf8'))
def digest(value):return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def evaluate_branch(path,areas):
    spec=load(path);out=Path(spec['output_dir']);report=load(out/'run_report.json');process=load(out/'process_report.json')
    if process['exit_code'] or not report['success']:raise RuntimeError('Incomplete native run '+str(out))
    cfg=load(out/'behavior_config.json');windows=cfg['control_windows'];controlled=bool(windows)
    t0=spec['t0_s'];end=cfg['duration_s'];control_end=windows[0]['end_s'] if controlled else t0
    curves={};prev={};illegal=[];entries=[]
    history=hashlib.sha256();density_area={};regions={a['id']:(a['floor'],shape(a['geometry'])) for a in areas}
    last_time=None;state=None;cell_counts={};transitions=0
    def finish():
        if state is None:return
        densities=[]
        for (ix,iz),count in cell_counts.items():
            key=(ix,iz)
            if key not in density_area:density_area[key]=regions['R_platform_7_10'][1].intersection(box(ix*2,iz*2,ix*2+2,iz*2+2)).area
            area=density_area[key]
            if area>=1:densities.append(count/area)
        state['peak_grid_density_ge1m2']=max(densities,default=0)
        curves[last_time]=state.copy()
    with (out/'trajectories.csv').open(newline='') as stream:
        for row in csv.DictReader(stream):
            t=float(row['time_s']);aid=int(row['agent_id']);floor=row['floor'];old=prev.get(aid)
            if old=='LowerPromenade' and floor=='BC_Ramp07_1':
                entries.append(t)
                if controlled and t0<t<control_end-1e-7:illegal.append(dict(time=t,agent_id=aid))
            if old!=floor:transitions+=1
            prev[aid]=floor
            if t0-spec['history_s']<=t<=t0:
                history.update((','.join(row[k] for k in ['time_s','agent_id','x_m','y_m','z_m','vx_mps','vy_mps','vz_mps','floor'])+'\n').encode())
            if not t0<t<=end or abs(t-round(t))>1e-7:continue
            if last_time!=t:
                finish();last_time=t;state=dict(R_platform_7_10=0,Q_channel_7_lower=0,hold_channel_7=0,active=0);cell_counts={}
            state['active']+=1;x=float(row['x_m']);z=float(row['z_m']);point=Point(x,z)
            for name,(required_floor,polygon) in regions.items():
                if floor==required_floor and polygon.covers(point):
                    state[name]+=1
                    if name=='R_platform_7_10':
                        key=(math.floor(x/2),math.floor(z/2));cell_counts[key]=cell_counts.get(key,0)+1
            if row['stage']=='hold_channel' and row['selected_up_channel']=='7':state['hold_channel_7']+=1
    finish()
    times=sorted(curves)
    if times!=list(range(int(t0)+1,int(end)+1)):raise ValueError('Missing metric frames')
    events=load(out/'control_events.json')
    gate=[e for e in events if e['event']=='gate_mode' and e['channel']==7]
    gate_ok=any(e['time_s']==t0 and e['mode']=='down_only' for e in gate) and any(e['time_s']==control_end and e['mode']=='two_way' for e in gate) if controlled else all(e['mode']=='two_way' for e in gate)
    database=sqlite3.connect('file:'+str(out/'behavior.mmdb').replace('\\','/')+'?mode=ro',uri=True)
    db_ok=database.execute('pragma quick_check').fetchone()[0]=='ok';database.close()
    series={k:[curves[t][k] for t in times] for k in curves[times[0]]}
    metrics=dict(platform_mean_people=float(np.mean(series['R_platform_7_10'])),platform_peak_people=max(series['R_platform_7_10']),
                 lower_occupancy_mean=float(np.mean(series['Q_channel_7_lower'])),hold7_person_seconds=sum(series['hold_channel_7']),
                 hold7_peak=max(series['hold_channel_7']),hold7_at_end=series['hold_channel_7'][-1],
                 peak_density_people_m2=max(series['peak_grid_density_ge1m2']),active_at_end=report['active_at_end'],
                 channel7_up_entries_after_cutoff=sum(t0<t<=end for t in entries),
                 channel10_down_completions=sum(e['event']=='down_complete' and t0<e['time_s']<=end for e in events),
                 channel_choices_after_cutoff={str(ch):sum(e['event']=='channel_choice' and e['selected']==ch and t0<e['time_s']<=end for e in events) for ch in range(2,8)})
    result=dict(path=str(out),scenario=spec['scenario_id'],control=spec['control_id'],cohort=report['cohort_ids'],
                history_private_sha256=history.hexdigest(),prestate_sha256=digest(load(out/'private_prestate.json')),
                demand_sha256=digest(load(out/'external_demand.json')),metrics=metrics,
                checks=dict(database_ok=db_ok,gate_events_ok=gate_ok,illegal_up_entries=illegal,
                            population_conserved=report['created']==report['active_at_end']+sum(report['exits'].values()),
                            cohort_nonempty=report['cohort_size']>0),gate_events=gate,
                execution=dict(elapsed_s=process['elapsed_s'],peak_working_set_gib=process['peak_working_set_bytes']/2**30),
                t0_s=t0,control_end_s=control_end,times=times,series=series)
    (out/'pilot_evaluation.json').write_text(json.dumps(result,indent=2),encoding='utf8');return result

def main(base):
    manifest=load(base/'manifest.json');areas=load(base/'geometry/research_areas.json')['areas']
    results=[evaluate_branch(p,areas) for p in manifest['branches']]
    keyed={(r['scenario'],r['control']):r for r in results}
    comparisons={}
    for scenario in ['short','long']:
        a=keyed[scenario,'u0'];b=keyed[scenario,'u1']
        comparisons[scenario]=dict(common_prestate=a['prestate_sha256']==b['prestate_sha256'],
                                   common_demand=a['demand_sha256']==b['demand_sha256'],
                                   delta_platform_mean=b['metrics']['platform_mean_people']-a['metrics']['platform_mean_people'],
                                   delta_hold7_person_seconds=b['metrics']['hold7_person_seconds']-a['metrics']['hold7_person_seconds'])
    a=load(Path(keyed['short','u0']['path'])/'private_prestate.json');b=load(Path(keyed['long','u0']['path'])/'private_prestate.json')
    timer_differences=[]
    for aa,bb in zip(a['actors'],b['actors']):
        if aa.get('resume_s')!=bb.get('resume_s'):timer_differences.append(aa['id'])
        if aa['id'] in a['cohort']:aa.pop('resume_s',None);bb.pop('resume_s',None)
    matched_except_timers=a==b
    observation_files=[Path(r['path'])/'observation_bundle.json' for r in results]
    bundles=[load(p) for p in observation_files] if all(p.exists() for p in observation_files) else []
    observation_equal=bool(bundles) and len({digest(b) for b in bundles})==1
    visible_cohort=[]
    if bundles:
        visible_positions={tuple(row['position_m']) for row in bundles[0]['records'] if row['observed_at']==bundles[0]['state_time']}
        original=load(Path(keyed['short','u0']['path'])/'private_prestate.json')
        visible_cohort=[r['id'] for r in original['actors'] if r['id'] in original['cohort'] and tuple(r['position']) in visible_positions]
    d=comparisons['short']['delta_platform_mean']-comparisons['long']['delta_platform_mean']
    passed=all(all([r['checks']['database_ok'],r['checks']['gate_events_ok'],not r['checks']['illegal_up_entries'],r['checks']['population_conserved'],r['checks']['cohort_nonempty']]) for r in results)
    passed=passed and all(c['common_prestate'] and c['common_demand'] for c in comparisons.values()) and matched_except_timers and observation_equal
    report=dict(status='development_only',engineering_checks_pass=passed,all_native_histories_identical=len({r['history_private_sha256'] for r in results})==1,
                observation_bundles_identical=observation_equal,visible_sample_count=len(bundles[0]['records']) if bundles else None,
                cameras_checked=len(bundles[0]['camera_ids']) if bundles else 0,states_identical_except_planned_dwell=matched_except_timers,
                cohort_visible_at_cutoff_ids=visible_cohort,
                different_timer_ids=timer_differences,comparisons=comparisons,difference_of_effects_people=d,
                exceeds_proposed_2_person_threshold=abs(d)>2,independent_validation_complete=False,random_repeats_complete=False,
                interpretation='Single controlled world pair; no confidence interval or population-level conclusion.',
                branches=[{k:v for k,v in r.items() if k not in ['times','series']} for r in results])
    (base/'evaluation.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    fig,axs=plt.subplots(3,1,figsize=(12,10),sharex=True)
    for r in results:
        label=r['scenario']+' / '+r['control'];x=np.asarray(r['times'])-r['t0_s']
        axs[0].plot(x,r['series']['R_platform_7_10'],label=label,alpha=.8)
        axs[1].plot(x,r['series']['hold_channel_7'],label=label,alpha=.8)
    for scenario in ['short','long']:
        r0=keyed[scenario,'u0'];r1=keyed[scenario,'u1']
        axs[2].plot(np.asarray(r0['times'])-r0['t0_s'],np.asarray(r1['series']['R_platform_7_10'])-np.asarray(r0['series']['R_platform_7_10']),label=scenario+' effect (u1-u0)')
    u1=keyed['short','u1']
    for ax in axs:ax.axvspan(0,u1['control_end_s']-u1['t0_s'],color='grey',alpha=.1);ax.grid(alpha=.2);ax.legend()
    axs[0].set_ylabel('Platform occupants');axs[1].set_ylabel('Held at channel 7');axs[2].set_ylabel('Occupancy effect');axs[2].set_xlabel('Seconds after cutoff')
    fig.suptitle('Paper B development pilot: identical observation history, different remaining dwell')
    fig.tight_layout();fig.savefig(base/'four_branch_results.png',dpi=160);plt.close(fig)
    coverage_path=base/'visibility/coverage.json'
    if coverage_path.exists():
        coverage=load(coverage_path);pts=coverage['points'];pos=np.array([p['p'] for p in pts]);seen=np.array([p['visible_camera_count']>0 for p in pts])
        fig,axs=plt.subplots(1,2,figsize=(15,6))
        cameras=load(ROOT/'config/bund_reference.json')['cameras']
        for ax in axs:
            ax.scatter(pos[~seen,2],pos[~seen,0],s=1,color='#d1d5db',label='No camera at sampled point')
            ax.scatter(pos[seen,2],pos[seen,0],s=2,color='#0891b2',label='Visible in >=1 camera')
            for c in cameras:
                e=c['eye'];t=c['target'];ax.annotate('',xy=(t[2],t[0]),xytext=(e[2],e[0]),arrowprops=dict(arrowstyle='->',color='#be123c',lw=.7))
            ax.set_xlabel('MassMotion Z (m)');ax.set_ylabel('MassMotion X (m)');ax.grid(alpha=.2)
        axs[0].set_title('Full floor domain: 2m sampling');axs[1].set_title('Waterfront detail: static occlusion');axs[1].set_xlim(-470,620);axs[1].set_ylim(0,260);axs[1].legend(loc='upper left')
        fig.tight_layout();fig.savefig(base/'camera_coverage.png',dpi=160);plt.close(fig)
    print(json.dumps({k:v for k,v in report.items() if k!='branches'},indent=2))
    if not passed:raise RuntimeError('Engineering checks did not all pass')

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--experiment',required=True,type=Path);args=parser.parse_args();main(args.experiment.resolve())
