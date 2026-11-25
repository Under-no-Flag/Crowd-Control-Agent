"""Author an editable gorge lookout, timber bridge and upper return trail in MassMotion."""
import math
import random
import xml.etree.ElementTree as ET

import massmotion_11_0 as mm

from build_paper_b_station_sdk import flat, mesh, prism
from paper_b_scenic_gorge import BRIDGE_WIDTH, PHOTO_POINTS
from reference_camera_sdk import add_camera_bookmarks, patch_camera_fovs
from reference_network_sdk import patch_connector_goals


def directed(mm_object, axis, increasing=True):
    getter = {"x":"get_x","z":"get_z"}[axis]
    box = getattr(mm_object.get_box_goal_line().get_midpoint(),getter)()
    ball = getattr(mm_object.get_ball_goal_line().get_midpoint(),getter)()
    if abs(box-ball)<1:
        raise ValueError("Ambiguous direction on "+mm_object.get_name())
    forward = (ball>box)==increasing
    return mm.ConnectionObjectDirection.BOX_TO_BALL if forward else mm.ConnectionObjectDirection.BALL_TO_BOX


def landscape(project):
    rng = random.Random(8520)

    def visual(name, faces, color):
        project.create_visual(name,mesh(faces)).set_color(mm.Color(*color))

    def boxes(name, shapes, color):
        visual(name,[face for shape in shapes for face in prism(*shape)],color)

    def ground(x,z):
        river = abs(x-2*math.sin(z*.10))
        upper = min(1,max(0,(z-10)/15))
        bank = 3.35+4*upper
        bed = -4.5 + (10.2 if z>=18 else 0)
        slope = min(1,max(0,(river-6.7)/11))
        return bed+(bank-bed)*slope+ .18*math.sin(x*.37+z*.2)

    facets = [[] for _ in range(7)]
    for x in range(-62,48,4):
        for z in range(-28,48,4):
            corners = [(u,ground(u,v),v) for u,v in [(x,z),(x,z+4),(x+4,z+4),(x+4,z)]]
            mid = abs(x+2-2*math.sin((z+2)*.1))
            palette = range(3) if mid<15 else range(3,7)
            for idx in ((0,1,2),(0,2,3)):
                facets[rng.choice(palette)].append(tuple(corners[i] for i in idx))
    colors = [(.48,.47,.41),(.59,.58,.50),(.52,.55,.49),(.55,.64,.46),
              (.49,.60,.42),(.58,.66,.48),(.53,.62,.44)]
    for i,faces in enumerate(facets):
        visual("GorgeGround"+str(i),faces,colors[i])

    def water_sheet(name, sections, color):
        faces = []
        for (x0,x1,y,z),(u0,u1,h,v) in zip(sections,sections[1:]):
            a,b,c,d = (x0,y,z),(u0,h,v),(u1,h,v),(x1,y,z)
            faces.extend([(a,b,c),(a,c,d)])
        visual(name,faces,color)

    low = [(2*math.sin(z*.10)-8,2*math.sin(z*.10)+8,-2.8,z) for z in range(-28,17,4)]
    water_sheet("LowerPool",low,(.19,.52,.54))
    water_sheet("UpperStream",[(-6.1,8.6,6.35,15.6),(-6.7,9.1,6.36,22),
                              (-8.0,6.9,6.38,34),(-7.0,7.6,6.39,48)],(.23,.59,.58))
    strips = []
    for i in range(19):
        x = -6.1+i*.81
        lip = 15+.42*math.sin(i*.61)
        toe = 10.3+.66*math.cos(i*.43)
        strips.append([(x*1.17,-2.73,toe-.9),(x*1.08,-2,toe+.8),(x+.13,2.3,lip-1.4),
                       (x,5.65,lip-.68),(x,6.36,lip),(x,6.37,15.9)])
    waterfall = [[],[],[]]
    for i,(left,right) in enumerate(zip(strips,strips[1:])):
        faces = waterfall[[0,0,1,0,2,1,0][i%7]]
        for a,b,c,d in zip(left,left[1:],right[1:],right):
            faces.extend([(a,b,c),(a,c,d)])
    for i,col in enumerate(((.69,.86,.83),(.77,.90,.87),(.57,.79,.79))):
        visual("Waterfall"+str(i),waterfall[i],col)
    foam = []
    for _ in range(62):
        x,z = rng.uniform(-7.1,7.7),rng.uniform(8.7,12)
        w,l = rng.uniform(.13,.6),rng.uniform(.10,.39)
        foam.append(((x-w,-2.73,z),(x,-2.73,z+l),(x+w,-2.73,z)))
    visual("FoamAtFalls",foam,(.76,.89,.84))
    # Tree trunks and foliage remain outside the walking surfaces and camera sight-lines.
    tree_sites = []
    for _ in range(155):
        x,z = rng.uniform(-60,46),rng.uniform(-25,45)
        if abs(x)<18 or (-55<x<36 and -12<z<32):
            continue
        if z<0 and -48<x<35:
            continue
        tree_sites.append((x,ground(x,z)-.07,z,rng.uniform(2.9,5.3)))
    trunks,leaves = [],[[],[],[]]
    for j,(x,y,z,h) in enumerate(tree_sites):
        trunks.extend(prism(x-.13,x+.13,z-.13,z+.13,y,y+h*.6))
        for level,(height,radius) in enumerate(((.30,.30),(.54,.24),(.73,.16))):
            ring = [(x+h*radius*math.cos(k*math.pi/3),y+h*height,z+h*radius*math.sin(k*math.pi/3)) for k in range(6)]
            tip = (x,y+h*(height+.34),z)
            leaves[(j+level)%3].extend((ring[k],tip,ring[(k+1)%6]) for k in range(6))
    boxes_color = (.34,.28,.20)
    visual("ForestTrunks",trunks,boxes_color)
    for i,col in enumerate(((.21,.41,.32),(.24,.44,.33),(.30,.48,.35))):
        visual("ForestCanopy"+str(i),leaves[i],col)

    # Timbers, planks and railings are display geometry; the native network defines access.
    for name,x0,x1,z,w,h in [("ShortBridge",-19,17,0,BRIDGE_WIDTH,4.12),
                              ("UpperReturnBridge",-18,17,26,3.5,8)]:
        boxes(name+"Beams",[(x0,x1,z+s*w*.42-.10,z+s*w*.42+.10,h-.49,h-.12) for s in (-1,1)],(.34,.28,.19))
        boards = [(x0+i*.48,x0+i*.48+.035,z-w/2,z+w/2,h+.008,h+.022)
                  for i in range(int((x1-x0)/.48))]
        boxes(name+"PlankJoints",boards,(.49,.38,.27))
        posts = [(x0+i*1.9,x0+i*1.9+.10,z+s*w/2-.06,z+s*w/2+.06,h-.3,h+1.10)
                 for i in range(int((x1-x0)/1.9)+1) for s in (-1,1)]
        rails = [(x0,x1,z+s*w/2-.05,z+s*w/2+.05,h+d,h+d+.09) for s in (-1,1) for d in (.46,.99)]
        boxes(name+"Rails",posts+rails,(.43,.32,.22))
        boxes(name+"Piers",[(x-.20,x+.20,z+s*w*.4-.17,z+s*w*.4+.17,ground(x,z)-.15,h-.32)
                            for x in (-12,-3,8) for s in (-1,1)],(.45,.44,.37))
    boxes("DeckTimberFascia",[(17,34,-5,12,3.65,3.97)],(.50,.38,.26))
    boxes("DeckLookoutRails",[(17,34,-5.08,-4.97,4.93,5.02),(33.9,34.05,-5,12,4.93,5.02),
                              (17,24.3,11.98,12.08,4.93,5.02),(28.8,34,11.98,12.08,4.93,5.02),
                              (16.97,17.06,-5,-1.1,4.93,5.02),(16.97,17.06,1.1,12,4.93,5.02)]
                              +[(x,x+.09,z,z+.09,4,5) for x in range(17,34,2) for z in (-5,12)
                                if z==-5 or not 24<x<29],(.37,.32,.25))
    for name,x in [("Lookout",26.6),("Trailhead",-39.4)]:
        treads,posts,handrails = [],[],[]
        for k in range(31):
            z = 11.05+k*.45
            h = 4.14+k*.45*4/13.9
            treads.append((x-1.57,x+1.57,z,z+.055,h,h+.045))
            if k%5==0:
                posts.extend((x+s*1.55-.045,x+s*1.55+.045,z,z+.09,h-.06,h+.94) for s in (-1,1))
        for s in (-1,1):
            u = x+s*1.55
            a,b,c,d = (u,4.99,11.05),(u,8.99,24.95),(u,9.08,24.95),(u,5.08,11.05)
            handrails.extend([(a,b,c),(a,c,d)])
        boxes(name+"StairTreads",treads,(.65,.54,.40))
        boxes(name+"RailPosts",posts,(.42,.33,.24))
        visual(name+"Handrails",handrails,(.40,.32,.23))
    boxes("TrailheadShelterPosts",[(x,x+.24,z,z+.24,3.2,6.1) for x in (-52,-45) for z in (-14.5,-11.5)],(.41,.33,.23))
    roof = []
    for a,b in [((-15.2,6.05),(-13.0,7.35)),((-13.0,7.35),(-10.7,6.05))]:
        p,q,r,s = (-53,a[1],a[0]),(-53,b[1],b[0]),(-44,b[1],b[0]),(-44,a[1],a[0])
        roof.extend([(p,q,r),(p,r,s)])
    visual("TrailheadShelterRoof",roof,(.47,.34,.23))


