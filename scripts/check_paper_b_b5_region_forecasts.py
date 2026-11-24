"""Conditional Bund region forecasts given the issue-time stocks and past entrance releases."""
import argparse
from collections import Counter, defaultdict
import csv
from pathlib import Path

import numpy as np

from paper_b_b5_network import limits
from predict_paper_b_b5_network import read_events
from run_paper_b_b5_network import OUT, SPEC, cells, key, load, locations, save, sha


DIR=OUT/"regional_forecast"


def fit():
    development=[c for c in cells('development') if c[0]=='bund']
    cfg=load(locations(development[0])[0]/'effective_config.json')
    names=['lower','upper',*[str(ch) for ch in cfg['channels']],'other','outside']
    index={name:i for i,name in enumerate(names)}
    groups=[(ch,s) for ch in cfg['channels'] for s in (0,1)]
    size=len(names); ages=cfg['cutoff_s']+cfg['horizon_s']+1
    risk_changes={g:np.zeros((ages+1,size)) for g in groups}
    crossed={g:np.zeros((ages,size,size)) for g in groups}
    included=Counter()
    for cell in development:
        folder,branch=locations(cell); model=load(folder/'effective_config.json'); end=model['cutoff_s']+model['horizon_s']
        receipt=load(OUT/'receipts/development'/(key(cell)+'.json'))
        if any(sha(branch/n)!=receipt['outputs'][n] for n in ('b5_events.csv','b5_crossings.csv')):
            raise ValueError('Changed development movement records')
        events=defaultdict(list)
        with (branch/'b5_crossings.csv').open(newline='') as stream:
            for row in csv.DictReader(stream):
                events[int(row['agent'])].append((int(row['second']),index[row['origin']],index[row['target']]))
        for t,aid,kind,side,edge,_ in read_events(branch):
            if kind!='admit' or (t<model['cutoff_s'] and cell[3:]!=(SPEC['bund']['worlds'][0],'two_way')):
                continue
            g=edge,side; included[g]+=1; current=side; start=1
            for sec,origin,target in events[aid]:
                if sec<=t:
                    continue
                if origin!=current:
                    raise ValueError('Physical region at release differs from the measured tail floor')
                age=sec-t; risk_changes[g][start,current]+=1; risk_changes[g][age+1,current]-=1
                crossed[g][age,origin,target]+=1; current=target; start=age+1
            if start<=end-t:
                risk_changes[g][start,current]+=1; risk_changes[g][end-t+1,current]-=1
    responses={}
    for g in groups:
        risk=np.cumsum(risk_changes[g],axis=0); p=np.zeros(size); p[g[1]]=1
        origin=p.copy(); displacement=[p-origin]
        for age in range(1,ages):
            moves=crossed[g][age]; at_risk=risk[age]
            if np.any(moves.sum(axis=1)>at_risk+1e-8):
                raise ValueError('Transitions exceed people observed in the departure region')
            rates=np.divide(moves,at_risk[:,None],out=np.zeros_like(moves),where=at_risk[:,None]>0)
            moved=p[:,None]*rates; p=p+moved.sum(axis=0)-moved.sum(axis=1)
            if p.min() < -1e-8 or abs(p.sum()-1)>1e-8:
                raise ValueError('A unit profile must conserve exactly one visitor')
            displacement.append(p-origin)
        responses[f'{g[0]}/{g[1]}']=np.asarray(displacement).tolist()
    save(DIR/'development.json',dict(source=sha(Path(__file__)),development_seal=sha(OUT/'development_seal.json'),
         regions=names,responses=responses,groups={str(k):n for k,n in included.items()},
         information='Supplementary conditional forecast. All eight region stocks at issue and past permit logs are assumed observed. Fit age-specific physical transitions using only the development panel. Primary queue forecasts supply all subsequent admissions. Compare with persistence given the same issue stocks.'))


