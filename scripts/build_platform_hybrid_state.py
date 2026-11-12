"""Count observations + causal tracks -> mutually exclusive hybrid state. No truth."""
import json,collections,hashlib,os
from pathlib import Path
import numpy as np
from hybrid_geometry import HybridGeometry,ROOT,hybrid_output

def allocate(total,weights):
    w=np.maximum(np.asarray(weights,dtype=float),0)
    if not w.sum():w=np.ones(len(w))
    exact=w/w.sum()*int(total);n=np.floor(exact).astype(int)
    for i in np.argsort(-(exact-n),kind='stable')[:int(total)-int(n.sum())]:n[i]+=1
    assert int(n.sum())==int(total)
    return n.tolist()

def build(output=None,counts_path=None,dynamic_path=None,coarse_path=None):
    out=Path(output or hybrid_output());out.mkdir(parents=True,exist_ok=True);cfg=json.loads((ROOT/'config/platform_hybrid.json').read_text());h=HybridGeometry();base=hybrid_output();provider=os.environ.get('HYBRID_COUNT_SOURCE','baidu-roi');is_density=provider=='dm-count'
    support=json.loads((base/'region_support.json').read_text());names=list(support);definitions=json.loads((base/'roi_definitions.json').read_text());polys={r['id']:r['image_polygon'] for r in definitions}
    counts_source=Path(counts_path or base/'count_responses.jsonl');dynamic_source=Path(dynamic_path or ROOT/'artifacts/baidu_tracking/20261111_131039/02_platform34/responses.jsonl')
    # Discard unavailable/future records before accessing detector/count fields.
    counts=[r for r in map(json.loads,counts_source.read_text().splitlines()) if r['observed_at_s']<=cfg['state_time_s']+1e-6 and r['available_at_s']<=cfg['state_time_s']+1e-6]
    dynamic=[r for r in map(json.loads,dynamic_source.read_text(encoding='utf8').splitlines()) if r['simulation_time_s']<=cfg['state_time_s']+1e-6]
    coarse_source=Path(coarse_path or base/'coarse_count_responses.jsonl')
    coarse=[] if is_density else [r for r in map(json.loads,coarse_source.read_text().splitlines()) if r['observed_at_s']<=cfg['state_time_s']+1e-6 and r['available_at_s']<=cfg['state_time_s']+1e-6]
    original=json.loads((ROOT/'artifacts/platform_1000/initializer/estimated_state.json').read_text());assert original['provenance']['reference_truth_read'] is False
    assert original['issue_time_s']==cfg['state_time_s']
    assert hashlib.sha256(Path(original['provenance']['api_response_file']).read_bytes()).hexdigest()==original['provenance']['api_sha256']
    assert counts and abs(counts[-1]['observed_at_s']-cfg['state_time_s'])<1e-6
    modes={n:'GROUP' for n in names};low_since={n:None for n in names};high_since={n:None for n in names};hist=[];parent_audit=[]
    for rec in counts:
        assert rec['roi_valid'] and len(rec['response']['area_counts'])==len(names)
        now=rec['observed_at_s'];raw=rec['response']['area_counts'];target=allocate(round(rec['response']['person_num']),raw)
        if not is_density and abs(now-cfg['state_time_s'])<1e-6:
            parent=coarse[-1];assert abs(parent['observed_at_s']-now)<1e-6
            parent_targets=allocate(parent['response']['person_num'],parent['response']['area_counts']);target=[0]*len(names)
            for pr in range(2):
                for pc in range(4):
                    ix=[(pr*2+dr)*8+pc*2+dc for dr in range(2) for dc in range(2)];allocated=allocate(parent_targets[pr*4+pc],[raw[i] for i in ix])
                    for i,n in zip(ix,allocated):target[i]=n
                    parent_audit.append(dict(parent_id=f'roi_{pr}_{pc}',raw_parent=parent['response']['area_counts'][pr*4+pc],reconciled_parent=parent_targets[pr*4+pc],raw_children=sum(raw[i] for i in ix),child_targets=allocated))
        seen={n:collections.Counter() for n in names};times={n:{} for n in names}
        for frame in dynamic:
            t=frame['simulation_time_s']
            if t<now-1-1e-6 or t>now+1e-6:continue
            for d in frame['response'].get('person_info',[]):
                b=d['location'];owner=h.owner_pixel([b['left']+b['width']/2,b['top']+b['height']/2])
                if owner:
                    seen[owner][d['ID']]+=1;times[owner][d['ID']]=t
        regions=[]
        for i,name in enumerate(names):
            area=support[name]['area_m2'];rho=target[i]/area if area>0 else None
            stable=sum(n>=cfg['minimum_recent_observations'] and now-times[name][aid]<=cfg['maximum_track_staleness_s']+1e-6 for aid,n in seen[name].items());q=stable/max(len(seen[name]),1)
            surface_area=collections.Counter()
            for cell in support[name]['cells']:surface_area[cell['surface']]+=cell['area_m2']
            dominant=max(surface_area.values(),default=0)/max(area,1e-9);joint=dominant<.9
            low=area>0 and rho<cfg['low_density_below_ppm2'] and q>=cfg['minimum_track_stability_ratio'] and stable>=cfg['minimum_individual_tracks'] and not joint
            high=area>0 and rho>=cfg['high_density_at_least_ppm2']
            low_since[name]=(now if low_since[name] is None else low_since[name]) if low else None
            high_since[name]=(now if high_since[name] is None else high_since[name]) if high else None
            if not area:modes[name]='UNKNOWN';reason='no_legal_visible_support'
            elif low_since[name] is not None and now-low_since[name]>=cfg['individual_entry_seconds']-1e-6:modes[name]='INDIVIDUAL';reason='low_density_stable_tracks'
            elif joint:modes[name]='GROUP';reason='joint_surface_count'
            elif high_since[name] is not None and now-high_since[name]>=cfg['group_entry_seconds']-1e-6:modes[name]='GROUP';reason='high_density'
            elif q<cfg['minimum_track_stability_ratio']:modes[name]='GROUP';reason='tracking_unreliable'
            else:reason='hysteresis_or_transition'
            regions.append(dict(id=name,image_polygon=polys[name],count=target[i],raw_count=raw[i],count_adjustment=target[i]-raw[i],area_m2=area,area_definition='0.4m midpoint quadrature on walkable slope surfaces; head-height static depth visibility; boundary discretization uncalibrated',density_ppm2=rho,mode=modes[name],mode_reason=reason,density_class='unknown' if rho is None else ('high' if high else ('low' if rho<1 else 'transition')),tracking_stability_ratio=q,stable_raw_tracks=stable,surface_areas_m2=dict(surface_area),joint_surface_count=joint,static_occluded_area_m2=support[name]['static_occluded_area_m2'],unseen_population=None))
        hist.append(dict(time_s=now,regions=regions,raw_sum=sum(raw),reconciled_sum=sum(target),api_union=rec['response']['person_num']))
    individuals=[];groups=[];unresolved=[];excluded=[];eligible=collections.defaultdict(list);motion=collections.defaultdict(list)
    for a in original['agents']:
        assert a['available_at_s']<=cfg['state_time_s']+1e-6
        p=a['position_mean_m'];rid=h.owner(p)
        if rid is None or not h.visible(p):excluded.append(dict(id=a['estimated_id'],reason='outside_static_visible_support'));continue
        motion[rid].append(a)
        uv,z=h.project(p);row,col=map(int,rid.split('_')[1:]);distance=min(uv[0]-h.xe[col],h.xe[col+1]-uv[0],uv[1]-h.ye[row],h.ye[row+1]-uv[1])
        if a['staleness_s']<=cfg['maximum_track_staleness_s']+1e-6 and distance>=cfg['individual_boundary_guard_pixels']:eligible[rid].append(dict(a,ownership_region=rid,source_kind='observed_individual'))
        else:excluded.append(dict(id=a['estimated_id'],reason='stale_or_boundary_guard',region=rid))
    for region in hist[-1]['regions']:
        rid=region['id'];N=region['count'];members=eligible[rid]
        if region['mode']=='INDIVIDUAL':
            if len(members)>N:
                region.update(mode='UNKNOWN',mode_reason='count_track_conflict');unresolved.append(dict(region=rid,count=N,reason='count_track_conflict'));continue
            individuals.extend(members);region['individuals_initialized']=len(members)
            if N>len(members):unresolved.append(dict(region=rid,count=N-len(members),reason='unexplained_low_density_count'))
        elif region['mode']=='GROUP':
            components=['north','south','east','west','stationary'];direction=collections.Counter();speeds=collections.defaultdict(list)
            for a in motion[rid]:
                v=np.array(a['velocity_mean_mps'])[[0,2]];speed=float(np.linalg.norm(v))
                label='stationary' if speed<.12 else (('east' if v[0]>0 else 'west') if abs(v[0])>abs(v[1]) else ('north' if v[1]>0 else 'south'))
                direction[label]+=1;speeds[label].append(speed)
            alpha=np.array([direction[c]+cfg['direction_pseudocount'] for c in components]);prob=alpha/alpha.sum()
            if not sum(direction.values()):prob=np.array([.35,.35,.1,.1,.1])
            groups.append(dict(id='group:'+rid,ownership_region=rid,count=N,count_sensitivity_range=[max(0,round(N*(1-cfg['count_scenario_fraction']))),round(N*(1+cfg['count_scenario_fraction']))],count_interval_status='uncalibrated sensitivity scenario, not confidence interval',density_ppm2=region['density_ppm2'],mode_reason=region['mode_reason'],direction_mixture={c:float(p) for c,p in zip(components,prob)},direction_observed_tracks=dict(direction),speed_mean_mps={c:float(np.median(speeds[c])) if len(speeds[c])>=2 else (0 if c=='stationary' else cfg['group_prior_speed_mps']) for c in components},motion_source_ids=[a['estimated_id'] for a in motion[rid]],motion_status='biased observed subset plus explicit pseudocounts; not validated group flow',boundary_flow=None,boundary_flow_status='unidentified',position_detail_source='uniform visible walkable-area prior within joint ROI; not measured per-person positions',final_destination_status='unknown'))
        else:unresolved.append(dict(region=rid,count=N,reason=region['mode_reason']))
    modeled=len(individuals)+sum(g['count'] for g in groups);unexplained=sum(r['count'] for r in unresolved);union=round(counts[-1]['response']['person_num']) if is_density else coarse[-1]['response']['person_num'];assert modeled+unexplained==union
    snapshot=dict(camera_id=cfg['camera_id'],state_time_s=cfg['state_time_s'],issue_time_s=cfg['state_time_s'],availability_model=cfg['availability_model'],regions=hist[-1]['regions'],individuals=individuals,groups=groups,unknown_regions=unresolved,excluded_individual_tracks=excluded,unobserved_population=None,consistency_checks=dict(modeled_population=modeled,unexplained_observed_count=unexplained,count_union=union,count_mass_residual=modeled+unexplained-union,raw_parent_sum=None if is_density else sum(coarse[-1]['response']['area_counts']),parent_union_residual=None if is_density else sum(coarse[-1]['response']['area_counts'])-union,raw_child_sum=sum(counts[-1]['response']['area_counts']),parent_reconciliation=parent_audit,individual_ids_unique=len({a['estimated_id'] for a in individuals})==len(individuals),exclusive_region_ownership=True),goals=original['goals'],protocol=cfg,source_plan_agent_id=cfg['source_plan_agent_id'],provenance=dict(reference_truth_read=False,count_source=provider,static_response_sha256=hashlib.sha256(counts_source.read_bytes()).hexdigest(),dynamic_response_sha256=hashlib.sha256(dynamic_source.read_bytes()).hexdigest(),static_background_depth='artifacts/platform_1000/blender/02_platform34_environment.exr',depth_convention='camera-forward Z; numerically checked against known static floor points'))
    if is_density:
        snapshot['consistency_checks']['density_mass_accounting']=counts[-1]['mass_accounting']
        snapshot['consistency_checks']['integer_rounding_delta']=union-counts[-1]['response']['person_num']
    (out/'hybrid_initial_state.json').write_text(json.dumps(snapshot,indent=2));(out/'mode_history.json').write_text(json.dumps(hist,indent=2));print('HYBRID_STATE',dict(modes=dict(collections.Counter(r['mode'] for r in snapshot['regions'])),density_classes=dict(collections.Counter(r['density_class'] for r in snapshot['regions'])),individuals=len(individuals),anonymous=sum(g['count'] for g in groups),unexplained=unexplained,union=union));return snapshot
if __name__=='__main__':build()
