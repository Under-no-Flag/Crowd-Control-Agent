"""Derive a 4-8 visitor loop using only existing native portals."""
import copy
import json
from pathlib import Path
from shapely.geometry import Point,mapping,shape,box

def derive(root,base,config):
    original=json.loads((root/config['base_behavior_config']).read_text(encoding='utf8'))
    data=json.loads((root/original['geometry_layout']).read_text(encoding='utf8'))
    reference=json.loads((root/'config/bund_reference.json').read_text(encoding='utf8'))
    for name in ['RW_Stair08_low','RW_Stair08_high']:
        row=copy.deepcopy(reference['portals'][name]);row['polygon']=mapping(Point(row['position'][0],row['position'][2]).buffer(row['half_width']))
        data['portals'][name]=row
    data['events']['channel_8']=dict(low='RW_Stair08_low',high='RW_Stair08_high',mid_portals=[],connections=['Stair08'])
    data['segments']['square_to_08']=[data['anchors']['chenyi_square'],'BC_P_371','RW_Stair08_low']
    data['segments']['beijing_to_08']=data['segments']['square_to_08'][:]
    data.update(channel_subset=[4,5,6,7,8],tour_terminal_portal='BC_P_246',platform_waypoints=['BC_P_238','BC_P_246'])
    dest=base/'geometry/behavior_layout.json';dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
    floors={f['name']:shape(f['polygon']) for f in data['network']['floors']}
    low=data['portals'][data['events']['channel_4']['high']]['position'][2]-10
    high=data['portals'][data['tour_terminal_portal']]['position'][2]+10
    area=dict(id='R_platform_4_8',floor='MainPlatform',geometry=mapping(floors['MainPlatform'].intersection(box(-10000,low,10000,high))))
    areas=[area]
    for ch in range(4,9):
        for side,floor in [('low','LowerPromenade'),('high','MainPlatform')]:
            p=data['portals'][data['events']['channel_'+str(ch)][side]]['position']
            areas.append(dict(id='mouth_'+str(ch)+'_'+side,floor=floor,geometry=mapping(floors[floor].intersection(Point(p[0],p[2]).buffer(15)))))
    for a in areas:a['area_m2']=shape(a['geometry']).area
    (base/'geometry/research_areas.json').write_text(json.dumps(dict(status='Provisional research regions, not A-Q; mouth buffers overlap and must not be summed',areas=areas),indent=2),encoding='utf8')
    return str(dest.relative_to(root))
