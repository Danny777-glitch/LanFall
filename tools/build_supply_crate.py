"""Build Warehouse 07's wooden stores crate using Blender in background mode."""
from pathlib import Path
from math import atan2, hypot, sin, cos, pi
import random
import bpy
from mathutils import Vector

root = Path(__file__).resolve().parents[1]
output = root / "assets/models/overgrowth/supply_crate.glb"
output.parent.mkdir(parents=True, exist_ok=True)
rng = random.Random(702)
vertices, faces, colors = [], [], []
wood = ["956b44", "99724e", "a7784b", "876440", "ad8458", "94704c"]
rim, steel, glint, ivory = "bc9264", "425453", "97a19a", "eddbab"


def face(points, color):
    start = len(vertices)
    vertices.extend(points)
    faces.append(tuple(range(start, len(vertices))))
    colors.extend([color] * len(points))


def box(center, size, color, angle=0):
    """Small chamfers catch sunlight on the frame and braces."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=center)
    obj = bpy.context.object
    obj.dimensions = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.rotation_euler.y = angle
    bevel = obj.modifiers.new("Cut edges", "BEVEL")
    bevel.width = min(0.009, min(size) / 5)
    bevel.segments = 1
    bpy.ops.object.modifier_apply(modifier=bevel.name)
    bpy.context.view_layer.update()
    for poly in obj.data.polygons:
        face([tuple(obj.matrix_world @ obj.data.vertices[i].co) for i in poly.vertices], color)
    bpy.data.objects.remove(obj, do_unlink=True)


def panel(sign, points, color, depth):
    pts = [(x * sign, depth * -sign, z) for x, z in points]
    face(pts, color)


def mark(sign, x, z, w, h, color, depth):
    panel(sign, [(x,z),(x+w,z),(x+w,z+h),(x,z+h)], color, depth)


# Individual slats, end boards and lid. Mesh origin at the footprint centre.
box((0,0,.42),(1.22,1.02,.75),"564839")
for sign in [-1, 1]:
    for i in range(5):
        z = .114 + i*.153
        box((0, sign*.538, z),(1.28,.046,.148),rng.choice(wood))
        for _ in range(6):
            x = rng.uniform(-.58,.43)
            y = z+rng.uniform(-.05,.05)
            length = rng.uniform(.07,.23)
            panel(sign,[(x,y),(x+length*.29,y-.005),(x+length,y+.002),(x+length*.33,y+.004)],rng.choice(["77583b","b08a62"]),.562)
        box((sign*.624,0,z),(.044,1.05,.148),rng.choice(wood))
    for x in [-.561,.561]:
        box((x,sign*.56,.425),(.108,.037,.823),rim)
    for z in [.062,.79]:
        box((0,sign*.563,z),(1.32,.032,.105),rim)
        box((sign*.645,0,z),(.036,1.1,.105),rim)
    box((0,sign*.561,.418),(hypot(.97,.58),.036,.085),rim,-atan2(.58,.97))
    for x in [-.574,.574]:
        for z in [.09,.748]:
            mark(sign,x-.048,z-.042,.096,.084,steel,.581)
            for dx in [-.027,.027]:
                mark(sign,x+dx-.006,z-.007,.012,.014,glint,.582)
    # Teal depot tag and stencil 07 on the upper left.
    mark(sign,-.47,.534,.34,.15,"346b6b",.563)
    for x,z,w,h in [(-.42,.56,.018,.096),(-.35,.56,.018,.096),(-.40,.56,.051,.016),(-.40,.64,.051,.016),(-.30,.64,.09,.016)]:
        mark(sign,x,z,w,h,ivory,.565)
    panel(sign,[(-.232,.64),(-.21,.64),(-.255,.56),(-.278,.56)],ivory,.565)
    for x in [.25,.33]:
        mark(sign,x-.012,.19,.024,.072,ivory,.563)
        panel(sign,[(x-.033,.255),(x+.033,.255),(x,.294)],ivory,.563)
for i in range(7):
    box((-.545+i*.182,0,.807),(.178,1.05,.054),rng.choice(wood))
for x in [-.49,.49]:
    box((x,0,.838),(.081,1.12,.024),steel)
mesh = bpy.data.meshes.new("Planks and fittings")
mesh.from_pydata(vertices, [], faces)
mesh.update()
obj = bpy.data.objects.new("Depot 07 supply crate", mesh)
bpy.context.collection.objects.link(obj)
attr = mesh.color_attributes.new(name="COLOR_0", type="BYTE_COLOR", domain="POINT")
for slot, color in zip(attr.data, colors):
    slot.color_srgb = [int(color[i:i+2],16)/255 for i in (0,2,4)]+[1.]
mat = bpy.data.materials.new("Warehouse painted timber")
mat.use_nodes = True
shader = mat.node_tree.nodes.get("Principled BSDF")
shader.inputs["Roughness"].default_value = .82
paint = mat.node_tree.nodes.new("ShaderNodeVertexColor")
paint.layer_name = attr.name
mesh.color_attributes.active_color = attr
mat.node_tree.links.new(paint.outputs["Color"], shader.inputs["Base Color"])
mesh.materials.append(mat)
bpy.ops.object.select_all(action="DESELECT")
obj.select_set(True)
bpy.context.view_layer.objects.active = obj
bpy.ops.export_scene.gltf(filepath=str(output), use_selection=True,
    export_format="GLB", export_vertex_color="ACTIVE", export_yup=True)

