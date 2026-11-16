"""Configuration-driven preparation of the controlled dwell-world pilot."""
import hashlib
import json
from pathlib import Path
import shutil
from paper_b_protocol import load_protocol

def dump(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf8')

def prepare(root,base,protocol_path):
    protocol_path=protocol_path.resolve()
    if not protocol_path.is_relative_to(root):raise ValueError('Protocol must be stored in this workspace for input freezing')
    cfg=load_protocol(protocol_path)
    if base.exists():raise ValueError('Experiment already exists')
    base.mkdir(parents=True)
    subset_layout=None
    if cfg['schema_version']==2:
        from paper_b_subset_layout import derive
        subset_layout=derive(root,base,cfg)
    manifest=dict(schema_version=1,status='development',experiment_id=base.name,branches=[],native_run_limit=cfg['max_native_runs'],
                  deviations=cfg['notes'],input_hashes={},effective_protocol=cfg)
    names=[cfg['base_behavior_config'],str(protocol_path.relative_to(root)),
           'config/reference_camera_overrides.json','config/bund_reference.json','config/geometry/bund_behavior_layout.json',
           'scripts/run_bund_behavior_sdk.py','scripts/paper_b_runtime.py','scripts/bund_behavior_routes.py','scripts/bund_behavior_config.py',
           'scripts/reference_network_sdk.py','scripts/paper_b_pilot.py','scripts/paper_b_prepare.py','scripts/paper_b_protocol.py',
           'artifacts/bund_behavior/build_report.json','artifacts/bund_behavior/bund_behavior.mm']
    if subset_layout:names+=['scripts/paper_b_subset_layout.py',subset_layout]
    platform_file=None
    if 'platform_initialization' in cfg:
        from paper_b_platform_seed import prepare as prepare_platform
        platform_file=prepare_platform(root,base,cfg)
        names+=['scripts/paper_b_platform_seed.py',platform_file]
    for name in names:
        source=(root/name).resolve()
        if not source.is_relative_to(root):raise ValueError('Input outside workspace: '+name)
        manifest['input_hashes'][name]=hashlib.sha256(source.read_bytes()).hexdigest()
        dest=base/'source_snapshot'/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,dest)
    for scenario,remaining in cfg['remaining_dwell_s'].items():
        for control,definition in cfg['controls'].items():
            length=definition if cfg['schema_version']==1 else definition['duration_s']
            branch=base/scenario/control/'r0'
            behavior=json.loads((root/cfg['base_behavior_config']).read_text(encoding='utf8'))
            behavior.update(duration_s=cfg['cutoff_s']+cfg['horizon_s'],threads=cfg['threads'],seed=cfg['native_seed'],
                            arrival_start_s=cfg['arrival_start_s'],arrival_duration_s=cfg['arrival_duration_s'],
                            population=cfg['population'],control_windows=[])
            if 'frame_rate' in cfg:behavior['frame_rate']=cfg['frame_rate']
            if cfg['schema_version']==1:
                if length:behavior['control_windows']=[dict(start_s=cfg['cutoff_s'],end_s=cfg['cutoff_s']+length,channel_modes={str(cfg['control_channel']):'down_only'})]
            else:
                routes=cfg['routes'];behavior.update(geometry_layout=subset_layout,allowed_channel_ids=routes['allowed_channels'],up_channel_weights=routes['up_weights'],diverted_up_channel_weights=routes['up_weights'],down_channel_weights=routes['down_weights'],down_channel=8)
                baseline={str(ch):'two_way' if ch in routes['allowed_channels'] else 'closed' for ch in range(2,11)}
                finish=cfg['cutoff_s']+cfg['horizon_s']
                behavior['control_windows']=[dict(start_s=0,end_s=finish,channel_modes=baseline)]
                if length:
                    changed=dict(baseline,**definition['channel_modes'])
                    behavior['control_windows']=[dict(start_s=0,end_s=cfg['cutoff_s'],channel_modes=baseline),dict(start_s=cfg['cutoff_s'],end_s=cfg['cutoff_s']+length,channel_modes=changed),dict(start_s=cfg['cutoff_s']+length,end_s=finish,channel_modes=baseline)]
            config_path=branch/'behavior_config.json';dump(config_path,behavior)
            spec=dict(schema_version=1,experiment_id=base.name,scenario_id=scenario,control_id=control,replicate_id=0,
                      behavior_config=str(config_path),output_dir=str(branch),t0_s=cfg['cutoff_s'],history_s=cfg['history_s'],
                      remaining_dwell_s=remaining,cohort_limit=cfg['cohort_limit'],status='development')
            if 'cohort_selection_history_s' in cfg:spec['cohort_selection_history_s']=cfg['cohort_selection_history_s']
            if 'minimum_cutoff_active' in cfg:spec['minimum_cutoff_active']=cfg['minimum_cutoff_active']
            if 'minimum_cutoff_platform' in cfg:spec['minimum_cutoff_platform']=cfg['minimum_cutoff_platform']
            if platform_file:spec['platform_seed_file']=str(root/platform_file)
            dump(branch/'run_config.json',spec);manifest['branches'].append(str(branch/'run_config.json'))
    dump(base/'manifest.json',manifest);print(base,flush=True)
