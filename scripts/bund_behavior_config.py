"""Strict, shared validation for the visitor-world demonstration contract."""
import json,math
from pathlib import Path

FIELDS={'schema_version','parameter_status','max_target_gap_m','maximum_transition_gap_m','duration_s','frame_rate','threads','seed','arrival_start_s','arrival_duration_s','population','up_channel_weights','diverted_up_channel_weights','down_channel','viewing_stop_s','right_hand_lane_offset_m','queue_zone_capacity','queue_zone_count','batch_interval_s','batch_max_people','control_windows','diversion_batch_pattern','north_diversion_gate_independence','default_preset','presets','geometry_layout','notes'}
FIELDS|={'navigation_grid_m','intermediate_node_fraction','max_retained_target_gap_m'}
MODES={'two_way','up_only','down_only','closed'}
OPTIONAL={'down_channel_weights','allowed_channel_ids'}
def load_config(path):
    cfg=json.loads(Path(path).read_text(encoding='utf8'))
    unknown=set(cfg)-FIELDS-OPTIONAL;missing=FIELDS-set(cfg)
    if unknown or missing:raise ValueError(f'Behavior configuration: unknown={sorted(unknown)}, missing={sorted(missing)}')
    if cfg['schema_version']!=1:raise ValueError('Unsupported behavior schema')
    if cfg['navigation_grid_m'] not in [.1,.2,.5]:raise ValueError('Unsupported native navigation grid')
    if not 0<cfg['intermediate_node_fraction']<=1:raise ValueError('Invalid intermediate-node fraction')
    for key in ['max_target_gap_m','maximum_transition_gap_m','duration_s','frame_rate','threads','arrival_duration_s','queue_zone_capacity','batch_interval_s','batch_max_people']:
        if not isinstance(cfg[key],(float,int)) or not math.isfinite(cfg[key]) or cfg[key]<=0:raise ValueError('Expected positive finite '+key)
    if cfg['arrival_start_s']<0 or cfg['arrival_start_s']+cfg['arrival_duration_s']>cfg['duration_s']:raise ValueError('Arrival interval outside simulation')
    if set(cfg['population'])!={'west_end','henan_junction'} or any(type(v)!=int or v<0 for v in cfg['population'].values()):raise ValueError('Invalid origin counts')
    if not sum(cfg['population'].values()):raise ValueError('Empty demonstration demand')
    for key in ['up_channel_weights','diverted_up_channel_weights']:
        weights=cfg[key]
        allowed=set(map(str,cfg.get('allowed_channel_ids',[2,3,4,5,6,7])))
        if not weights or not set(weights)<=allowed or any(v<0 or not math.isfinite(v) for v in weights.values()) or sum(weights.values())<=0:raise ValueError('Invalid channel weights: '+key)
    if cfg['queue_zone_count']!=3:raise ValueError('This layout requires three queue zones')
    if 'allowed_channel_ids' in cfg:
        if cfg['allowed_channel_ids']!=[4,5,6,7,8] or 'down_channel_weights' not in cfg:raise ValueError('Subset protocol requires channels 4-8 and down weights')
        weights=cfg['down_channel_weights']
        if set(weights)!=set(map(str,cfg['allowed_channel_ids'])) or any(not math.isfinite(v) or v<=0 for v in weights.values()):raise ValueError('Invalid down weights')
    elif cfg['down_channel']!=10 or 'down_channel_weights' in cfg:raise ValueError('Default layout requires channel-10 return')
    if cfg['batch_max_people']>cfg['queue_zone_capacity']:raise ValueError('Batch exceeds front-zone capacity')
    if cfg['diversion_batch_pattern']!=['direct','north']:raise ValueError('Confirmed diversion protocol is direct,north alternation')
    if not cfg['north_diversion_gate_independence']:raise ValueError('Diversion must remain independent from channel modes')
    last=0
    for w in cfg['control_windows']:
        if set(w)-{'start_s','end_s','keep_right','batch_release','north_diversion','channel_modes'}:raise ValueError('Unknown control option')
        if not 0<=last<=w['start_s']<w['end_s']<=cfg['duration_s']:raise ValueError('Control windows must be sorted, disjoint and inside simulation')
        last=w['end_s']
        if any(ch not in map(str,range(2,11)) or m not in MODES for ch,m in w.get('channel_modes',{}).items()):raise ValueError('Unknown channel or channel mode')
    if cfg['presets']!=['normal','mixed_controls'] or cfg['default_preset'] not in cfg['presets']:raise ValueError('Unsupported preset')
    return cfg
