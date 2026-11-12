"""Summarize sanitized responses and make inspectable tracking overlays."""
import argparse,json,collections
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser();parser.add_argument('run',nargs='?');args=parser.parse_args()
run=Path(args.run) if args.run else sorted((root/'artifacts/baidu_tracking').iterdir())[-1]
report=json.loads((run/'report.json').read_text())
font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',15)
canvas=Image.new('RGB',(1920,390*max(1,len(report['clips']))),'white');draw=ImageDraw.Draw(canvas)
lines=['# Baidu hosted tracking test','',f"Authentication: {report['auth_success']}; full test completed: {report['success']}; API calls: {report['api_calls']}.",'','| Clip | Successful frames | Detected count min/max/mean | Track IDs | IDs observed >=2 frames |','| --- | ---: | --- | ---: | ---: |']
for row,c in enumerate(report['clips']):
    folder=run/c['name'];records=[json.loads(line) for line in (folder/'responses.jsonl').read_text(encoding='utf8').splitlines()]
    if not records:continue
    counts=[r['response']['person_num'] for r in records if 'person_num' in r['response']];ids=collections.Counter(p['ID'] for r in records for p in r['response'].get('person_info',[]) if 'ID' in p)
    c.update(person_count_min=min(counts) if counts else None,person_count_max=max(counts) if counts else None,person_count_mean=round(sum(counts)/len(counts),2) if counts else None,ids_seen_multiple_frames=sum(v>=2 for v in ids.values()),tracked_ids=len(ids))
    lines.append(f"| {c['name']} | {c['successful_frames']} | {c.get('person_count_min')}/{c.get('person_count_max')}/{c.get('person_count_mean')} | {c['tracked_ids']} | {c.get('ids_seen_multiple_frames')} |")
    for col,index in enumerate([0,len(records)//2,len(records)-1]):
        rec=records[index];frame=rec['frame'];image=Image.open(folder/'frames'/('%04d.jpg'%(frame+1))).convert('RGB');d=ImageDraw.Draw(image)
        for person in rec['response'].get('person_info',[]):
            box=person.get('location',{});x=box.get('left',0);y=box.get('top',0);w=box.get('width',0);h=box.get('height',0)
            d.rectangle((x,y,x+w,y+h),outline=(255,25,25),width=3);d.text((x,y-18),str(person.get('ID','?')),font=small,fill='red')
        image.save(folder/('overlay_%03d.jpg'%frame))
        thumb=image.resize((640,360));canvas.paste(thumb,(col*640,row*390+30))
        text=f"{c['name']}  t={rec['video_time_s']:.1f}s  detected={rec['response'].get('person_num','?')} tracks={len(rec['response'].get('person_info',[]))}"
        draw.text((col*640+8,row*390+5),text,font=font,fill='black')
canvas.save(run/'tracking_contact_sheet.jpg',quality=93)
(run/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
lines+=['','The returned counts are detector outputs, not labeled ground truth. No recall, precision, IDF1, world-position accuracy or speed accuracy is established by this test. Track IDs are scoped to each case, not cross-camera IDs.','', 'Visual inspection is required: small rendered pedestrians and head/shoulder-oriented detection may limit this API. Coordinates have not been mapped to the ground plane.','', 'Credentials and OAuth tokens are never stored in this output.']
(run/'summary.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
print('\n'.join(lines))
