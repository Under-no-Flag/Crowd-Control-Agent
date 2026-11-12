"""Causal 1Hz static ROI observations; reuse the 5Hz dynamic API cache."""
import json,hashlib,argparse
from pathlib import Path
from baidu_body_client import BaiduBodyClient
parser=argparse.ArgumentParser();parser.add_argument('--coarse',action='store_true');args=parser.parse_args()
root=Path(__file__).resolve().parents[1];cfg=json.loads((root/'config/platform_hybrid.json').read_text());out=root/'artifacts/platform_hybrid';out.mkdir(exist_ok=True);prefix='coarse_' if args.coarse else ''
if args.coarse:
    for key in ['image_x_edges','image_y_edges','count_frame_indices']:cfg[key]=cfg['coarse_'+key]
xe,ye=cfg['image_x_edges'],cfg['image_y_edges'];rois=[]
for row in range(len(ye)-1):
    for col in range(len(xe)-1):
        x0,x1=xe[col:col+2];y0,y1=ye[row:row+2];rois.append(dict(id=f'roi_{row}_{col}',image_polygon=[[x0,y0],[x1,y0],[x1,y1],[x0,y1]]))
(out/(prefix+'roi_definitions.json')).write_text(json.dumps(rois,indent=2));client=BaiduBodyClient(root);results=[]
try:
    with (out/(prefix+'count_responses.jsonl')).open('w') as sink:
        for index in cfg['count_frame_indices']:
            path=root/f'artifacts/baidu_tracking/20261111_131039/02_platform34/frames/{index+1:04d}.jpg';batches=[];counts=[]
            for start in range(0,len(rois),8):
                subset=rois[start:start+8];area=';'.join(','.join(str(c) for xy in r['image_polygon'] for c in xy) for r in subset);response=client.count(path,area);batches.append(response)
                batch_counts=response.get('response',{}).get('area_counts',[])
                if not response['success'] or len(batch_counts)!=len(subset):break
                counts.extend(batch_counts)
            rec=dict(frame=index,observed_at_s=70+index/5,available_at_s=70+index/5,availability_model=cfg['availability_model'],image_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),batches=batches,success=all(b['success'] for b in batches),response=dict(area_counts=counts,person_num=sum(b.get('response',{}).get('person_num',0) for b in batches)))
            rec['roi_valid']=rec['success'] and len(counts)==len(rois) and all(isinstance(n,(int,float)) and n>=0 for n in counts)
            sink.write(json.dumps(rec)+'\n');sink.flush();results.append(rec)
            print('STATIC_ROI',index,rec['roi_valid'],counts,rec.get('response',{}).get('person_num'),flush=True)
            if not rec['roi_valid']:break
finally:client.close()
report=dict(success=len(results)==len(cfg['count_frame_indices']) and all(r['roi_valid'] for r in results),calls=sum(len(r['batches']) for r in results),protocol_sha256=hashlib.sha256((root/'config/platform_hybrid.json').read_bytes()).hexdigest(),static_api='body_num',dynamic_api_cache='artifacts/baidu_tracking/20261111_131039/02_platform34/responses.jsonl',rois=len(rois))
(out/(prefix+'count_report.json')).write_text(json.dumps(report,indent=2));print('HYBRID_COUNTS',report['success']);raise SystemExit(0 if report['success'] else 1)
