"""Build the two-level, two-ended station using native MassMotion walking surfaces."""
import xml.etree.ElementTree as ET

import massmotion_11_0 as mm


def flat(x0, x1, z0, z1, y=0):
    return mm.MeshGeometry.create_flat_polygon(y, [mm.Vec2d(x, z) for x, z in
                                                [(x0,z0), (x1,z0), (x1,z1), (x0,z1)]])


def mesh(faces):
    return mm.MeshGeometry.create([mm.Tri3d(*(mm.Vec3d(*p) for p in tri)) for tri in faces])


def prism(x0, x1, z0, z1, y0, y1):
    a,b,c,d = [(x,y0,z) for x,z in [(x0,z0),(x1,z0),(x1,z1),(x0,z1)]]
    e,f,g,h = [(x,y1,z) for x,z in [(x0,z0),(x1,z0),(x1,z1),(x0,z1)]]
    return [(e,h,g),(e,g,f),(a,b,f),(a,f,e),(b,c,g),(b,g,f),
            (c,d,h),(c,h,g),(d,a,e),(d,e,h),(a,c,b),(a,d,c)]


def build(project_path, cfg):
    from reference_network_sdk import patch_connector_goals
    project = mm.Project.create()
    project.set_start_time_in_seconds(0)
    project.set_duration_in_seconds(cfg["duration_s"])
    project.set_frame_rate(cfg["native_hz"])
    project.set_random_seed(cfg["native_seed"])
    project.create_profile("Passengers")
    connections = []
    colors = {"platform": (.61,.70,.72), "concourse": (.75,.78,.73),
              "hall": (.82,.77,.65), "street": (.71,.77,.75), "walk": (.61,.69,.69),
              "stair": (.55,.62,.63), "gate": (.40,.59,.56)}

    def floor(name, bounds, color):
        obj = project.create_floor(name, flat(*bounds))
        obj.set_color(mm.Color(*colors[color]))

    def connection(name, kind, ends, color, gated=False):
        # The native solver projects both goal lines down onto their receiving floors.
        ends = [[(x,y+.12,z) for x,y,z in end] for end in ends]
        (a,b),(c,d) = ends
        obj = getattr(project, "create_"+kind)(name, mesh([(a,b,c),(a,c,d)]))
        obj.set_direction(mm.ConnectionObjectDirection.TWO_WAY)
        obj.set_gated(gated)
        obj.set_color(mm.Color(*colors[color]))
        connections.append({"name":name, "explicit_goal_lines":ends})

    def visual(name, boxes, color):
        triangles = [tri for box in boxes for tri in prism(*box)]
        project.create_visual(name, mesh(triangles)).set_color(mm.Color(*color))

    floor("DistributionConcourse", (-32,32,-5,5,0), "concourse")
    for platform, sign in [("North",1),("South",-1)]:
        floor(platform+"Platform", (-32,32,*sorted((8*sign,15*sign)),0), "platform")
        for side, x in [("West",-20),("East",20)]:
            z0,z1 = sorted((4.15*sign,8.85*sign))
            w = 2.1
            ends = [[(x+w,0,z0),(x-w,0,z0)],[(x-w,0,z1),(x+w,0,z1)]]
            connection(platform+side+"Passage","link",ends,"walk")
    for side,s in [("West",-1),("East",1)]:
        def xx(a,b):
            return sorted((a*s,b*s))
        floor(side+"TicketHall", (*xx(44,57),-7,7,5), "hall")
        floor(side+"ExitVestibule", (*xx(60,69),-7,7,5), "street")
        ends = [[(31.15*s,0,-2.5),(31.15*s,0,2.5)],[(44.85*s,5,2.5),(44.85*s,5,-2.5)]]
        connection(side+"Stair", "stair", ends, "stair")
        for lane, z in [("Main",-.95),("Reserve",.95)]:
            a,b = xx(56.15,60.85)
            ends = [[(a,5,z-.51),(a,5,z+.51)],[(b,5,z+.51),(b,5,z-.51)]]
            connection(side+lane+"Lane","link",ends,"gate",lane=="Reserve")
        port = project.create_portal(side+"StreetExit", flat(*xx(67,68.2),-5,5,5))
        port.set_visible(False)
        visual(side+"GateCabinets", [(*xx(56.85,60.15),z-.18,z+.18,5,5.97)
                                     for z in (-1.64,0,1.64)], (.17,.35,.37))
        visual(side+"GateFences", [(*xx(57.9,58.02),a,b,y,y+.12) for a,b in [(-7,-1.82),(1.82,7)]
                                   for y in (5.35,5.88)]
               + [(*xx(57.9,58.02),z-.05,z+.05,5,6.04) for z in (-6.9,-5.3,-3.7,-2,2,3.7,5.3,6.9)], (.46,.55,.56))
        visual(side+"GatelineHeader", [(*xx(57.85,58.14),-2.1,2.1,7.45,7.9)]
               + [(*xx(57.92,58.07),z-.075,z+.075,5,7.45) for z in (-2.04,2.04)], (.14,.32,.36))
        visual(side+"HallSlabs", [(*xx(a,b),-7,7,4.7,4.98) for a,b in [(44,57),(60,69)]], (.65,.65,.60))
        visual(side+"HallSupports", [(*xx(x,x+.5),z,z+.45,-.5,4.72)
                                     for x in (45,55,61,68) for z in (-6.7,6.25)], (.67,.70,.69))
        visual(side+"StairTreads", [(*xx(32+i*.48,32+i*.48+.095),-2.45,2.45,
                                     (32+i*.48-31.15)/13.7*5+.13,(32+i*.48-31.15)/13.7*5+.18)
                                    for i in range(25)], (.79,.80,.74))
        visual(side+"StairRails", [(*xx(32+i*.5,32+(i+1)*.5),z-.045,z+.045,
                                    (32+i*.5-31.8)/12.4*5+.92,(32+i*.5-31.8)/12.4*5+1.01)
                                   for i in range(24) for z in (-2.48,2.48)]
               + [(*xx(32+i*.5,32+i*.5+.07),z-.04,z+.04,(32+i*.5-31.8)/12.4*5,
                   (32+i*.5-31.8)/12.4*5+.96) for i in range(0,25,4) for z in (-2.48,2.48)], (.27,.36,.38))
    for name,s in [("North",1),("South",-1)]:
        def zz(a,b):
            return sorted((a*s,b*s))
        visual(name+"TrackBed", [(-34,34,*zz(15.15,19.25),-.55,-.37)], (.29,.33,.34))
        visual(name+"Rails", [(-34,34,*zz(z,z+.10),-.35,-.22) for z in (16.25,17.70)], (.58,.64,.64))
        visual(name+"PlatformEdge", [(-32,32,*zz(14.48,14.72),.01,.025)], (.91,.70,.33))
        # Cutaway carriages are Visual objects. Passengers enter the network at the corresponding platform doors.
        cars = cfg["car_centres_x_m"]
        doors = cfg["door_offsets_x_m"]
        visual(name+"Carriages", [(x-7.68,x+7.68,*zz(15.42,18.45),-.13,.26) for x in cars]
               + [(x-7.68,x+7.68,*zz(18.30,18.45),.26,2.83) for x in cars]
               + [(x+a,x+b,*zz(15.42,18.45),.26,2.83) for x in cars for a,b in
                  [(-7.68,doors[0]-.76),(doors[0]+.76,doors[1]-.76),(doors[1]+.76,7.68)]], (.77,.82,.80))
        visual(name+"TrainWindows", [(x+w-.62,x+w+.62,*zz(15.38,15.43),1.24,2.42)
                                     for x in cars for w in (-6.2,-1.4,1.4,6.2)], (.13,.28,.34))
        visual(name+"TrainRoofs", [(x-7.7,x+7.7,*zz(15.39,18.48),2.83,3.03) for x in cars], (.35,.47,.48))
        visual(name+"CarEndGlazing", [(x-.035,x+.035,*zz(15.82,18.07),1.22,2.47)
                                      for x in (cars[0]-7.69,cars[-1]+7.69)], (.18,.34,.40))
    project.save(str(project_path))
    project.close()
    patch_connector_goals(project_path, {"revision":{"added_objects":[c["name"] for c in connections]},
                                         "connections":connections})
    tree = ET.parse(project_path)
    tree.find(".//AttrSettingsFileName/Data").set("v",project_path.name)
    tree.find(".//AttrSettingsWorkingPath/Data").set("v",".")
    tree.write(project_path,encoding="UTF-8",xml_declaration=True)
