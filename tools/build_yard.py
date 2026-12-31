"""Run with Blender --background --factory-startup --python tools/build_yard.py."""
from pathlib import Path
from math import sin, cos, tau
from random import Random
import bpy
import sys

OUT = Path(__file__).resolve().parents[1] / "assets/models/overgrowth"
OUT.mkdir(parents=True, exist_ok=True)
rng = Random(71)
vertices, faces, colors = [], [], []
wood = ["94603a","ad7545","ba8857","a86a39","996139"]
steel, gold, cream = "394646", "eca126", "fff0c9"


def face(points, color):
    # Design in Godot metres, convert to Blender Z up.
    first = len(vertices)
    vertices.extend((x, -z, y) for x,y,z in points)
    faces.append(tuple(range(first, len(vertices))))
    colors.extend([color]*len(points))


def box(x,y,z,w,h,d,color):
    a,b,c = w/2,h/2,d/2
    corners = [(x+i*a,y+j*b,z+k*c) for k in (-1,1)
               for j in (-1,1) for i in (-1,1)]
    for side in [(0,2,3,1),(4,5,7,6),(0,4,6,2),(1,3,7,5),(2,6,7,3),(0,1,5,4)]:
        face([corners[i] for i in side],color)


def export(name):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    attr = mesh.color_attributes.new(name="COLOR_0", type="BYTE_COLOR", domain="CORNER")
    for slot, color in zip(attr.data, colors):
        slot.color_srgb = [int(color[i:i+2],16)/255 for i in (0,2,4)] + [1]
    mesh.color_attributes.active_color = attr
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    shader = nodes.get("Principled BSDF")
    shader.inputs["Roughness"].default_value = .82
    paint = nodes.new("ShaderNodeVertexColor")
    paint.layer_name = attr.name
    mat.node_tree.links.new(paint.outputs["Color"],shader.inputs["Base Color"])
    mesh.materials.append(mat)
    obj = bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(obj)
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.export_scene.gltf(filepath=str(OUT / (name+".glb")),use_selection=True,
                              export_vertex_color="ACTIVE", export_format="GLB")
    vertices.clear()
    faces.clear()
    colors.clear()


def pallet():
    for x in (-.96,0,.96):
        box(x,.022,0,.16,.044,2.72,"805132")
        for z in (-1.16,0,1.16):
            box(x,.119,z,.16,.15,.28,"68422b")
    for i in range(11):
        z = (i-5)*.25
        box(0,.225,z,2.23,.064,.22,rng.choice(wood))
        for x in (-.96,0,.96):
            box(x,.259,z,.025,.004,.025,steel)


def lumber():
    # Cross stack of sawn beams matches the full rectangular cover.
    for row in range(10):
        for col in range(6):
            z = (col-2.5)*.45
            y = .36+row*.214
            length = rng.uniform(6.60,6.77)
            box(0,y,z,length,.208,.442,rng.choice(wood))
            for sign in (-1,1):
                box(sign*length/2,y,z,.006,.19,.422,rng.choice(["ca965e","cd9e69","bc8951"]))
                if col in (0,5):
                    x = rng.uniform(-2,2)
                    box(x,y+.03,sign*1.347,rng.uniform(.6,2),.012,.005,"7e5431")
    for x in (-2.35,0,2.35):
        box(x,2.396,0,.114,.012,2.72,steel)
        for s in (-1,1):
            box(x,1.326,s*1.356,.115,2.14,.018,steel)
            box(x,1.18,s*1.37,.18,.23,.033,gold)
            box(x,1.18,s*1.39,.105,.105,.02,steel)


