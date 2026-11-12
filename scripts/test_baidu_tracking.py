"""Test Baidu's hosted stateful tracking without persisting credentials."""
import argparse,base64,collections,datetime,hashlib,json,os,secrets,subprocess,time
from pathlib import Path
import requests

ROOT=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser();parser.add_argument('--frames-per-clip',type=int,default=100);parser.add_argument('--resume',type=Path);parser.add_argument('--camera');parser.add_argument('--crop',help='x,y,width,height');parser.add_argument('--scale',type=int,default=1);parser.add_argument('--video-dir',type=Path);parser.add_argument('--frames-dir',type=Path)
args=parser.parse_args()
env={}
for line in (ROOT/'.dev.env').read_text(encoding='utf-8-sig').splitlines():
    line=line.strip()
    if not line or line.startswith('#') or '=' not in line:continue
    k,v=line.removeprefix('export ').split('=',1);env[k.strip().lower()]=v.strip().strip('\"\'')
client_id=env.get('baidu_client_id');client_secret=env.get('baidu_client_secret')
if not client_id or not client_secret:raise SystemExit('Missing baidu_client_id or baidu_client_secret')
out=ROOT/'artifacts'/'baidu_tracking'/datetime.datetime.now().strftime('%Y%m%d_%H%M%S');out.mkdir(parents=True)
if args.resume:out=args.resume
session=requests.Session();token=None
report=dict(success=False,started_at=datetime.datetime.now().isoformat(),output_dir=str(out),auth_success=False,fps=5,clips=[],api_calls=0,limitations=['API boxes are head/shoulder detections, not verified ground contact points.','No detection-recall metric without visibility-aware labeled ground truth.'])
if args.resume:report=json.loads((out/'report.json').read_text(encoding='utf8'))
def clean(value):
    if isinstance(value,dict):return {k:clean(v) for k,v in value.items() if str(k).lower() not in ['access_token','refresh_token','client_secret','client_id']}
    if isinstance(value,list):return [clean(v) for v in value]
    if isinstance(value,str):
        for secret in [client_id,client_secret,token]:
            if secret:value=value.replace(secret,'[REDACTED]')
    return value
def persist():
    (out/'report.json').write_text(json.dumps(clean(report),ensure_ascii=False,indent=2),encoding='utf8')
