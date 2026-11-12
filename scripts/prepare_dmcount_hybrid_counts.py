"""Integrate DM-Count cell mass into the existing partition, with exact mass audit.

No inference here; inference must run in alphapose using the tested script.
No truth, total-population prior, background subtraction or Baidu counts are read.
"""
import json,hashlib
from pathlib import Path
import numpy as np
from hybrid_geometry import ROOT,hybrid_output

def integrate_mass(mass,stride,xedges,yedges):
    mass=np.asarray(mass,dtype=np.float64)
    if mass.ndim!=2 or not np.isfinite(mass).all() or (mass<0).any():raise ValueError('Invalid nonnegative count-mass matrix')
    x=np.arange(mass.shape[1])*stride;y=np.arange(mass.shape[0])*stride
    wx=np.array([np.maximum(0,np.minimum(x+stride,b)-np.maximum(x,a))/stride for a,b in zip(xedges,xedges[1:])])
    wy=np.array([np.maximum(0,np.minimum(y+stride,b)-np.maximum(y,a))/stride for a,b in zip(yedges,yedges[1:])])
    if (wx.sum(0)>1+1e-9).any() or (wy.sum(0)>1+1e-9).any():raise ValueError('Overlapping count ownership')
    counts=wy@mass@wx.T;outside=float((mass*(1-wy.sum(0)[:,None]*wx.sum(0)[None,:])).sum())
    audit=dict(full_image_mass=float(mass.sum()),assigned_region_mass=float(counts.sum()),unassigned_image_border_mass=outside,mass_residual=float(mass.sum()-counts.sum()-outside))
    assert abs(audit['mass_residual'])<1e-8
    return counts.ravel().tolist(),audit

def prepare():
    out=hybrid_output();out.mkdir(parents=True,exist_ok=True);cfg=json.loads((ROOT/'config/platform_hybrid.json').read_text());model_cfg=json.loads((ROOT/'config/platform_dmcount.json').read_text());path=out/'inference/dm-count/report.json';inference=json.loads(path.read_text(encoding='utf8'))
    assert inference['status']=='complete' and inference['model']=='dm-count'
    assert 'alphapose' in inference['environment']['prefix'].lower()
    assert inference['weight_sha256']==model_cfg['weight_sha256']
    assert model_cfg['frame_indices']==cfg['count_frame_indices']
    assert hashlib.sha256((ROOT/inference['weight']).read_bytes()).hexdigest()==inference['weight_sha256']
    assert hashlib.sha256((ROOT/'artifacts/crowd_counting/vendor/DM-Count/models.py').read_bytes()).hexdigest()==inference['source_sha256']
    assert inference['protocol']['output_stride']==8 and inference['protocol']['strict_weight_load'] and inference['protocol']['max_side']==0
    assert inference['protocol']['tile_core']==model_cfg['tile_core']==768 and inference['protocol']['halo']==model_cfg['halo']==64
    records=[];definitions=[];xe,ye=cfg['image_x_edges'],cfg['image_y_edges']
    for r in range(len(ye)-1):
        for c in range(len(xe)-1):definitions.append(dict(id=f'roi_{r}_{c}',image_polygon=[[xe[c],ye[r]],[xe[c+1],ye[r]],[xe[c+1],ye[r+1]],[xe[c],ye[r+1]]]))
    for row in inference['rows']:
        if row['scene']!='dense' or row['frame_index'] not in cfg['count_frame_indices']:continue
        density=ROOT/row['density_file'];image=ROOT/row['image'];assert hashlib.sha256(density.read_bytes()).hexdigest()==row['density_sha256'];assert hashlib.sha256(image.read_bytes()).hexdigest()==row['image_sha256']
        with np.load(density,allow_pickle=False) as f:
            assert f['original_size'].tolist()==f['inference_size'].tolist()==[3840,2160]
            stride=int(f['stride']);mass=f['count_mass'];assert mass.shape==(270,480) and stride==8
            counts,audit=integrate_mass(mass,stride,xe,ye);assert abs(audit['full_image_mass']-row['predicted_count'])<1e-5
        t=row['simulation_time_s'];assert abs(t-(70+row['frame_index']/5))<1e-6 and t<=cfg['state_time_s']+1e-6
        records.append(dict(frame=row['frame_index'],observed_at_s=t,available_at_s=t,availability_model=cfg['availability_model'],success=True,roi_valid=True,count_source='dm-count',response=dict(area_counts=counts,person_num=audit['assigned_region_mass']),mass_accounting=audit,density_file=str(density),density_sha256=row['density_sha256'],image_sha256=row['image_sha256'],inference_time_s=row['infer_and_copy_s']))
    records.sort(key=lambda r:r['frame']);assert [r['frame'] for r in records]==cfg['count_frame_indices']
    (out/'count_responses.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in records));(out/'roi_definitions.json').write_text(json.dumps(definitions,indent=2))
    empty=json.loads((ROOT/'artifacts/crowd_counting/empty_control/dm-count/report.json').read_text())
    report=dict(success=True,provider='dm-count',image_api_calls=0,inference_frames=len(records),inference_report=str(path),inference_report_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),weight_sha256=inference['weight_sha256'],environment=inference['environment'],protocol=inference['protocol'],density_units='persons per output 8x8 image cell; integrate by fractional overlap; not persons/m2',integer_allocation='round assigned global mass once, largest-remainder regional allocation',background_control_raw_count=empty['rows'][0]['predicted_count'],background_subtraction_applied=False,mass_accounting=[r['mass_accounting'] for r in records],no_baidu_roi_counts_used=True)
    (out/'count_report.json').write_text(json.dumps(report,indent=2));print('DM_COUNT_REPLACEMENT',records[-1]['mass_accounting'])
if __name__=='__main__':prepare()