def container():
    box(0,1.4,0,6.30,2.72,2.46,"c1751b")
    for s in (-1,1):
        for y in (.077,2.723):
            box(0,y,s*1.245,6.47,.154,.11,"b46618")
            box(s*3.16,y,0,.18,.154,2.59,"b46618")
        for t in (-1,1):
            box(s*3.155,1.4,t*1.20,.18,2.8,.18,"e28a17")
            for y in (.092,2.708):
                box(s*3.156,y,t*1.203,.188,.18,.194,steel)
                box(s*3.156,y,t*1.303,.088,.06,.008,"20292c")
        for i in range(24):
            x=(i-11.5)*.252
            box(x,1.4,s*1.25,.182,2.48,.068,rng.choice(["e99b1a","ef9f1c","e79319"]))
            for _ in range(3):
                box(x+rng.uniform(-.06,.06),rng.uniform(.19,.33),s*1.286,.027,rng.uniform(.025,.128),.005,"93451f")
        for offset in (-1.6,-.89):
            # Paired ivory slashes for the long-range landmark.
            pts=[(s*(offset+x),y,s*1.291) for x,y in [(0,.34),(.4,.34),(1.62,2.46),(1.22,2.46)]]
            face(pts,cream)
        for z in (-.59,.59):
            box(3.155,1.4,z,.042,2.48,1.14,gold)
            box(-3.155,1.4,z,.042,2.48,1.14,gold)
            for offset in (-.34,.34):
                bar = z+offset
                box(s*3.2,1.4,bar,.052,2.56,.048,steel)
                for y in (.25,1.18,2.5):
                    box(s*3.21,y,bar,.066,.092,.108,"889492")
                box(s*3.23,1.07,bar+.093,.038,.049,.23,steel)
        box(s*3.20,1.4,0,.05,2.46,.045,steel)
    for i in range(24):
        box((i-11.5)*.254,2.779,0,.177,.042,2.38,gold)


def ramp():
    for i in range(8):
        box((i-3.5)*.25,0,0,.247,.2,6.26,rng.choice(wood))
    for s in (-1,1):
        box(.947*s,.106,0,.086,.015,6.25,gold)
    for i in range(10):
        box(0,.113,(i-4.5)*.605,1.82,.026,.075,steel)


def wheel(x,z,sign):
    # Axle runs across the car. The wheel profile includes a hub and steel tire.
    for radius, depth, tint in [(.39,.0,"222b30"),(.33,.025,"4f5654"),(.17,.045,"313c40"),(.09,.06,"a09882")]:
        ring = [(x+radius*cos(tau*i/16),.39+radius*sin(tau*i/16),z+depth*sign) for i in range(16)]
        face(ring if sign==1 else ring[::-1],tint)
        for i in range(16):
            a,b = ring[i-1],ring[i]
            edge = [a,b,(b[0],b[1],b[2]-.13*sign),(a[0],a[1],a[2]-.13*sign)]
            face(edge if sign==-1 else edge[::-1],tint)


def boxcar():
    red, frame = "b74b32", "803b2b"
    box(0,.695,0,13.96,.32,3.13,"333936")
    box(0,2.23,0,13.78,2.78,3.02,red)
    box(0,3.69,0,14,.17,3.2,"485256")
    for s in (-1,1):
        for x in (-5.73,-4.32,4.32,5.73):
            wheel(x,s*1.48,s)
        for x in (-5.02,5.02):
            box(x,.51,1.553*s,1.53,.11,.07,steel)
        for i in range(-6,7):
            box(i*1.1,2.22,s*1.531,.095,2.76,.08,frame)
        for x in (-6.88,6.88):
            box(x,2.22,s*1.496,.174,2.81,.15,frame)
        for y in (1.17,3.39):
            box(0,y,s*1.569,13.78,.104,.025,cream)
            box(s*6.931,y,0,.024,.104,3.015,cream)
        for y in (.93,3.56):
            box(0,y,s*1.565,13.9,.118,.07,frame)
        for j in (-1,1):
            box(j*.87,2.2,s*1.565,1.715,2.55,.055,"92432d")
            for h in range(9):
                box(j*.86,1.12+.269*h,s*1.599,1.61,.214,.021,"bd5a37")
            box(j*.145,2.16,s*1.623,.06,2.5,.05,steel)
            box(s*6.927,2.24,j*1.34,.096,2.74,.10,frame)
        box(0,3.52,s*1.587,3.78,.11,.18,steel)
        for z in (-.99,-.48):
            box(s*6.96,2.16,z,.062,2.93,.05,steel)
        for i in range(9):
            box(s*6.973,.97+.3*i,-.735,.053,.53,.055,"d1ab73")
        for j in range(5):
            box(s*6.935,2.56+j*.122,.52,.048,.063,.85,frame)
        for x in (-5.91,-3.75,3.75,5.91):
            box(x,.71,s*1.58,.37,.099,.025,gold)
    for i in range(17):
        box(0,.018,(i-8)*.19,13.98,.028,.135,"624839")
    for z in (-1.45,1.45):
        box(0,.055,z,14,.061,.09,steel)


