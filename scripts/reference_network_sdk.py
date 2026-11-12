"""Apply the derived passage network and retain explicit connector goals."""
import ast
import copy
import xml.etree.ElementTree as ET


def geometry(mm,row):
    vertices=[mm.Vec3d(*p) for p in row['vertices']]
    return mm.MeshGeometry.create([mm.Tri3d(vertices[a],vertices[b],vertices[c]) for a,b,c in row['faces']])


def apply_network(mm,project,network):
    names=set(network['revision']['added_objects'])
    changed=set(network['revision']['modified_original_objects'])
    existing={obj.get_name():obj for obj in list(project.get_stairs())+list(project.get_ramps())}
    for row in network['floors']:
        if row['name'] in changed:
            project.get_floor(row['name']).set_geometry(geometry(mm,row))
        elif row['name'] in names:
            obj=project.create_floor(row['name'],geometry(mm,row));obj.set_visible(False)
    for row in network['connections']:
        if row['name'] in names:
            obj=getattr(project,'create_'+row['kind'])(row['name'],geometry(mm,row))
            obj.set_direction(mm.ConnectionObjectDirection.TWO_WAY)
            obj.set_gated(False);obj.set_visible(False)
        else:
            obj=existing[row['name']]
            if row['name'] in ['Stair04','Stair05','Stair06','Ramp07','Stair08']:
                if obj.get_direction()!=mm.ConnectionObjectDirection.TWO_WAY or obj.is_gated():
                    raise RuntimeError('Existing passage is not ungated two-way: '+row['name'])


def preserve_source_objects(source,target,excluded=()):
    tree=ET.parse(target);objects=tree.getroot().find('Objects')
    original=ET.parse(source).getroot().find('Objects')
    kept=0
    for ob in original:
        if ob.tag in excluded:continue
        new=objects.find(ob.tag)
        if new is None:raise RuntimeError('Missing source object '+ob.tag)
        index=list(objects).index(new);objects.remove(new);objects.insert(index,copy.deepcopy(ob));kept+=1
    tree.write(target,encoding='UTF-8',xml_declaration=True)
    return kept


def patch_connector_goals(path,network):
    tree=ET.parse(path);objects=tree.getroot().find('Objects')
    for row in network['connections']:
        if row['name'] not in network['revision']['added_objects']:continue
        body=objects.find(row['name']+'/Body')
        points=[p for line in row['explicit_goal_lines'] for p in line]
        body.find('Attributes/AttrCEActorGoalPointPositions/Data').set('v','['+','.join('%.9f'%x for p in points for x in p)+']')
        values=ast.literal_eval(body.find('Geometry/Geometry0/Vertices').get('v'))
        vertices=[values[i:i+3] for i in range(0,len(values),3)]
        indices=[min(range(len(vertices)),key=lambda i:sum((vertices[i][k]-p[k])**2 for k in range(3))) for p in points]
        if len(set(indices))!=4:raise RuntimeError('Collapsed explicit goals '+row['name'])
        if max(sum((vertices[i][k]-p[k])**2 for k in range(3)) for i,p in zip(indices,points))>1e-6:
            raise RuntimeError('Explicit goal differs from mesh vertex '+row['name'])
        body.find('Attributes/AttrCEActorGoalVertexIndices/Data').set('v',str(indices))
    tree.write(path,encoding='UTF-8',xml_declaration=True)