def predict(history):
    parm=load(DIR/'development.json'); assert parm['source']==sha(Path(__file__))
    tasks=[c for c in cells('evaluation') if c[0]=='bund' and c[1]==history]
    folder,baseline=locations(tasks[0]); cfg=load(folder/'effective_config.json')
    cut=cfg['cutoff_s']; end=cut+SPEC['bund']['horizon_s']; regions=parm['regions']
    counts={}
    with (baseline/'b5_regions.csv').open(newline='') as stream:
        for r in csv.DictReader(stream):
            if int(r['second'])>cut: break
            if int(r['second'])==cut: counts[r['region']]=int(r['people'])
    if set(counts)!=set(regions)-{'outside'}: raise ValueError('Missing issue-time stock')
    counts['outside']=cfg['initial_per_level']*2-sum(counts.values()); prefix=defaultdict(dict); previous={}; tails=Counter()
    with (baseline/'b5_gates.csv').open(newline='') as stream:
        for r in csv.DictReader(stream):
            t=int(r['second'])
            if t>=cut: break
            g=int(r['edge']),int(r['side']); prefix[g][t]=int(r['admitted']); previous[g]=int(r['queue'])
    with (baseline/'b5_events.csv').open(newline='') as stream:
        for r in csv.DictReader(stream):
            t=int(r['second'])
            if t>cut: break
            if t==cut and r['kind']=='tail': tails[int(r['target']),int(r['side'])]+=1
    primary=load(OUT/'predictions.json'); series={}; anchor=np.array([counts[n] for n in regions])
    for c in tasks:
        future=primary[key(c)]['network']; result=np.zeros((end+1,len(regions)))
        for j,(edge,side) in enumerate(future['edges']):
            g=edge,side; rates=np.zeros(end+1); curve=np.asarray(parm['responses'][f'{edge}/{side}'])
            for t,n in prefix[g].items(): rates[t]=n
            rates[cut]=min(previous[g]+tails[g],*limits('bund',cfg,SPEC['bund'],c[-1],cut,edge,side))
            for t in range(cut+1,end): rates[t]=min(future['queue_before_service'][t-cut-1][j],*limits('bund',cfg,SPEC['bund'],c[-1],t,edge,side))
            for i in range(len(regions)):
                result[:,i]+=np.convolve(rates,curve[:,i])[:end+1]
        result=anchor+result[cut+1:]-result[cut]
        if np.max(np.abs(result.sum(axis=1)-anchor.sum()))>1e-6: raise ValueError('Lost people across regional forecast')
        series[key(c)]=result.tolist()
    save(DIR/(history+'.json'),dict(issues=counts,regions=regions,series=series,model=sha(DIR/'development.json'),primary=sha(OUT/'predictions.json')))


def score():
    cases={}; aggregate=defaultdict(list)
    for cell in cells('evaluation'):
        if cell[0]!='bund': continue
        folder,branch=locations(cell); cfg=load(folder/'effective_config.json'); cut=cfg['cutoff_s']; end=cut+SPEC['bund']['horizon_s']
        item=load(DIR/(cell[1]+'.json')); assert item['model']==sha(DIR/'development.json')
        actual=defaultdict(dict)
        with (branch/'b5_regions.csv').open(newline='') as stream:
            for r in csv.DictReader(stream):
                t=int(r['second'])
                if cut<=t<=end: actual[t][r['region']]=int(r['people'])
        names=item['regions'][:-1]; anchor=np.array([item['issues'][n] for n in names]); assert np.all(anchor==[actual[cut][n] for n in names])
        truth=np.array([[actual[t][n] for n in names] for t in range(cut+1,end+1)])
        projected=np.asarray(item['series'][key(cell)])[:,:-1]
        cases[key(cell)]={}
        for name,estimate in [('persistence',np.tile(anchor,(end-cut,1))),('network',projected)]:
            d=estimate-truth; values=dict(all=float(np.mean(abs(d))),primary_floors=float(np.mean(abs(d[:,:2]))),
                passages=float(np.mean(abs(d[:,2:-1]))),negative_entries=int((estimate < -1e-7).sum()),minimum=float(estimate.min()))
            cases[key(cell)][name]=values; aggregate[name].append(values)
    summary={n:{k:sum(r[k] for r in v) if k=='negative_entries' else min(r[k] for r in v) if k=='minimum' else float(np.mean([r[k] for r in v])) for k in v[0]} for n,v in aggregate.items()}
    save(DIR/'scores.json',dict(model=sha(DIR/'development.json'),summary=summary,cases=cases)); print(summary,flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('phase',choices=['fit','predict','score']); p.add_argument('--history'); args=p.parse_args()
    if args.phase=='fit': fit()
    elif args.phase=='predict': predict(args.history)
    else: score()
