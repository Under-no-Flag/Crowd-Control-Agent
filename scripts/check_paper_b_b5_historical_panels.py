"""Transport the separately calibrated B5 kernels to the original critical panel and check the prior L3 archive."""
import ast
from collections import Counter, defaultdict
import csv
from pathlib import Path
import sqlite3

import numpy as np

from paper_b_b5_network import gate_step
from paper_b_physical_queue import predict_queue
from predict_paper_b_b5_network import schedule
from run_paper_b_b5_network import OUT, ROOT, load, save, sha


def delayed(cfg, world, action, kernels):
    cut=cfg['cutoff_s']; end=cut+cfg['evaluation_s']; due=np.zeros((2,end+1))
    for t in range(end):
        dt=t-cut-cfg['remaining_dwell_s'][world]
        internal=([cfg['history_rates_per_side'][t-1]]*2 if 1<=t<cut else cfg['world_requests_per_s'][world]
                  if 0<=dt<cfg['internal_request_window_s'] else [0,0])
        for s,n in enumerate(internal):
            if n:
                schedule(due[s],t,n,kernels['hall','internal',s,s])
            if 0<=t-cut<cfg['external_arrival_window_s']:
                schedule(due[s],t+1,cfg['external_people_per_direction_per_s'],kernels['hall','external',s,s])
    q=[0.,0.]; peaks=[0.,0.]
    for t in range(end+1):
        for s in range(2):
            if t>cut:
                peaks[s]=max(peaks[s],q[s]+due[s,t])
            capacity=cfg['admission_capacity_per_s'][action if t>=cut else 'baseline'][s]
            _,q[s]=gate_step(q[s],due[s,t],0,0,capacity,cfg['grid_columns']*cfg['grid_rows'])
    return peaks


def hall():
    path=ROOT/'artifacts/paper_b_baselines/residual_boundary_20261123_v1'; protocol=load(path/'forecast_seal.json')
    old=load(path/'predictions.json')['coarse']; parent=load(ROOT/'config/paper_b_residual_boundary.json')
    cfg=load(Path(parent['database_root'])/str(protocol['order_seeds'][0])/'effective_config.json')
    seal=load(OUT/'prediction_seal.json'); assert sha(OUT/'calibration.json')==seal['calibration']
    curves={ast.literal_eval(k):{int(t):v for t,v in h.items()} for k,h in load(OUT/'calibration.json')['delay_mass'].items()}
    lim=cfg['queue_limit_per_direction_people']; forecasts={}
    for w in protocol['worlds']:
        for a in protocol['actions']:
            legacy=predict_queue(cfg,w,a)['peaks']
            assert np.allclose(np.asarray(legacy)-lim,old[w][a]['g'])
            forecasts[w+'/'+a]=dict(free_speed=legacy,network=delayed(cfg,w,a,curves))
    save(OUT/'historical'/'hall_forecasts.json',forecasts)
    truth=defaultdict(list); old_result=load(path/'result.json'); cells=load(path/'verified_cells.json')
    assert old_result['cells_sha256']==sha(path/'verified_cells.json') and len(cells)==90
    for r in cells:
        assert sha(Path(r['database']))==r['database_sha256'] and sha(Path(r['frames']))==r['frames_sha256']
        with Path(r['frames']).open(newline='') as stream:
            rows=[v for v in csv.DictReader(stream) if int(v['second'])>cfg['cutoff_s']]
        peaks=[max(int(v[n]) for v in rows) for n in ('q_a','q_b')]
        assert peaks==r['peaks']
        truth[r['world']+'/'+r['action']].append(peaks)
    scores={}
    for method in ('free_speed','network'):
        scores[method]={}
        for s,side in enumerate(('g_A','g_B')):
            sample=[(float(np.mean(v,axis=0)[s]),forecasts[k][method][s]) for k,v in truth.items()]
            near=[x for x in sample if abs(x[0]-lim)<=parent['near_redline_people']]
            for name,vals in [('all',sample),('near_threshold',near)]:
                score=dict(n=len(vals),mae=float(np.mean([abs(b-a) for a,b in vals])),
                           missed=int(sum(a>lim>=b for a,b in vals)),false_alarm=int(sum(b>lim>=a for a,b in vals)))
                scores[method].setdefault(side,{})[name]=score
                if method=='free_speed':
                    assert abs(score['mae']-old_result['metrics']['coarse'][side][name]['mae'])<1e-8
    return dict(branches=len(cells),forecasts=sha(OUT/'historical'/'hall_forecasts.json'),scores=scores,
                minimum=min(min(r['minimum_population'],r['db_minimum']) for r in cells),old_cells=sha(path/'verified_cells.json'))


def bund():
    panel=ROOT/'artifacts/paper_b_baselines/l3_spatial_retest_20261124_v2'; signed=load(panel/'verification.json')
    inventory=panel/'fresh_inventory.json'; assert sha(inventory) in signed['input_inventories'].values()
    branches=[]
    for group in load(inventory).values():
        for actions in group.values():
            for action,item in actions.items():
                db=Path(item['database']); assert sha(db)==item['sha256']; branch=db.parent; cfg=load(branch.parent.parent/'effective_config.json')
                cut=cfg['cutoff_s']; end=cut+200; changes=defaultdict(Counter); current=Counter(); largest=0
                with sqlite3.connect(db.as_uri()+'?mode=ro',uri=True) as con:
                    objects={k:n for k,n in con.execute('select ObjectID,ObjectName from ObjectDB')}
                    for first,last,obj in con.execute('select FirstFrame,LastFrame,CurrentFloor from CurrentFloorStatesRTree where LastFrame>=? and FirstFrame<=?',(cut,end)):
                        region={'LowerPromenade':'lower','MainPlatform':'upper'}.get(objects[int(obj)],'other')
                        changes[max(cut,int(first))][region]+=1; changes[int(last)+1][region]-=1
                with (branch/'frames.csv').open(newline='') as stream:
                    live={int(r['second']):{k:int(v) for k,v in r.items()} for r in csv.DictReader(stream)}
                initial=live[cut]['upper']+live[cut]['lower']; peak_other=0
                for t in range(cut,end+1):
                    current.update(changes[t]); r=live[t]
                    assert (current['lower'],current['upper'],sum(current.values()))==(r['lower'],r['upper'],r['active'])
                    peak_other=max(peak_other,current['other']); largest=max(largest,abs(r['upper']+r['lower']-initial))
                old=load(branch/'run_report.json')
                branches.append(dict(action=action,planned=sum(old['rerouted']),illegal=old['observed_gate_violations'],peak=max(item['peaks']),outside_peak=peak_other,two_floor_drift=largest))
    return dict(branches=len(branches),rerouted_at_request=sum(r['planned'] for r in branches),nonbaseline_with_planned_diversion=sum(r['action']!='two_way' and r['planned']>0 for r in branches),
                forbidden=sum(r['illegal'] for r in branches),max_two_floor_drift=max(r['two_floor_drift'] for r in branches),
                grid_pass={str(lim):sum(r['peak']<=lim for r in branches) for lim in (100,159)}, inventory=sha(inventory))


if __name__=='__main__':
    data=dict(hall=hall(),bund=bund(),source=sha(Path(__file__)))
    save(OUT/'historical'/'check.json',data)
    print(data,flush=True)
