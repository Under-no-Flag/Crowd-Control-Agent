"""Post-hoc physical recovery diagnostic; never used to select a configuration."""
import argparse
from collections import Counter
import csv
import io
import json
from pathlib import Path
import statistics

def load(p):return json.loads(Path(p).read_text(encoding='utf8'))

def final_frame(branch,report):
    path=branch/'trajectories.csv'
    with path.open('rb') as stream:
        header=stream.readline().decode('utf8').strip().split(',')
        offset=max(0,path.stat().st_size-8*1024**2);stream.seek(offset)
        if offset:stream.readline()
        else:stream.readline()
        rows=list(csv.DictReader(io.StringIO(stream.read().decode('utf8')),fieldnames=header))
    rows=[r for r in rows if float(r['time_s'])==report['time_s']]
    assert len(rows)==report['active_at_end'], 'Incomplete final-frame tail'
    return {int(r['agent_id']):r for r in rows}

def audit(base):
    manifest=load(base/'manifest.json');protocol=manifest['effective_protocol'];results=[]
    for path in manifest['branches']:
        spec=load(path);branch=Path(spec['output_dir']);report=load(branch/'run_report.json')
        assert report['success']
        cfg=load(branch/'behavior_config.json');root=Path(__file__).resolve().parents[1]
        layout=load(root/cfg['geometry_layout']);owner={floor:int(ch) for ch,v in layout['network']['channel_passages'].items() for floor in v['connections']}
        rows=final_frame(branch,report);connections={}
        for ch in protocol['routes']['allowed_channels']:
            current=[r for r in rows.values() if owner.get(r['floor'])==ch]
            connections[str(ch)]=dict(people=len(current),slow_below_0_3_mps=sum(float(r['speed_mps'])<.3 for r in current),
                                      median_speed_mps=statistics.median(float(r['speed_mps']) for r in current) if current else None,
                                      up_stage=sum(r['stage']=='up_channel' for r in current),down_stage=sum(r['stage']=='down_channel' for r in current))
        floors={}
        for floor in sorted({r['floor'] for r in rows.values()}):
            current=[r for r in rows.values() if r['floor']==floor]
            floors[floor]=dict(people=len(current),slow_below_0_3_mps=sum(float(r['speed_mps'])<.3 for r in current),median_speed_mps=statistics.median(float(r['speed_mps']) for r in current),
                               stage_counts=dict(Counter(r['stage'] for r in current)),goal_counts=dict(Counter(r['current_goal'] for r in current)))
        result=dict(scenario=spec['scenario_id'],control=spec['control_id'],at_s=report['time_s'],connection_occupancy_at_end=connections,floor_occupancy_at_end=floors)
        control=protocol['controls'][spec['control_id']]
        if control['duration_s']:
            restored=spec['t0_s']+control['duration_s'];blocked={int(ch) for ch,mode in control['channel_modes'].items() if mode in ['up_only','closed']}
            events=load(branch/'control_events.json')
            released={e['agent_id'] for e in events if e['event']=='channel_commit' and e.get('direction')=='down' and e['time_s']==restored and e['channel'] in blocked}
            completed=[p for p in load(branch/'physical_passages.json')['completed'] if p['agent'] in released and p['direction']=='down' and p['end']>=restored]
            done={p['agent'] for p in completed};unresolved=[]
            for aid in sorted(released-done):
                r=rows.get(aid)
                unresolved.append(dict(agent=aid,end_state={k:r[k] for k in ['floor','stage','controller_mode','speed_mps','current_goal']} if r else None))
            result['restore_down_release']=dict(restored_at_s=restored,admitted_at_restore=len(released),
                 completed_full_native_down_passage_by_end=len(done),latest_observed_completion_s=max((p['end'] for p in completed),default=None),unresolved=unresolved,
                 definition='Down-direction commitments exactly at restoration; completed passage requires all native connection parts.')
        results.append(result)
    result=dict(status='posthoc_recovery_diagnostic',used_for_configuration_selection=False,
                slow_threshold_interpretation='0.3 m/s descriptive diagnostic only; not a safety threshold',branches=results)
    (base/'physical_recovery_diagnostic.json').write_text(json.dumps(result,indent=2),encoding='utf8')
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--experiment',type=Path,required=True)
    r=audit(p.parse_args().experiment.resolve());print(json.dumps(r,indent=2))
