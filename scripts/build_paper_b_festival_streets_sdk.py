"""Editable pedestrian networks and street architecture for the quay fair and terrace market."""
import math
import xml.etree.ElementTree as ET

import massmotion_11_0 as mm
from build_paper_b_station_sdk import flat, mesh, prism
from reference_camera_sdk import add_camera_bookmarks, patch_camera_fovs
from reference_network_sdk import patch_connector_goals


def visual(p,name,faces,color):
    obj = p.create_visual(name,mesh(faces))
    obj.set_color(mm.Color(*color))
    return obj


def boxes(p,name,items,color):
    return visual(p,name,[face for item in items for face in prism(*item)],color)


def solid(p,name,footprint):
    barrier = p.create_barrier(name,mesh(prism(*footprint)))
    barrier.set_visible(False)
    return barrier


def roof(p,name,x0,x1,z0,z1,y,rise,col):
    mid = (z0+z1)/2
    a,b,c,d = (x0,y,z0),(x0,y+rise,mid),(x1,y+rise,mid),(x1,y,z0)
    e,f = (x0,y,z1),(x1,y,z1)
    return visual(p,name,[(a,b,c),(a,c,d),(b,e,f),(b,f,c),(a,e,b),(d,c,f)],col)


def ornament(p,name,centres,radius,height,col):
    faces = []
    for x,y,z in centres:
        ring = [(x+radius*math.cos(i*math.pi/4),y,z+radius*math.sin(i*math.pi/4)) for i in range(8)]
        for i in range(8):
            a,b = ring[i],ring[(i+1)%8]
            faces.extend([(a,(x,y+height,z),b),(a,b,(x,y-height,z))])
    visual(p,name,faces,col)


def trees(p,centres):
    boxes(p,"TreeTrunks",[(x-.15,x+.15,z-.15,z+.15,y,y+2.1) for x,y,z in centres],(.40,.33,.25))
    for i,col in enumerate(((.29,.47,.35),(.36,.54,.41))):
        ornament(p,"Canopy"+str(i),[(x,y+3.3,z) for x,y,z in centres[i::2]],1.8,1.65,col)
        ornament(p,"CanopyLobes"+str(i),[(x+.72,y+3,z+.40) for x,y,z in centres[i::2]],1.25,1.2,col)


def shop_sign(p,name,word,x,y,z,pitch):
    letters = {"A":("010","101","111","101","101"),"B":("110","101","110","101","110"),
               "C":("111","100","100","100","111"),"E":("111","100","110","100","111"),
               "F":("111","100","110","100","100"),"K":("101","110","100","110","101"),
               "O":("111","101","101","101","111"),"R":("110","101","110","101","101"),
               "T":("111","010","010","010","010")}
    faces = []
    for j,ch in enumerate(word):
        for v,bits in enumerate(letters[ch]):
            for u,ink in enumerate(bits):
                if ink=="1":
                    left = x+((4*len(word)-1)/2-4*j-u)*pitch
                    top = y-v*pitch
                    a,b,c,d = (left,top,z),(left-pitch,top,z),(left-pitch,top-pitch,z),(left,top-pitch,z)
                    faces.extend([(a,b,c),(a,c,d)])
    visual(p,name,faces,(.98,.91,.67))


