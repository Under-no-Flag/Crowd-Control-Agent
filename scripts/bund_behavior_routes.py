"""Shared itinerary contract for native GUI journeys and timed SDK control."""
import math

def add_nodes(out,names,stage):
    for name in names:
        if not out or out[-1].get('node')!=name:out.append(dict(node=name,stage=stage))

def return_leg(layout,origin,down_channel=None):
    s=layout['segments'];c={r['name']:r for r in layout['overlay']['connections']};out=[]
    if layout.get('channel_subset'):
        low=layout['events']['channel_'+str(down_channel)]['low'];z=layout['portals'][low]['position'][2]
        endpoint=c['BC_ChenYiWestStair']['end_portals'][-1];end_z=layout['portals'][endpoint]['position'][2]
        names=[n for n in s['lower_return'] if min(z,end_z)<layout['portals'][n]['position'][2]<max(z,end_z)]
        names.sort(key=lambda n:layout['portals'][n]['position'][2],reverse=z>end_z)
        add_nodes(out,names+[endpoint],'lower_return')
    else:add_nodes(out,s['lower_return'],'lower_return')
    add_nodes(out,list(reversed(c['BC_ChenYiWestStair']['end_portals'])),'return_stair')
    add_nodes(out,s['road_return'],'return_crossing')
    add_nodes(out,list(reversed(c['BC_CrossNanjingSouth']['end_portals'])),'return_crossing')
    add_nodes(out,s['back_to_nanjing'],'nj_return')
    add_nodes(out,list(reversed(s['nj_henan_to_east'])),'nj_return')
    add_nodes(out,list(reversed(s['henan_cross'])),'nj_return')
    if origin=='west_end':add_nodes(out,list(reversed(s['nj_west_to_henan'])),'nj_return')
    out.append(dict(node=layout['anchors']['exit_west' if origin=='west_end' else 'exit_henan'],stage='exit'))
    out.append(dict(event='exit'))
    return out

def up_and_return(layout,origin,channel,north=False,down_channel=None):
    s=layout['segments'];e=layout['events'];out=[]
    add_nodes(out,s[('beijing_to_' if north else 'square_to_')+f'{channel:02d}'],'approach_channel')
    row=e[f'channel_{channel}'];out.append(dict(event='channel_entry',channel=channel,north=north))
    add_nodes(out,[row['low']]+row['mid_portals']+[row['high']],'up_channel')
    out.append(dict(event='up_complete',channel=channel))
    if layout.get('channel_subset'):
        if channel not in layout['channel_subset'] or down_channel not in layout['channel_subset']:raise ValueError('Route outside allowed channel subset')
        terminal=layout['tour_terminal_portal'];start_z=layout['portals'][row['high']]['position'][2]
        waypoints=layout['platform_waypoints'];stop_z=layout['portals'][terminal]['position'][2]
        add_nodes(out,[n for n in waypoints if start_z<layout['portals'][n]['position'][2]<stop_z]+[terminal],'platform_tour')
        out.append(dict(event='viewing_stop',seconds=layout['parameters']['viewing_stop_s']))
        down=e['channel_'+str(down_channel)];down_z=layout['portals'][down['high']]['position'][2]
        add_nodes(out,[n for n in reversed(waypoints) if down_z<layout['portals'][n]['position'][2]<stop_z]+[down['high']],'approach_down_channel')
        out.append(dict(event='down_entry',channel=down_channel))
        add_nodes(out,list(reversed(down['mid_portals']))+[down['low']],'down_channel')
        out.append(dict(event='down_complete',channel=down_channel));out+=return_leg(layout,origin,down_channel)
        return out
    for k,name in enumerate(s[f'tour_{channel:02d}']):
        add_nodes(out,[name],'platform_tour')
    out.append(dict(event='down_entry',channel=10))
    row=e['channel_10'];add_nodes(out,[row['high']],'platform_tour')
    out.append(dict(event='viewing_stop',seconds=layout['parameters']['viewing_stop_s']))
    add_nodes(out,list(reversed(row['mid_portals']))+[row['low']],'down_channel')
    out.append(dict(event='down_complete',channel=10));out+=return_leg(layout,origin)
    return out

def after_zhongshan(layout,origin,channel,north=False,down_channel=None):
    s=layout['segments'];c={r['name']:r for r in layout['overlay']['connections']};out=[]
    if north:
        add_nodes(out,s['north_approach'],'north_diversion')
        add_nodes(out,c['BC_NorthSidewalkJoin']['end_portals'],'north_diversion')
        add_nodes(out,s['west_to_beijing'],'north_diversion')
        add_nodes(out,c['BC_CrossBeijing']['end_portals'],'beijing_crossing')
    else:
        add_nodes(out,s['east_to_cross'],'direct_crossing')
        add_nodes(out,c['BC_CrossNanjingSouth']['end_portals'],'direct_crossing')
        add_nodes(out,s['road_to_cy_stair'],'square_approach')
        add_nodes(out,c['BC_ChenYiWestStair']['end_portals'],'square_approach')
        add_nodes(out,s['stair_to_square'],'square_approach')
    out.append(dict(event='choose_up',north=north))
    out+=up_and_return(layout,origin,channel,north,down_channel)
    return out

def trip(layout,origin,channel,down_channel=None):
    s=layout['segments'];out=[]
    if origin=='west_end':add_nodes(out,s['nj_west_to_henan'],'nj_out')
    else:add_nodes(out,[layout['anchors']['entry_henan']],'nj_out')
    out.append(dict(event='queue',queue='henan'))
    add_nodes(out,s['henan_cross'],'nj_out')
    add_nodes(out,s['nj_henan_to_east'],'nj_out')
    out.append(dict(event='queue',queue='zhongshan'))
    out+=after_zhongshan(layout,origin,channel,down_channel=down_channel)
    return out

def allocate(count,weights):
    values=[(int(k),count*float(v)/sum(weights.values())) for k,v in weights.items()]
    result={k:int(math.floor(v)) for k,v in values}
    for k,v in sorted(values,key=lambda p:p[1]-math.floor(p[1]),reverse=True)[:count-sum(result.values())]:result[k]+=1
    return result
