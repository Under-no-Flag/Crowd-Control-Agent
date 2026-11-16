"""Retain a global fraction of optional guide portals, protecting functional goals."""
import math
from bund_behavior_routes import trip,after_zhongshan

def thin_nodes(layout,fraction):
    portals=layout['portals']
    mandatory={n for n in portals if not n.startswith('BC_P_')}|set(layout['anchors'].values())
    optional=set(portals)-mandatory;count=max(1,round(len(optional)*fraction)) if optional else 0
    plans=[]
    for origin in layout['parameters']['population']:
        for channel in range(2,8):
            direct=trip(layout,origin,channel)
            index=next(i for i,r in enumerate(direct) if r.get('event')=='queue' and r.get('queue')=='zhongshan')
            for plan in [direct,direct[:index+1]+after_zhongshan(layout,origin,channel,True)]:
                names=[r['node'] for r in plan if 'node' in r];cum=[0.]
                for a,b in zip(names,names[1:]):cum.append(cum[-1]+math.dist(portals[a]['position'],portals[b]['position']))
                plans.append((names,cum))
    retained=set(mandatory);selected=[]
    while len(selected)<min(count,len(optional)):
        best=None
        for names,cum in plans:
            indices=[i for i,n in enumerate(names) if n in retained]
            for a,b in zip(indices,indices[1:]):
                candidates=[i for i in range(a+1,b) if names[i] not in retained]
                if not candidates:continue
                mid=(cum[a]+cum[b])/2;i=min(candidates,key=lambda i:abs(cum[i]-mid));score=cum[b]-cum[a]
                if best is None or score>best[0]:best=(score,names[i])
        if best is None:break
        retained.add(best[1]);selected.append(best[1])
    removed=set(portals)-retained
    for key,names in layout['segments'].items():layout['segments'][key]=[n for n in names if n in retained]
    layout['portals']={n:r for n,r in portals.items() if n in retained}
    gaps=[]
    for names,cum in plans:
        nodes=[n for n in names if n in retained]
        gaps.extend(math.dist(portals[a]['position'],portals[b]['position']) for a,b in zip(nodes,nodes[1:]))
    layout['node_reduction']=dict(original_portals=len(portals),functional_nodes=len(mandatory),original_intermediate_nodes=len(optional),retained_intermediate_nodes=len(selected),retained_portals=len(retained),requested_fraction=fraction,actual_fraction=len(selected)/len(optional) if optional else 0,removed_nodes=sorted(removed),retained_intermediate_node_names=selected,max_retained_target_gap_m=max(gaps))
    return layout
