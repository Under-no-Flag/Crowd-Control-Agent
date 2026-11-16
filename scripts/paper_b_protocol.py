"""Strict development preset loading; no silent algorithm or information fallback."""
import json
import math
import re
from pathlib import Path

FIELDS={'schema_version','status','base_behavior_config','cutoff_s','history_s','horizon_s','arrival_start_s','arrival_duration_s',
        'population','native_seed','threads','cohort_limit','remaining_dwell_s','controls','control_channel','max_native_runs','notes'}
OPTIONAL={'cohort_selection_history_s','frame_rate','minimum_cutoff_active','minimum_cutoff_platform','platform_initialization'}

def load_protocol(path):
    cfg=json.loads(Path(path).read_text(encoding='utf8'))
    if 'frame_rate' in cfg and (type(cfg['frame_rate'])!=int or cfg['frame_rate'] not in [1,5]):raise ValueError('Supported native frame rates: 1 or 5 Hz')
    if 'minimum_cutoff_active' in cfg and (type(cfg['minimum_cutoff_active'])!=int or not 0<cfg['minimum_cutoff_active']<=sum(cfg['population'].values())):raise ValueError('minimum_cutoff_active')
    fields=FIELDS if cfg.get('schema_version')==1 else (FIELDS-{'control_channel'})|{'routes','max_concurrent_runs'}
    if set(cfg)-fields-OPTIONAL or fields-set(cfg):raise ValueError('Unknown/missing protocol fields: '+str((set(cfg)-fields-OPTIONAL)|(fields-set(cfg))))
    if cfg['schema_version'] not in [1,2] or cfg['status']!='development':raise ValueError('Only development schemas 1/2 are implemented')
    if 'minimum_cutoff_platform' in cfg and (type(cfg['minimum_cutoff_platform'])!=int or not 0<cfg['minimum_cutoff_platform']<=sum(cfg['population'].values())):raise ValueError('minimum_cutoff_platform')
    if 'platform_initialization' in cfg:
        v=cfg['platform_initialization']
        if set(v)-{'spacing_m','boundary_margin_m','background_remaining_s','wait_style'} or not {'spacing_m','boundary_margin_m','background_remaining_s'}<=set(v) or cfg['schema_version']!=2:raise ValueError('platform_initialization')
        if v.get('wait_style','spread_out') not in ['spread_out','stand_still']:raise ValueError('platform wait_style')
        if any(type(v[k]) not in (int,float) or not math.isfinite(v[k]) or v[k]<=0 for k in ['spacing_m','boundary_margin_m']):raise ValueError('platform placement spacing/margin')
        w=v['background_remaining_s']
        if len(w)!=2 or any(type(x)!=int for x in w) or not 0<w[0]<=w[1]:raise ValueError('background remaining dwell')
    for k in ['cutoff_s','history_s','horizon_s','arrival_duration_s']:
        if type(cfg[k]) not in (int,float) or not math.isfinite(cfg[k]) or cfg[k]<=0:raise ValueError(k)
    for k in ['cutoff_s','history_s','horizon_s']:
        if cfg[k]!=int(cfg[k]):raise ValueError('Pilot observation boundaries require integer seconds: '+k)
    if not 0<cfg['history_s']<cfg['cutoff_s']:raise ValueError('history must precede cutoff')
    selection=cfg.get('cohort_selection_history_s',cfg['history_s'])
    if type(selection) not in (int,float) or not math.isfinite(selection) or not 0<selection<cfg['cutoff_s']:raise ValueError('cohort selection window must precede cutoff')
    if not 0<=cfg['arrival_start_s']<cfg['cutoff_s'] or cfg['arrival_start_s']+cfg['arrival_duration_s']>cfg['cutoff_s']+cfg['horizon_s']:raise ValueError('Arrival plan outside run')
    for k in ['native_seed','threads','cohort_limit','max_native_runs']:
        if type(cfg[k])!=int or cfg[k]<=0:raise ValueError(k)
    if cfg['schema_version']==1 and cfg['control_channel']!=7:raise ValueError('Schema 1 only validates channel 7')
    if set(cfg['population'])!={'west_end','henan_junction'} or any(type(v)!=int or v<0 for v in cfg['population'].values()) or not sum(cfg['population'].values()):raise ValueError('population')
    if cfg['schema_version']==1:
        if set(cfg['controls']) not in ({'u0','u1'},{'u0','u1','u2'}) or cfg['controls']['u0']!=0:raise ValueError('controls require u0 reference and u1')
        durations=cfg['controls']
    else:
        if type(cfg['max_concurrent_runs'])!=int or cfg['max_concurrent_runs'] not in [1,2]:raise ValueError('Concurrency must be 1 or 2')
        routes=cfg['routes']
        if set(routes)!={'allowed_channels','up_weights','down_weights','tour_terminal_channel'} or routes['allowed_channels']!=[4,5,6,7,8] or routes['tour_terminal_channel']!=8:raise ValueError('Schema 2 requires the 4-8 visitor loop')
        for k in ['up_weights','down_weights']:
            if set(routes[k])!=set(map(str,routes['allowed_channels'])) or any(type(v) not in (int,float) or not math.isfinite(v) or v<=0 for v in routes[k].values()):raise ValueError('Invalid route weights')
        if 'u0' not in cfg['controls'] or len(cfg['controls'])<2:raise ValueError('Need a reference and interventions')
        durations={}
        for name,c in cfg['controls'].items():
            if not re.fullmatch(r'[a-z][a-z0-9_]*',name) or set(c)!={'label','duration_s','channel_modes'}:raise ValueError('Unknown control format')
            if not set(c['channel_modes'])<=set(map(str,routes['allowed_channels'])) or any(m not in ['two_way','up_only','down_only','closed'] for m in c['channel_modes'].values()):raise ValueError('Invalid channel modes')
            durations[name]=c['duration_s']
        if durations['u0']!=0 or cfg['controls']['u0']['channel_modes']:raise ValueError('Reference must be two-way on channels 4-8')
    for k,v in durations.items():
        if type(v) not in (int,float) or not math.isfinite(v) or not 0<=v<cfg['horizon_s'] or (k!='u0' and v<=0):raise ValueError('control duration needs a recovery window')
    if set(cfg['remaining_dwell_s'])!={'short','long'}:raise ValueError('This pilot requires short/long dwell scenarios')
    for k,v in cfg['remaining_dwell_s'].items():
        if type(v) not in (int,float) or not math.isfinite(v) or v<=0:raise ValueError('remaining dwell')
    if cfg['remaining_dwell_s']['short']>=cfg['remaining_dwell_s']['long']:raise ValueError('dwell ordering')
    if len(cfg['controls'])*len(cfg['remaining_dwell_s'])>cfg['max_native_runs']:raise ValueError('Native run budget exceeded')
    return cfg
