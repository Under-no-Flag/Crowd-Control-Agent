"""Directional native passage audit and paired effects for configurable measures."""
import argparse,csv,hashlib,json,math,sqlite3
from pathlib import Path
import numpy as np
from shapely.geometry import shape,box
from shapely import contains_xy
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator

ROOT=Path(__file__).resolve().parents[1]
def load(p):return json.loads(Path(p).read_text(encoding='utf8'))
def digest(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def mode_at(cfg,ch,t):
    w=next((w for w in cfg['control_windows'] if w['start_s']<=t<w['end_s']),{})
    return w.get('channel_modes',{}).get(str(ch),'two_way')

def evaluate(base,index):
    manifest=load(base/'manifest.json');spec=load(manifest['branches'][index]);out=Path(spec['output_dir'])
    cfg=load(out/'behavior_config.json');report=load(out/'run_report.json');process=load(out/'process_report.json')
    if not report['success'] or process['exit_code']!=0:raise RuntimeError('Native branch incomplete')
    layout=load(ROOT/cfg['geometry_layout']);geometry=load(base/'geometry/research_areas.json')
    stat=(out/'trajectories.csv').stat();signature=digest(dict(csv_size=stat.st_size,mtime=stat.st_mtime_ns,cfg=cfg,geometry=geometry,code=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()))
    target=out/'supplement_evaluation.json'
    if target.exists():
        cached=load(target)
        if cached.get('signature')==signature:return cached
    t0=spec['t0_s'];end=cfg['duration_s'];frame_dt=1/cfg['frame_rate']
    parts={int(ch):r['connections'] for ch,r in layout['network']['channel_passages'].items()}
    owner={part:ch for ch,group in parts.items() for part in group}
    prev={};crossings={};transits=[];forbidden=[];outside_ids=set();entries=[];history=hashlib.sha256()
    regions={a['id']:(a['floor'],shape(a['geometry'])) for a in geometry['areas']};primary=regions['R_platform_4_8'][1]
    times=[];series={k:[] for k in ['platform','whole_main_platform','whole_lower_promenade','wait_up','wait_down','peak_density']+list(regions)[1:]}
    density_areas={};frame_rows=[];last_t=None
    def finish_frame():
        if last_t is None:return
        times.append(last_t);p=np.array([[r[0],r[1]] for r in frame_rows]);floors=np.array([r[2] for r in frame_rows])
        main=(floors=='MainPlatform') & contains_xy(primary,p[:,0],p[:,1])
        series['platform'].append(int(main.sum()))
        series['whole_main_platform'].append(int((floors=='MainPlatform').sum()))
        series['whole_lower_promenade'].append(int((floors=='LowerPromenade').sum()))
        for direction,key in [('up','wait_up'),('down','wait_down')]:
            series[key].append(sum(r[3]=='hold_channel' and r[4]==direction for r in frame_rows))
        for name,(floor,polygon) in regions.items():
            if name!='R_platform_4_8':series[name].append(int(((floors==floor)&contains_xy(polygon,p[:,0],p[:,1])).sum()))
        cells,counts=np.unique(np.floor(p[main]/2).astype(int),axis=0,return_counts=True);densities=[]
        for cell,n in zip(cells,counts):
            key=tuple(cell)
            if key not in density_areas:density_areas[key]=primary.intersection(box(cell[0]*2,cell[1]*2,cell[0]*2+2,cell[1]*2+2)).area
            area=density_areas[key]
            if area>=1:densities.append(n/area)
        series['peak_density'].append(float(max(densities,default=0)))
    with (out/'trajectories.csv').open(newline='') as stream:
        for r in csv.DictReader(stream):
            t=float(r['time_s']);aid=int(r['agent_id']);floor=r['floor'];old=prev.get(aid)
            ch=owner.get(floor)
            if ch is not None and ch not in [4,5,6,7,8]:outside_ids.add(aid)
            if floor!=old and ch is not None:
                direction='up' if floor==parts[ch][0] and old=='LowerPromenade' else ('down' if floor==parts[ch][-1] and old=='MainPlatform' else None)
                if direction:
                    mode=mode_at(cfg,ch,max(0,t-frame_dt+1e-7));entry=dict(t=t,agent=aid,channel=ch,direction=direction,mode=mode)
                    entries.append(entry)
                    if mode not in ['two_way','up_only' if direction=='up' else 'down_only']:forbidden.append(entry)
                    crossings[aid]=dict(channel=ch,direction=direction,seen=set(),start=t)
            if aid in crossings:
                c=crossings[aid];group=parts[c['channel']]
                if floor in group:c['seen'].add(floor)
                destination='MainPlatform' if c['direction']=='up' else 'LowerPromenade'
                if floor==destination and set(group)<=c['seen']:
                    transits.append(dict(agent=aid,channel=c['channel'],direction=c['direction'],start=c['start'],end=t));crossings.pop(aid)
            prev[aid]=floor
            if t0-spec['history_s']<=t<=t0:
                history.update((','.join(r[k] for k in ['time_s','agent_id','x_m','y_m','z_m','vx_mps','vy_mps','vz_mps','floor'])+'\n').encode())
            if not t0<t<=end or abs(t-round(t))>1e-7:continue
            if last_t!=t:finish_frame();last_t=t;frame_rows=[]
            frame_rows.append((float(r['x_m']),float(r['z_m']),floor,r['controller_mode'],r['hold_direction']))
    finish_frame()
    if times!=list(range(int(t0)+1,int(end)+1)):raise RuntimeError('Metric frames missing')
    gates=[e for e in load(out/'control_events.json') if e['event']=='gate_mode']
    gate_ok=all(any(e['time_s']==w['start_s'] and e['channel']==ch and e['mode']==w['channel_modes'][str(ch)] for e in gates) for w in cfg['control_windows'] for ch in range(2,11))
    db=sqlite3.connect('file:'+str(out/'behavior.mmdb').replace('\\','/')+'?mode=ro',uri=True);db_ok=db.execute('pragma quick_check').fetchone()[0]=='ok';db.close()
    metrics=dict(mean_platform=float(np.mean(series['platform'])),peak_platform=max(series['platform']),
                 mean_whole_main_platform=float(np.mean(series['whole_main_platform'])),peak_whole_main_platform=max(series['whole_main_platform']),
                 mean_whole_lower_promenade=float(np.mean(series['whole_lower_promenade'])),peak_whole_lower_promenade=max(series['whole_lower_promenade']),
                 wait_up_person_s=sum(series['wait_up']),wait_down_person_s=sum(series['wait_down']),
                 wait_up_peak=max(series['wait_up']),wait_down_peak=max(series['wait_down']),
                 wait_up_end=series['wait_up'][-1],wait_down_end=series['wait_down'][-1],
                 peak_density=max(series['peak_density']),active_at_end=report['active_at_end'],
                 mouth_peaks={k:max(v) for k,v in series.items() if k.startswith('mouth_')},
                 completions={str(ch):{direction:sum(p['channel']==ch and p['direction']==direction for p in transits) for direction in ['up','down']} for ch in range(4,9)},
                 completions_in_horizon={str(ch):{direction:sum(p['channel']==ch and p['direction']==direction and t0<p['end']<=end for p in transits) for direction in ['up','down']} for ch in range(4,9)})
    checks=dict(native_completed=report['native_done'],source_unchanged=process['source_unchanged'],database_ok=db_ok,expected_gate_events=gate_ok,
                forbidden_entries=forbidden,outside_subset_agents=sorted(outside_ids),
                population_conserved=report['created']==report['active_at_end']+sum(report['exits'].values()),cohort_nonempty=report['cohort_size']>0)
    result=dict(signature=signature,index=index,scenario=spec['scenario_id'],control=spec['control_id'],path=str(out),
                checks=checks,metrics=metrics,history_sha256=history.hexdigest(),prestate_sha256=digest(load(out/'private_prestate.json')),
                demand_sha256=digest(load(out/'external_demand.json')),times=times,series=series,cohort=report['cohort_ids'],
                elapsed_s=process['elapsed_s'],peak_working_set_gib=process['peak_working_set_bytes']/2**30)
    target.write_text(json.dumps(result,indent=2),encoding='utf8')
    (out/'physical_passages.json').write_text(json.dumps(dict(entries=entries,completed=transits),indent=2),encoding='utf8')
    return result

def summarize(base):
    manifest=load(base/'manifest.json');protocol=manifest['effective_protocol'];controls=list(protocol['controls'])
    rows=[evaluate(base,i) for i in range(len(manifest['branches']))];keyed={(r['scenario'],r['control']):r for r in rows}
    comparisons={};paired=True
    for control in controls[1:]:
        effects={}
        for scenario in ['short','long']:
            r=keyed[scenario,control];ref=keyed[scenario,'u0'];paired=paired and r['prestate_sha256']==ref['prestate_sha256'] and r['demand_sha256']==ref['demand_sha256']
            effects[scenario]={k:r['metrics'][k]-ref['metrics'][k] for k in ['mean_platform','wait_up_person_s','wait_down_person_s','peak_platform']}
        short=np.array(keyed['short',control]['series']['platform'])-np.array(keyed['short','u0']['series']['platform'])
        long=np.array(keyed['long',control]['series']['platform'])-np.array(keyed['long','u0']['series']['platform'])
        d=effects['short']['mean_platform']-effects['long']['mean_platform']
        comparisons[control]=dict(effects=effects,difference_of_effects_mean_people=d,exceeds_2_person_threshold=abs(d)>2,
                                 exploratory_max_instantaneous_difference=int(np.max(abs(short-long))))
    pre=[load(Path(keyed[s,'u0']['path'])/'private_prestate.json') for s in ['short','long']]
    for state in pre:
        for r in state['actors']:
            if r['id'] in state['cohort']:r.pop('resume_s',None)
    prestate_ok=pre[0]==pre[1]
    obs_paths=[Path(r['path'])/'observation_bundle.json' for r in rows]
    obs_equal=all(p.exists() for p in obs_paths) and len({hashlib.sha256(p.read_bytes()).hexdigest() for p in obs_paths})==1
    histories_equal=len({r['history_sha256'] for r in rows})==1
    all_checks=paired and prestate_ok and obs_equal and histories_equal and all(all([r['checks']['native_completed'],r['checks']['source_unchanged'],r['checks']['database_ok'],r['checks']['expected_gate_events'],not r['checks']['forbidden_entries'],not r['checks']['outside_subset_agents'],r['checks']['population_conserved'],r['checks']['cohort_nonempty']]) for r in rows)
    report=dict(status='development_supplement_single_seed',engineering_checks_pass=all_checks,paired_prestates_and_demands=paired,
                states_equal_except_dwell=prestate_ok,all_histories_equal=histories_equal,
                all_23_camera_observations_equal=obs_equal,observation_records=len(load(obs_paths[0])['records']) if obs_equal else None,
                comparisons=comparisons,independent_validation_complete=False,
                branches=[{k:v for k,v in r.items() if k not in ['times','series']} for r in rows])
    (base/'supplement_evaluation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
    titles={'u7_up':'Channel 7: up only','u7_down':'Channel 7: down only','u_split':'4/5 up; 6/7/8 down','u78_up':'Channels 7/8: up only'}
    fig,axs=plt.subplots(len(controls)-1,2,figsize=(14,max(4,3.7*(len(controls)-1))),sharex=True,squeeze=False)
    for i,c in enumerate(controls[1:]):
        for s in ['short','long']:
            r=keyed[s,c];ref=keyed[s,'u0'];x=np.array(r['times'])-protocol['cutoff_s']
            axs[i,0].plot(x,np.array(r['series']['platform'])-np.array(ref['series']['platform']),label=s+' dwell effect')
            axs[i,1].plot(x,r['series']['wait_up'],label=s+' / waiting to go up',ls='-')
            axs[i,1].plot(x,r['series']['wait_down'],label=s+' / waiting to go down',ls='--')
        for ax in axs[i]:ax.axvspan(0,protocol['controls'][c]['duration_s'],color='grey',alpha=.12);ax.grid(alpha=.2);ax.legend(fontsize=8)
        waiting_max=max(max(keyed[s,c]['series'][k]) for s in ['short','long'] for k in ['wait_up','wait_down'])
        axs[i,1].set_ylim(0,max(1,waiting_max*1.12));axs[i,1].yaxis.set_major_locator(MaxNLocator(integer=True))
        axs[i,0].set_title(titles.get(c,c));axs[i,0].set_ylabel('Platform effect (u - u0)');axs[i,1].set_ylabel('Waiting people')
    axs[-1,0].set_xlabel('Seconds after cutoff');axs[-1,1].set_xlabel('Seconds after cutoff');fig.suptitle('Channels 4-8 only: paired directional-control supplement (one seed)');fig.tight_layout();fig.savefig(base/'directional_control_effects.png',dpi=150);plt.close(fig)
    fig,ax=plt.subplots(figsize=(10,5));x=np.arange(len(controls))
    for offset,s in [(-.18,'short'),(.18,'long')]:ax.bar(x+offset,[keyed[s,c]['metrics']['mean_platform'] for c in controls],width=.36,label=s+' remaining dwell')
    ax.set_xticks(x,['Two-way']+[titles.get(c,c) for c in controls[1:]]);ax.set_ylabel('Mean platform occupants');ax.legend(loc='upper center',bbox_to_anchor=(.5,1.15),ncol=2);ax.grid(axis='y',alpha=.2);fig.tight_layout();fig.savefig(base/'directional_control_means.png',dpi=150);plt.close(fig)
    print(json.dumps({k:v for k,v in report.items() if k!='branches'},ensure_ascii=False,indent=2),flush=True)
    if not all_checks:raise RuntimeError('Supplement engineering validation failed')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--experiment',type=Path,required=True);p.add_argument('--branch',type=int)
    a=p.parse_args();base=a.experiment.resolve()
    if a.branch is None:summarize(base)
    else:
        r=evaluate(base,a.branch);print(json.dumps({k:r[k] for k in ['scenario','control','checks','metrics']},ensure_ascii=False,indent=2),flush=True)
        if r['checks']['forbidden_entries'] or r['checks']['outside_subset_agents'] or not r['checks']['database_ok'] or not r['checks']['population_conserved']:raise RuntimeError('Physical branch validation failed')