def quay_architecture(p):
    boxes(p,"QuaysideStone",[(-46,51,-25,24,-.62,-.12)],(.69,.66,.56))
    boxes(p,"Watercourse",[(-48,52,-38,-25,-.8,-.50)],(.29,.58,.60))
    boxes(p,"QuayCoping",[(-46,51,-25.3,-24.9,-.66,.07)],(.65,.64,.55))
    boxes(p,"QuayRail",[(x,x+.12,-25,-24.82,0,1.05) for x in range(-44,50,4)]
          +[(-45,50,-24.98,-24.9,.9,.99)],(.37,.38,.32))
    walls,doors,lintels,pillars,windows = [],[],[],[],[]
    for i,x in enumerate((-12,-4,4,12)):
        front = 4.4 if x>=-1 else 12.5
        height = 5.0+(i%3)*.29
        walls.append((x,x+7.7,front+2.1,front+8.4,0,height))
        for u in (x+.55,x+3.8,x+7.2):
            pillars.append((u,u+.22,front,front+.22,0,height-1.24))
            windows.append((u,u+.95,front+2.02,front+2.13,2.5,3.64))
        doors.append((x+2.2,x+5.6,front+1.99,front+2.15,0,2.3))
        lintels.append((x-.15,x+7.9,front-.1,front+2.1,3.61,3.83))
        roof(p,"ArcadeRoof%02d"%i,x-.33,x+8.05,front+1.6,front+8.9,height,1.7,(.28,.36,.35))
    boxes(p,"ShopPlaster",walls,(.89,.82,.65))
    boxes(p,"ArcadeTimbers",pillars+lintels,(.43,.29,.22))
    boxes(p,"ShopEntrances",doors,(.29,.37,.34))
    boxes(p,"LatticeWindows",windows,(.41,.49,.43))
    boxes(p,"CourtyardPlanting",[(0,20,-14.6,-5.8,-.05,.15)],(.48,.58,.40))
    for i,x in enumerate((1.2,10.1)):
        boxes(p,"CraftCourt%d"%i,[(x,x+7,-14.4,-10.9,.10,2.20)],(.81,.73,.56))
        roof(p,"CraftCourtRoof%d"%i,x-.38,x+7.38,-14.8,-10.5,2.25,1.18,(.42,.47,.40))
        boxes(p,"CraftCourtShutters%d"%i,[(x+j,x+j+.73,-14.47,-14.35,.78,1.65) for j in (1,2.2,4.0,5.2)],(.38,.38,.30))
    boxes(p,"StreetPaving",[(x,x+.14,-1.55,3.15,.132,.141) for x in (2.6,6.4,10.2,14,17.8,21.6)]
          +[(x,x+.17,-22.6,-16.4,.012,.020) for x in range(-10,22,4)],(.67,.60,.49))
    for label,z in (("GuildHall",20.9),("WeaversHall",-4.0)):
        boxes(p,label+"Facade",[(-41,-22,z,z+4.5,0,3.8)],(.81,.71,.55))
        roof(p,label+"Roof",-42,-21,z-.5,z+4.9,3.85,2.15,(.34,.36,.33))
        boxes(p,label+"Ridge",[(-42.1,-20.9,z+2.05,z+2.35,5.91,6.14)],(.43,.42,.34))
        boxes(p,label+"ScreenDoors",[(-39+j*2.65,-37.8+j*2.65,z-.055,z+.025,.12,2.49) for j in range(6)],
              (.40,.36,.28))
        boxes(p,label+"Porch",[(-40+i*3.3,-39.8+i*3.3,z-.62,z-.40,0,3.1) for i in range(6)]
              +[(-41,-22,z-.82,z,2.94,3.16)],(.44,.29,.22))
    for i,(x,z) in enumerate(((30,-10),(38,-10),(30,.4),(38,.4),(29,11),(38,11))):
        solid(p,"BoothFootprint%02d"%i,(x,x+4.6,z,z+2.3,-.08,1.0))
        boxes(p,"Booth%02d"%i,[(x,x+4.6,z,z+2.3,0,.83),
              (x+.07,x+.18,z+.15,z+.3,.8,2.34),(x+4.36,x+4.49,z+.15,z+.3,.8,2.34)],(.53,.39,.26))
        roof(p,"BoothAwning%02d"%i,x-.3,x+4.9,z-.4,z+2.6,2.32,.65,
             ((.80,.49,.28),(.41,.61,.55),(.74,.63,.39))[i%3])
    # An open timber gateway marks the central fair street; all solids are outside its walking width.
    boxes(p,"FairGate",[(1.8,2.15,z-.17,z+.17,0,4.25) for z in (-2.05,3.6)]
          +[(1.6,2.35,-2.6,4.1,3.88,4.28)],(.48,.29,.20))
    boxes(p,"BannerPoles",[(x-.055,x+.055,-2.55,-2.45,0,3.30) for x in (0,5,10,15,20)],(.48,.38,.25))
    boxes(p,"FestivalPennants",[(x,x+.65,-2.55,-2.45,2.3,3.08) for x in (0,5,10,15,20)],(.81,.48,.27))
    ornament(p,"FestivalLanterns",[(x,3.45,4.4) for x in (1,6,11,16,21)],.34,.45,(.87,.55,.28))
    for i,(x,z) in enumerate(((-25,-30),(9,-32),(35,-30))):
        hull = [(x-3,-.35,z),(x-1.8,-.34,z-1),(x+2,-.34,z-1),(x+3.3,-.34,z),
                (x+2,-.34,z+1),(x-1.8,-.34,z+1)]
        visual(p,"MooredBoat%d"%i,[(hull[0],hull[j],hull[j+1]) for j in range(1,5)],(.46,.34,.24))
        roof(p,"BoatCanopy%d"%i,x-1.4,x+1.7,z-.68,z+.68,.30,.35,(.62,.52,.34))
    boxes(p,"RiverGlints",[(x,x+.7+(i%4)*.44,z,z+.075,-.49,-.47)
                           for i,(x,z) in enumerate(((-39,-32),(-30,-29),(-12,-35),(-8,-29),(2,-31),(5,-28),
                                                     (17,-35),(18,-34),(22,-29),(31,-34),(40,-32),(41,-31)))],(.50,.69,.67))
    trees(p,[(-43,0,6),(-42,0,-18),(46,0,-20),(47,0,13),(-15,0,18),(23,0,16),
             (-5,0,-24),(5,0,-24),(16,0,-24)])