def build(path,cfg):
    project = mm.Project.create()
    project.set_start_time_in_seconds(0)
    project.set_duration_in_seconds(cfg["duration_s"])
    project.set_frame_rate(cfg["fps"])
    project.set_random_seed(cfg["seeds"][0])
    profile = project.create_profile("Visitors")
    floors = {"EntryPlaza":(-54,-35,-10,12,4), "WestLanding":(-31,-19,-4.5,5.5,4),
              "FallsDeck":(17,34,-5,12,4),
              "RidgeTrail":(-43,32,24,28,8)}
    colors = [(.80,.75,.62),(.72,.64,.49),(.77,.66,.49),(.78,.69,.54)]
    for (name,bounds),color in zip(floors.items(),colors):
        project.create_floor(name,flat(*bounds)).set_color(mm.Color(*color))
    rows = []

    def connect(name, kind, a, b, width, gated=False):
        x,y,z = a
        u,h,v = b
        shift_x,shift_z = (0,width/2) if z==v else (width/2,0)
        p,q = (x-shift_x,y+.12,z-shift_z),(x+shift_x,y+.12,z+shift_z)
        r,s = (u+shift_x,h+.12,v+shift_z),(u-shift_x,h+.12,v-shift_z)
        ob = getattr(project,"create_"+kind)(name,mesh([(p,q,r),(p,r,s)]))
        ob.set_color(mm.Color(.62,.52,.39))
        ob.set_gated(gated)
        rows.append({"name":name,"explicit_goal_lines":[[p,q],[r,s]]})

    connect("EntryGate","link",(-35.9,4,0),(-30.1,4,0),3.2,True)
    connect("TimberBridge","link",(-19.9,4,0),(17.9,4,0),BRIDGE_WIDTH)
    connect("RidgeUp","stair",(26.6,4,11.05),(26.6,8,24.95),3.2)
    connect("RidgeDown","stair",(-39.4,8,24.95),(-39.4,4,11.05),3.2)
    portals = {}
    for name,x,z,w in [("Entrance",-48,1,2),("ValleyExit",-51,6,1.5)] + [
            ("View%02d"%i,x,z,.65) for i,(x,z) in enumerate(PHOTO_POINTS)]:
        ob = project.create_portal(name,flat(x-w,x+w,z-w,z+w,4))
        ob.set_visible(False)
        portals[name]=ob.get_id()
    # A GUI Run works without Python. The paired SDK panel replaces these demonstration journeys.
    for j,start in enumerate(cfg["convoy_starts_s_after_cutoff"]):
        demo = project.create_journey("DemoCoach"+str(j+1))
        demo.set_origins([portals["Entrance"]])
        demo.set_assigned_destinations([portals["ValleyExit"]])
        demo.set_profile(profile.get_id())
        demo.set_population_evenly_over_interval(cfg["cutoff_s"]+start,cfg["convoy_duration_s"],
                                                cfg["post_arrivals"]//len(cfg["convoy_starts_s_after_cutoff"]))
        photo = mm.SeekPortalAction([portals["View%02d"%i] for i in range(len(PHOTO_POINTS))],True)
        pause = mm.WaitForDurationAction(mm.Distribution.create_constant(24),mm.WaitStyle.stand_still())
        demo.set_initial_action(mm.ListAction([photo,pause],mm.ListActionAssignment.GIVEN_ORDER))
    landscape(project)
    add_camera_bookmarks(mm,project,cfg["cameras"])
    for bookmark in project.get_bookmarks():
        bookmark.set_apply_geometry_appearance(True)
        bookmark.set_geometry_show_geometry_edges(False)
        bookmark.set_geometry_show_selection_highlights(False)
    project.save(str(path))
    project.close()
    patch_connector_goals(path,{"revision":{"added_objects":[r["name"] for r in rows]},"connections":rows})
    patch_camera_fovs(path,cfg["cameras"])
    tree = ET.parse(path)
    tree.find(".//AttrSettingsFileName/Data").set("v",path.name)
    tree.find(".//AttrSettingsWorkingPath/Data").set("v",".")
    default_gate = tree.find("Objects/EntryGate/Attributes/AttrCEActorGateDefaultState/Data")
    default_gate.find("EnumString").set("v","CommandOpen")
    default_gate.find("EnumValue").set("v","0")
    tree.write(path,encoding="UTF-8",xml_declaration=True)
