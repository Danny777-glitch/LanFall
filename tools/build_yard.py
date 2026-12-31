"""Run with Blender --background --factory-startup --python tools/build_yard.py."""
from pathlib import Path
from math import sin, cos, tau
from random import Random
import bpy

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


for name, build in [("yard_pallet",pallet),("yard_lumber",lumber),
                    ("yard_container",container),("yard_ramp",ramp)]:
    build()
    export(name)