def terrace_architecture(p):
    boxes(p,"LowerStreetBlock",[(-47,10,-18,22,-.7,-.12)],(.65,.65,.62))
    boxes(p,"UpperTerraceWall",[(25,51,-17,19,-.7,2.89)],(.60,.61,.59))
    a,b,c,d = (8,-.21,-18),(8,-.21,22),(27,2.79,22),(27,2.79,-18)
    base = [(a,b,c),(a,c,d)]
    for u,v in [(a,d),(d,c),(c,b)]:
        lo,hi = (u[0],-.72,u[2]),(v[0],-.72,v[2])
        base.extend([(u,v,hi),(u,hi,lo)])
    visual(p,"SlopingTownBlock",base,(.59,.61,.57))
    boxes(p,"GardenBeds",[(-15,8,-7.7,-4.1,-.05,.33),(-42,-24,15.2,17,-.05,.34)],(.43,.55,.42))
    # Terraced facades and striped shop awnings frame the public food court.
    buildings = [(-44,-34,15.2,0,6),(-33,-23,15.2,0,7.8),(-16,-8,18.2,0,6.0),
                 (-7,1,18.2,0,8),(2,11,18.2,0,6.6),(14,23,9,1.4,7.1),
                 (26,36,15.1,3,6.6),(37,49,15.1,3,8.6)]
    colours = ((.65,.76,.73),(.80,.69,.54),(.75,.64,.58),(.65,.70,.73))
    glass,mullions,caps = [],[],[]
    for i,(x,u,z,y,h) in enumerate(buildings):
        boxes(p,"Boutique%02d"%i,[(x,u,z,z+5.7,y,y+h)],colours[i%4])
        caps.append((x-.08,u+.08,z-.18,z+5.8,y+h,y+h+.22))
        for level in (1,3.7):
            glass.append((x+.55,u-.55,z-.07,z+.025,y+level,y+level+1.46))
            for j in range(1,int(u-x),2):
                mullions.append((x+j,x+j+.12,z-.12,z,y+level,y+level+1.49))
        boxes(p,"Lightbox%d"%i,[(x+.85,u-.85,z-.35,z-.10,y+2.43,y+3.53)],
              ((.39,.38,.31),(.25,.45,.43),(.49,.35,.32))[i%3])
        shop_sign(p,"ShopName%d"%i,("TEA","CAFE","ART","BOOK")[i%4],(x+u)/2,y+3.37,z-.37,.16)
    boxes(p,"ShopGlazing",glass,(.24,.41,.46))
    boxes(p,"ShopWindowFrames",mullions,(.72,.75,.68))
    boxes(p,"ShopParapets",caps,(.36,.43,.45))
    for prefix,sites in [("Front",[(x,3.35) for x in (-15,-11,-7,-3,1,5)]),
                         ("Yard",[(x,15.8) for x in (-12,-8.7,-5.4,-2.1,1.2,4.5)])]:
        for i,(x,z) in enumerate(sites):
            if prefix=="Yard":
                solid(p,"YardFootprint%d"%i,(x,x+2.5,z,z+1.25,-.08,1.0)).set_enabled(False)
            obj = boxes(p,prefix+"Counter%d"%i,[(x,x+2.5,z,z+1.25,0,.95),
                        (x+.12,x+.23,z+.98,z+1.12,.95,2.25),(x+2.24,x+2.36,z+.98,z+1.12,.95,2.25)],
                        (.51,.44,.34))
            obj.set_visible(prefix=="Front")
            obj = roof(p,prefix+"Canopy%d"%i,x-.18,x+2.7,z-.25,z+1.55,2.25,.30,
                       ((.84,.55,.35),(.49,.68,.66),(.84,.73,.48))[i%3])
            obj.set_visible(prefix=="Front")
    for row,z in enumerate((-3.25,17.8)):
        boxes(p,"MarketLightPosts%d"%row,[(x-.075,x+.075,z-.075,z+.075,0,3.95) for x in (-16,-4,8)],(.41,.44,.40))
        # The thin canopy cable remains above head height.
        boxes(p,"MarketCable%d"%row,[(-16,8,z-.03,z+.03,3.68,3.72)],(.39,.43,.40))
        ornament(p,"MarketLights%d"%row,[(x,3.57,z) for x in range(-15,8,2)],.14,.17,(.96,.80,.47))
    boxes(p,"GardenPavers",[(x,x+.18,-13.7,-8.3,.01,.025) for x in range(-14,9,4)]
          +[(x,x+.10,6.5,17.6,.015,.025) for x in (-12,-6,0,6)],(.74,.68,.58))
    for i,z in enumerate((-13.1,-8.9,-2.55,2.55)):
        posts = []
        for j in range(9):
            x = 8+j*2.3
            y = (x-8)*3/19
            posts.append((x,x+.085,z-.045,z+.045,y+.14,y+.98))
        boxes(p,"SlopePosts%d"%i,posts,(.37,.44,.44))
        a,b,c,d = (8,1,z),(27,4,z),(27,4.08,z),(8,1.08,z)
        visual(p,"SlopeRail%d"%i,[(a,b,c),(a,c,d)],(.48,.54,.50))
    trees(p,[(-43,0,13),(-38,0,14),(-26,0,14),(-15,0,-5.5),(0,0,-6),(6,0,-6),
             (28,3,-14),(39,3,-14),(47,3,13)])


