"""Small experiment hook for the existing native controller (embedded Python)."""
import hashlib
import json
import math
import os


class ExperimentRuntime:
    FIELDS={'schema_version','experiment_id','scenario_id','control_id','replicate_id','behavior_config','output_dir','t0_s','history_s','remaining_dwell_s','cohort_limit','status'}
    OPTIONAL={'cohort_selection_history_s','minimum_cutoff_active','minimum_cutoff_platform','platform_seed_file'}

    def __init__(self,path):
        with open(path,encoding='utf8') as stream:self.spec=json.load(stream)
        if set(self.spec)-self.FIELDS-self.OPTIONAL or self.FIELDS-set(self.spec):raise ValueError('Unknown or missing experiment fields')
        if self.spec['schema_version']!=1 or self.spec['status']!='development':raise ValueError('Only development protocol is implemented')
        for key in ['t0_s','history_s','remaining_dwell_s']:
            if not math.isfinite(self.spec[key]) or self.spec[key]<=0:raise ValueError(key)
        if type(self.spec['cohort_limit'])!=int or self.spec['cohort_limit']<=0:raise ValueError('cohort_limit')
        if not 0<self.spec['history_s']<self.spec['t0_s']:raise ValueError('history window')
        selection=self.spec.get('cohort_selection_history_s',self.spec['history_s'])
        if type(selection) not in (int,float) or not math.isfinite(selection) or not 0<selection<self.spec['t0_s']:raise ValueError('cohort selection window')
        for key in ['behavior_config','output_dir']:
            if not os.path.isabs(self.spec[key]):raise ValueError('Expected absolute '+key)
        self.selected=[];self.snapshot_written=False
        self.platform_seed=None;self.platform_counter=0
        if 'platform_seed_file' in self.spec:
            with open(self.spec['platform_seed_file'],encoding='utf8') as stream:self.platform_seed=json.load(stream)

    def dump(self,name,value):
        with open(os.path.join(self.spec['output_dir'],name),'w',encoding='utf8') as stream:json.dump(value,stream,indent=2)

    def dwell_seconds(self,actor,t,default):
        if self.platform_seed is not None:
            remaining=self.platform_seed['background_remaining_s'][self.platform_counter];self.platform_counter+=1
            if len(self.selected)<self.spec['cohort_limit']:
                self.selected.append(actor['id']);remaining=self.spec['remaining_dwell_s']
            return self.spec['t0_s']+remaining-t
        # This rule is fixed before any history is simulated, not fitted to outcomes.
        start=self.spec['t0_s']-self.spec.get('cohort_selection_history_s',self.spec['history_s'])
        if start<=t<self.spec['t0_s'] and len(self.selected)<self.spec['cohort_limit']:
            self.selected.append(actor['id'])
            return self.spec['t0_s']+self.spec['remaining_dwell_s']-t
        return default

    def save_schedule(self,schedule):
        self.dump('external_demand.json',dict(events=schedule,meaning='exogenous origin requests, not realized admissions'))
        self.dump('experiment_config.json',self.spec)

    def before_step(self,actors,t,sim):
        if self.snapshot_written or t+1e-7<self.spec['t0_s']:return
        if abs(t-self.spec['t0_s'])>.001:raise RuntimeError('Missed exact intervention boundary')
        if len(actors)<self.spec.get('minimum_cutoff_active',0):raise RuntimeError('Cutoff population below registered high-load requirement: '+str(len(actors)))
        platform=sum(r['floor']=='MainPlatform' for r in actors.values())
        if platform<self.spec.get('minimum_cutoff_platform',0):raise RuntimeError('Platform load below registered requirement: '+str(platform))
        rows=[]
        for aid in sorted(actors):
            r=actors[aid];row={k:v for k,v in r.items() if k!='agent'}
            a=r['agent'];v=a.get_velocity()
            row['velocity_mps']=[v.get_x(),v.get_y(),v.get_z()]
            row['desired_speed_mps']=a.get_desired_unconstrained_speed()
            rows.append(row)
        self.dump('private_prestate.json',dict(time_s=t,actors=rows,cohort=self.selected,source='native state and controller before intervention',scope='evaluation only'))
        self.snapshot_written=True

    def finish(self):
        return dict(experiment=self.spec,cohort_size=len(self.selected),cohort_ids=self.selected,cutoff_snapshot_written=self.snapshot_written)