persist()
try:
    r=session.post('https://aip.baidubce.com/oauth/2.0/token',data=dict(grant_type='client_credentials',client_id=client_id,client_secret=client_secret),timeout=30)
    auth=r.json();token=auth.get('access_token')
    if not token:
        report.update(auth_http_status=r.status_code,auth_error=clean(auth));persist();raise SystemExit('Baidu authentication failed; sanitized report saved')
    report.update(auth_success=True,token_expires_in=auth.get('expires_in'));persist();print('Baidu authentication succeeded',flush=True)
    cfg=json.loads((ROOT/'config/bund_reference.json').read_text())
    cfg['cameras']=[c for c in cfg['cameras'] if not args.camera or c['name']==args.camera]
    for c in cfg['cameras']:
        name=c['name'];video=(args.video_dir or ROOT/'artifacts/bund_reference/blender')/(name+'_blender.mp4')
        if any(c['name']==name and c['successful_frames']==args.frames_per_clip for c in report['clips']):continue
        folder=out/name;folder.mkdir();frames=folder/'frames';frames.mkdir()
        if args.frames_dir:
            from PIL import Image
            for index,source in enumerate(sorted((args.frames_dir/name).glob('*.png'))[:args.frames_per_clip]):
                with Image.open(source) as image:image.convert('RGB').save(frames/('%04d.jpg'%(index+1)),quality=95)
        else:
            subprocess.run(['ffmpeg','-y','-v','error','-i',str(video),'-vf','fps=5','-frames:v',str(args.frames_per_clip),'-q:v','2',str(frames/'%04d.jpg')],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
        if args.crop or args.scale!=1:
            from PIL import Image
            for path in frames.glob('*.jpg'):
                image=Image.open(path).convert('RGB')
                if args.crop:
                    x,y,w,h=map(int,args.crop.split(','));image=image.crop((x,y,x+w,y+h))
                if args.scale!=1:image=image.resize((image.width*args.scale,image.height*args.scale),Image.Resampling.LANCZOS)
                image.save(path,quality=95)
        from PIL import Image
        width,height=Image.open(next(frames.glob('*.jpg'))).size
        case=secrets.randbelow(2147483646)+1;counts=[];ids=collections.Counter();latencies=[];prev=set();shared=0;transitions=0
        clip=dict(name=name,case_id=case,source_video=str(video),source_sha256=hashlib.sha256(video.read_bytes()).hexdigest() if video.exists() else None,source_frames=str(args.frames_dir/name) if args.frames_dir else None,simulation_start_s=c['start'],requested_frames=args.frames_per_clip,successful_frames=0,errors=[],tracked_ids=0,crop=args.crop,scale=args.scale,input_resolution=[width,height])
        report['clips'].append(clip);persist();print('Testing',name,flush=True)
        with (folder/'responses.jsonl').open('w',encoding='utf8') as sink:
            for index,path in enumerate(sorted(frames.glob('*.jpg'))):
                started=time.monotonic();payload=dict(dynamic='true',case_id=case,case_init='true' if index==0 else 'false',image=base64.b64encode(path.read_bytes()).decode(),area=f'1,1,{width-1},1,{width-1},{height-1},1,{height-1}',show='false')
                try:
                    response=session.post('https://aip.baidubce.com/rest/2.0/image-classify/v1/body_tracking',params={'access_token':token},data=payload,timeout=30)
                    result=clean(response.json())
                except requests.RequestException as e:
                    clip['errors'].append(dict(frame=index,type=type(e).__name__,note='Request outcome unknown; stateful case stopped without retry'));persist();break
                elapsed=time.monotonic()-started;latencies.append(elapsed);report['api_calls']+=1
                rec=dict(frame=index,video_time_s=index/5,simulation_time_s=c['start']+index/5,http_status=response.status_code,latency_s=round(elapsed,4),response=result)
                sink.write(json.dumps(rec,ensure_ascii=False)+'\n');sink.flush()
                if response.status_code!=200 or 'error_code' in result:
                    clip['errors'].append(dict(frame=index,http_status=response.status_code,response=result));persist();break
                clip['successful_frames']+=1;counts.append(result.get('person_num',0))
                current={p.get('ID') for p in result.get('person_info',[]) if p.get('ID') is not None}
                ids.update(current)
                if prev:
                    shared+=len(current&prev);transitions+=len(prev)
                prev=current
                clip.update(tracked_ids=len(ids),last_person_num=counts[-1]);persist()
                if index%25==0:print(name,'frame',index,'count',counts[-1],'tracked IDs',len(ids),flush=True)
                time.sleep(max(0,.25-(time.monotonic()-started)))
        clip.update(person_count_min=min(counts) if counts else None,person_count_max=max(counts) if counts else None,person_count_mean=round(sum(counts)/len(counts),2) if counts else None,ids_seen_multiple_frames=sum(n>=2 for n in ids.values()),id_frame_counts=dict(ids),adjacent_id_retention=round(shared/transitions,4) if transitions else None,mean_latency_s=round(sum(latencies)/len(latencies),3) if latencies else None)
        persist()
        if clip['errors'] and clip['successful_frames']==0:
            # Permission/auth/quota failures do not need repeating on more clips.
            break
    report['success']=len(report['clips'])==len(cfg['cameras']) and all(c['successful_frames']==args.frames_per_clip and not c['errors'] for c in report['clips'])
except (requests.RequestException,ValueError) as e:
    report['failure_type']=type(e).__name__
finally:
    report['finished_at']=datetime.datetime.now().isoformat();persist();session.close()
print('BAIDU_TEST_RESULT',json.dumps(dict(success=report['success'],auth_success=report['auth_success'],api_calls=report['api_calls'],report=str(out/'report.json')),ensure_ascii=False),flush=True)
raise SystemExit(0 if report['success'] else 1)