def barrier():
    concrete = "bbae94"
    section = [(-.37,0),(.37,0),(.37,.25),(.19,.56),(.19,1.08),(.15,1.14),
               (-.15,1.14),(-.19,1.08),(-.19,.56),(-.37,.25)]
    for i in range(len(section)):
        z,y = section[i-1]
        z2,y2 = section[i]
        face([(-1.6,y,z),(1.6,y,z),(1.6,y2,z2),(-1.6,y2,z2)],concrete)
    for s in (-1,1):
        end = [(s*1.6,y,z) for z,y in section]
        face(end if s==-1 else end[::-1],concrete)
        box(0,.807,s*.192,3.19,.375,.012,"394549")
        for i in range(7):
            x = -.014+(i-3)*.419
            face([(s*(x-.17),.622,s*.2),(s*(x+.03),.622,s*.2),
                  (s*(x+.20),.99,s*.2),(s*x,.99,s*.2)],gold)
        for x in (-1,1):
            box(x,.078,s*.37,.28,.136,.009,"403f3b")
            box(x*1.47,.813,s*.21,.075,.19,.035,cream)


def tile_roof(width, depth, base, rise):
    """Terracotta courses on the two slopes of a timber gable."""
    for s in (-1,1):
        def tile(x, t, lift=0):
            return (s*x,base+rise*(1-t)+lift,s*t*depth)
        corners = [tile(-width,1),tile(width,1),tile(width,0),tile(-width,0)]
        face(corners, "9e452a")
        face(corners[::-1],"60382b")
        face([(s*(width-.46),base,-depth),(s*(width-.46),base,depth),
              (s*(width-.46),base+rise,0)][::-1],cream)
        for row in range(9):
            for i in range(32):
                x = width*(i/16-1)
                dx = width/16
                y = (row+1)/9
                face([tile(x,y,.052),tile(x+dx-.012,y,.052),
                      tile(x+dx-.012,y-1/9,.003),tile(x,y-1/9,.003)],
                     rng.choice(["cc5c37","b94d30","be5630","d06740"]))
        box(0,base-.03,s*depth,width*2,.19,.17,"6c4031")
    box(0,base+rise,0,width*2,.16,.26,"ae4830")


def guardhouse():
    plaster, teal, dark = "edcf9f","31797a","3d4b4b"
    box(0,.15,0,22,.3,7.5,"b79d80")
    box(0,2.25,3.5,22,4.5,.5,plaster)
    box(0,1.07,3.24,21,1.54,.04,teal)
    box(0,1.94,3.22,21,.055,.05,gold)
    box(0,1.55,3.16,2.44,2.51,.15,dark)
    for x in (-.57,.57):
        box(x,1.53,3.065,1.11,2.42,.07,teal)
        box(x,2.17,3.02,.85,.52,.03,"85a5aa")
    for x in (-8,-4,4,8):
        box(x,2.68,3.16,2.88,1.52,.18,dark)
        for j in (-1,0,1):
            box(x+j*.917,2.68,3.055,.854,1.34,.04,"7096a5")
        box(x,1.88,3.08,3.06,.095,.48,"f3d7a2")
    for s in (-1,1):
        box(s*10.8,2.25,0,.5,4.5,7.5,plaster)
        box(s*10.8,.73,0,.53,1.46,7.5,teal)
        for x in (3.2,10.5):
            box(x*s,2.33,-3.4,.44,4.66,.44,"835233")
            box(x*s,.72,-3.4,.53,.9,.53,teal)
            box(x*s,4.1,-3.4,.61,.245,.61,"503932")
            box(x*s,4.2,0,.31,.32,8.3,"805137")
    box(0,4.4,-3.57,22.9,.36,.43,"71442e")
    box(0,4.4,-3.8,22.9,.07,.05,cream)
    for i in range(11):
        box(2*i-10,4.56,0,.14,.14,8.7,"543329")
    tile_roof(11.51,4.36,4.56,1.98)
    # A brass-framed depot board and two hanging lamps.
    box(0,4.27,-3.86,3.49,.99,.13,"bc904b")
    box(0,4.27,-3.94,3.35,.86,.05,teal)
    for s in (-1,1):
        box(6.6*s,3.88,-3.41,.065,.82,.065,dark)
        box(6.6*s,3.47,-3.41,.54,.145,.54,dark)
        box(6.6*s,3.36,-3.41,.35,.12,.35,cream)
        for i in range(3):
            x = s*(.54+i*.30)
            face([(x,4.27,-3.972),(x+s*.24,4.52,-3.972),
                  (x+s*.24,4.02,-3.972)][::s],cream)
    box(0,4.27,-3.98,.36,.36,.03,gold)