def connection(project,name,spec):
    kind,(x,y,z),(u,h,v),w,gated = spec
    dx,dz = (0,w/2) if z==v else (w/2,0)
    a,b = (x-dx,y+.12,z-dz),(x+dx,y+.12,z+dz)
    c,d = (u+dx,h+.12,v+dz),(u-dx,h+.12,v-dz)
    obj = getattr(project,"create_"+kind)(name,mesh([(a,b,c),(a,c,d)]))
    obj.set_gated(gated)
    obj.set_direction(mm.ConnectionObjectDirection.TWO_WAY)
    obj.set_color(mm.Color(.73,.65,.52) if kind=="link" else mm.Color(.66,.66,.62))
    return {"name":name,"explicit_goal_lines":[[a,b],[c,d]]}


def build(path,cfg,key):
    s = cfg["scenes"][key]
    p = mm.Project.create()
    p.set_duration_in_seconds(cfg["duration_s"])
    p.set_start_time_in_seconds(0)
    p.set_frame_rate(cfg["fps"])
    p.set_random_seed(cfg["seeds"][0])
    profile = p.create_profile("Shoppers")
    palette = [(.80,.74,.61),(.82,.78,.67),(.76,.70,.57),(.77,.74,.64),(.83,.77,.65)]
    for i,(name,rect) in enumerate(s["floors"].items()):
        p.create_floor(name,flat(*rect)).set_color(mm.Color(*palette[i]))
    connections = [connection(p,name,spec) for name,spec in s["links"].items()]
    ports = {}

    def portal(name,point,w=.52,depth=None):
        x,y,z = point
        dz = w if depth is None else depth
        obj = p.create_portal(name,flat(x-w,x+w,z-dz,z+dz,y))
        obj.set_visible(False)
        ports[name] = obj.get_id()

    for name,info in s["origins"].items():
        x0,x1,z0,z1 = info["spawn"]
        y = s["floors"][name][-1]
        portal("From"+name,[(x0+x1)/2,y,(z0+z1)/2],1.25)
        x,z = info["gather"]
        portal("Meet"+name,[x,y,z],1.0)
    for name,point in s["exits"].items():
        portal(name,point,1.1)
    for prefix,k in [("Shop","counters"),("CourtShop","inside_counters")]:
        for i,point in enumerate(s.get(k,[])):
            portal(prefix+"%02d"%i,point)
    points = ({"ForumMarker":[-5,0,.8],"CanalMarker":[4,0,-19.5]} if key=="quays" else
              {"GardenMarker":[-3,0,-11],"StreetMarker":[-5,0,0]})
    for name,point in points.items():
        portal(name,point,1.0,3.8 if name=="ForumMarker" else 2.2)
    for origin,info in s["origins"].items():
        for i,start in enumerate(cfg["batch_starts_after_open_s"]):
            demo = p.create_journey("Fair"+origin+str(i))
            demo.set_origins([ports["From"+origin]])
            demo.set_assigned_destinations([ports[info["exit"]]])
            demo.set_profile(profile.get_id())
            demo.set_population_evenly_over_interval(cfg["opening_s"]+start,cfg["batch_duration_s"],
                                                    cfg["post_per_origin"]//len(cfg["batch_starts_after_open_s"]))
            actions = []
            if key=="quays" or origin=="UpperSquare":
                marker = "ForumMarker" if key=="quays" else "StreetMarker"
                actions.append(mm.SeekPortalAction([ports[marker]],True))
            if origin!="UpperSquare":
                actions.append(mm.SeekPortalAction([ports["Shop%02d"%j] for j in range(len(s["counters"]))],True))
                actions.append(mm.WaitForDurationAction(mm.Distribution.create_constant(sum(s["dwell_s"])/2),mm.WaitStyle.stand_still()))
            demo.set_initial_action(mm.ListAction(actions,mm.ListActionAssignment.GIVEN_ORDER))
    (quay_architecture if key=="quays" else terrace_architecture)(p)
    add_camera_bookmarks(mm,p,s["cameras"])
    for b in p.get_bookmarks():
        b.set_apply_geometry_appearance(True)
        b.set_geometry_show_geometry_edges(False)
        b.set_geometry_show_selection_highlights(False)
        b.set_apply_decoration_appearance(True)
        b.set_decoration_direction_arrow(False)
        b.set_decoration_goal_line(False)
        b.set_decoration_gate(False)
    p.save(str(path))
    p.close()
    patch_connector_goals(path,{"revision":{"added_objects":list(s["links"])},"connections":connections})
    patch_camera_fovs(path,s["cameras"])
    tree = ET.parse(path)
    tree.find(".//AttrSettingsFileName/Data").set("v",path.name)
    tree.find(".//AttrSettingsWorkingPath/Data").set("v",".")
    for name,settings in s["links"].items():
        if settings[-1]:
            node = tree.find("Objects/"+name+"/Attributes/AttrCEActorGateDefaultState/Data")
            opened = name in ("NorthDoor","SouthDoor")
            node.find("EnumString").set("v","CommandOpen" if opened else "CommandClose")
            node.find("EnumValue").set("v","0" if opened else "1")
    tree.write(path,encoding="UTF-8",xml_declaration=True)
