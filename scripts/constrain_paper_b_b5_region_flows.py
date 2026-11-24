"""Reconstruct the frozen regional response as directed flows, then cap actual departures by available stock."""
import argparse
from collections import defaultdict
import csv
from pathlib import Path

import numpy as np

from check_paper_b_b5_region_forecasts import DIR
from paper_b_b5_network import limits
from predict_paper_b_b5_network import read_events
from run_paper_b_b5_network import OUT, SPEC, cells, key, load, locations, save, sha


def recover_flows(params):
    names=params['regions']; index={n:i for i,n in enumerate(names)}; count=len(names)
    age_count=len(next(iter(params['responses'].values())))
    risk=defaultdict(lambda:np.zeros((age_count+1,count)))
    moves=defaultdict(lambda:np.zeros((age_count,count,count)))
    for cell in cells('development'):
        if cell[0]!='bund': continue
        folder,branch=locations(cell); cfg=load(folder/'effective_config.json'); end=cfg['cutoff_s']+cfg['horizon_s']
        changes=defaultdict(list)
        with (branch/'b5_crossings.csv').open(newline='') as stream:
            for row in csv.DictReader(stream):
                changes[int(row['agent'])].append((int(row['second']),index[row['origin']],index[row['target']]))
        for t,aid,kind,s,ch,_ in read_events(branch):
            if kind!='admit' or t<cfg['cutoff_s'] and cell[3:]!=('ready','two_way'): continue
            g=ch,s; place=s; first=1
            for sec,old,new in changes[aid]:
                if sec<=t: continue
                assert old==place
                age=sec-t; risk[g][first,place]+=1; risk[g][age+1,place]-=1
                moves[g][age,old,new]+=1; first=age+1; place=new
            if first<=end-t:
                risk[g][first,place]+=1; risk[g][end-t+1,place]-=1
    result={}
    for g,hits in moves.items():
        exposure=np.cumsum(risk[g],axis=0); start=np.eye(count)[g[1]]; p=start.copy(); flux=np.zeros_like(hits)
        for h in range(1,age_count):
            at=exposure[h,:,None]; flux[h]=p[:,None]*np.divide(hits[h],at,out=np.zeros_like(hits[h]),where=at>0)
            p=p+flux[h].sum(axis=0)-flux[h].sum(axis=1)
        net=np.cumsum(flux.sum(axis=1)-flux.sum(axis=2),axis=0)
        if not np.allclose(net,params['responses'][f'{g[0]}/{g[1]}'],rtol=0,atol=1e-10):
            raise ValueError('Directed release-response differs from frozen development kernels')
        result[g]=flux
    return result


def run(forecast_only=False):
    params=load(DIR/'development.json'); kernels=recover_flows(params); forecasts=load(OUT/'predictions.json'); records={}
    for cell in cells('evaluation'):
        if cell[0]!='bund':continue
        anch=load(DIR/(cell[1]+'.json')); names=params['regions']; init=np.array([anch['issues'][n] for n in names],dtype=float)
        first=next(c for c in cells('evaluation') if c[0:3]==cell[0:3]); folder,branch=locations(first)
        cfg=load(folder/'effective_config.json'); cut=cfg['cutoff_s']; end=cut+SPEC['bund']['horizon_s']
        arrivals=defaultdict(int); prev={}; rates=defaultdict(lambda:np.zeros(end+1))
        with (branch/'b5_gates.csv').open(newline='') as stream:
            for row in csv.DictReader(stream):
                t=int(row['second'])
                if t>=cut:break
                g=int(row['edge']),int(row['side']); rates[g][t]=int(row['admitted']);prev[g]=int(row['queue'])
        with (branch/'b5_events.csv').open(newline='') as stream:
            for row in csv.DictReader(stream):
                t=int(row['second'])
                if t>cut:break
                if t==cut and row['kind']=='tail': arrivals[int(row['target']),int(row['side'])]+=1
        pred=forecasts[key(cell)]['network']; gross=np.zeros((end+1,len(names),len(names)))
        for j,(ch,s) in enumerate(pred['edges']):
            g=ch,s; rates[g][cut]=min(prev[g]+arrivals[g],*limits('bund',cfg,SPEC['bund'],cell[-1],cut,ch,s))
            for t in range(cut+1,end):
                rates[g][t]=min(pred['queue_before_service'][t-cut-1][j],*limits('bund',cfg,SPEC['bund'],cell[-1],t,ch,s))
            for i,k in zip(*np.nonzero(kernels[g].sum(axis=0)),strict=True):
                gross[:,i,k]+=np.convolve(rates[g],kernels[g][:,i,k])[:end+1]
        raw=init.copy(); stock=init.copy(); series=[]; held=0.; max_error=0.
        for h,flow in enumerate(gross[cut+1:]):
            raw=raw+flow.sum(axis=0)-flow.sum(axis=1)
            if not np.allclose(raw,anch['series'][key(cell)][h],rtol=0,atol=1e-7):
                raise ValueError('Gross regional flows do not reproduce sealed unconstrained forecast')
            outgoing=flow.sum(axis=1)
            proportion=np.minimum(1.,np.divide(np.maximum(stock,0),outgoing,out=np.ones_like(stock),where=outgoing>0))
            actual=flow*proportion[:,None]; held+=float((flow-actual).sum()); stock=stock+actual.sum(axis=0)-actual.sum(axis=1)
            max_error=max(max_error,abs(stock.sum()-init.sum()))
            if stock.min()< -1e-8 or max_error>1e-6: raise ValueError('Regional outflow exceeds physical availability')
            series.append(stock.tolist())
        records[key(cell)]=dict(series=series,held=held,max_balance_error=max_error)
    target=DIR/'limited_forecasts.json'
    save(target,dict(source=sha(Path(__file__)),model=sha(DIR/'development.json'),results=records))
    if forecast_only:
        return
    # Score only after all corrected projections have been sealed.
    output={}
    for cell in cells('evaluation'):
        if cell[0]!='bund':continue
        folder,branch=locations(cell); cut=load(folder/'effective_config.json')['cutoff_s']; end=cut+SPEC['bund']['horizon_s']
        truth=defaultdict(dict)
        with (branch/'b5_regions.csv').open(newline='') as stream:
            for row in csv.DictReader(stream):
                t=int(row['second'])
                if cut<t<=end: truth[t][row['region']]=int(row['people'])
        actual=np.array([[truth[t][n] for n in names[:-1]] for t in range(cut+1,end+1)]); r=records[key(cell)]
        estimate=np.array(r['series'])[:,:-1]; e=np.abs(estimate-actual)
        output[key(cell)]=dict(all=float(e.mean()),primary_floors=float(e[:,:2].mean()),passages=float(e[:,2:-1].mean()),held=r['held'],minimum=float(estimate.min()))
    summary={k:float(np.mean([v[k] for v in output.values()])) for k in ('all','primary_floors','passages')}
    save(DIR/'limited_scores.json',dict(predictions=sha(target),summary=summary,cases=output));print(summary,flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--forecast-only',action='store_true'); run(p.parse_args().forecast_only)