def villa():
    box(0,3,0,18,6,12,"ebcfaa")
    for s in (-1,1):
        for y in (.58,3.07,5.86):
            box(0,y,s*6,18.16,.22,.18,"58837c")
            box(s*9,y,0,.18,.22,12.16,"58837c")
        for y in (1.88,4.56):
            for x in (-6,-2,2,6):
                box(x,y,s*6.06,2.04,1.57,.14,"5f4937")
                for dx in (-.45,.45):
                    box(x+dx,y,s*6.14,.84,1.38,.03,"446373")
                box(x,y-.86,s*6.15,2.36,.14,.53,"aa7551")
            for z in (-3.2,0,3.2):
                box(s*9.06,y,z,.15,1.52,1.9,"405963")
                box(s*9.12,y-.82,z,.45,.14,2.06,"b2784c")
    tile_roof(9.46,6.42,6,2.05)


def shelter():
    rng.seed(71)
    # Four reused hardwood posts, galvanized shoes and a low tin canopy.
    for s in (-1, 1):
        for t in (-1, 1):
            x,z = 2.6*s,2.2*t
            box(x,1.9,z,.40,3.8,.4,"905935")
            box(x,.32,z,.44,.64,.44,"46595b")
            for y in (.17,.58,3.34,3.66):
                box(x,y,z,.46,.075,.46,steel)
            for y in (.82,1.04):
                box(x,y,z,.405,.12,.405,gold)
            for y in (.36,3.48):
                box(x,y,z,.48,.075,.075,"94a39b")
        box(0,3.81,2.2*s,6.36,.34,.32,"7b4a31")
        box(2.6*s,3.81,0,.32,.34,5.04,"7b4a31")
        box(0,4.13,s*2.57,6.4,.32,.08,"23626a")
        box(3.18*s,4.13,0,.08,.32,5.2,"23626a")
        box(0,4.26,s*2.62,6.45,.045,.04,cream)
        # B identifies the west depot from either approach.
        box(0,3.72,2.66*s,1.15,1.08,.09,"243d42")
        box(0,3.72,2.72*s,1.05,.98,.045,gold)
        for y in (3.38,3.72,4.06):
            box(-.03*s,y,2.76*s,.42,.115,.04,"273844")
        box(-.21*s,3.72,2.76*s,.12,.78,.04,"273844")
        for y in (3.55,3.89):
            box(.19*s,y,2.76*s,.12,.27,.04,"273844")
    for i in range(9):
        box((i-4)*.72,4.055,0,.14,.18,5.08,rng.choice(wood))
    box(0,4.18,0,6.36,.10,5.13,"38737b")
    for i in range(24):
        box((i-11.5)*.26,4.245,0,.04,.05,5.13,"549397")
    # Low hanging foliage kept above head height.
    for s in (-1,1):
        for i in range(12):
            x = s*(1.35+i*.15)
            for k in range(rng.randint(2,7)):
                y = 4.32-k*.17
                z = (2.69 + .04*cos(i+k))*s
                points = [(x-.16,y,z),(x,y+.16,z),(x+.16,y,z),(x+.05,y-.23,z+s*.09)]
                color = rng.choice(["74953c","89ae45","416941","5b863d"])
                face(points,color)
                face(points[::-1],color)


requested = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
for name, build in [("yard_pallet",pallet),("yard_lumber",lumber),
                    ("yard_container",container),("yard_ramp",ramp),("yard_rail",boxcar),("yard_barrier",barrier),
                    ("yard_guardhouse",guardhouse),("yard_villa",villa),("yard_shelter",shelter)]:
    if requested and name not in requested:
        continue
    build()
    export(name)
