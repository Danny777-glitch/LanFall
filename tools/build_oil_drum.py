"""Run with Blender --background --factory-startup --python tools/build_oil_drum.py."""
from math import cos, sin, tau
from pathlib import Path
from random import Random
import bpy

output = Path(__file__).resolve().parents[1] / "assets/models/overgrowth/oil_drum.glb"
output.parent.mkdir(exist_ok=True, parents=True)
rng = Random(707)
points, polygons, paints = [], [], []
red, dark, rim, yellow = "bb4432", "802e26", "573d35", "efb443"


def surface(indices, paint):
    polygons.append(indices)
    paints.extend([paint] * len(indices))


def turn(profile, x=0, segments=32):
    """Revolve a section about Blender Z. Each row colors the span below it."""
    last = None
    for height, radius, paint in profile:
        start = len(points)
        for i in range(segments):
            angle = tau * i / segments
            points.append((x + radius*cos(angle), radius*sin(angle), height))
        if last is None:
            surface(tuple(reversed(range(start, start+segments))), rim)
        else:
            for i in range(segments):
                j = (i + 1) % segments
                color = paint
                if paint == rim and rng.random() < .22:
                    color = "966042"
                surface((last+i, last+j, start+j, start+i), color)
        last = start
    surface(tuple(range(last, last+segments)), paint)


section = [(0,.341,rim), (.009,.356,rim), (.029,.356,rim),
           (.04,.343,"d06a48"), (.08,.343,dark)]
for height in (.315, .704):
    section.extend([(height-.024,.343,red), (height-.013,.356,dark),
                    (height+.01,.356,red), (height+.024,.343,"e26549")])
    if height < .5:
        section.extend([(.44,.343,red), (.45,.343,yellow), (.47,.343,red),
                        (.564,.343,yellow)])
section.extend([(.966,.343,red), (.974,.357,dark), (.999,.357,rim),
                (1,.331,"de7853"), (.977,.327,rim), (.974,.31,red)])
turn(section)
for offset, radius in [(-.21,.05), (.216,.031)]:
    turn([(.974,radius,rim), (.986,radius,rim), (.992,radius*.8,"b49576"),
          (.995,radius*.62,"474342")], offset, 12)

# Worn enamel and small paint chips concentrated around the raised hoops.
for _ in range(90):
    angle = rng.random()*tau
    z = rng.choice([.102,.271,.377,.61,.756,.922]) + rng.uniform(-.018,.018)
    width = rng.uniform(.008,.064)
    start = len(points)
    for da, dz in [(-width,0), (width,.002), (0,rng.uniform(.004,.016))]:
        points.append((.344*cos(angle+da),.344*sin(angle+da),z+dz))
    surface((start,start+1,start+2),rng.choice(["e4855c","793928","974534"]))

mesh = bpy.data.meshes.new("Rolled steel")
mesh.from_pydata(points, [], polygons)
mesh.update()
drum = bpy.data.objects.new("Depot oil drum", mesh)
bpy.context.collection.objects.link(drum)
colors = mesh.color_attributes.new(name="COLOR_0", type="BYTE_COLOR", domain="CORNER")
for entry, color in zip(colors.data, paints):
    entry.color_srgb = [int(color[i:i+2],16)/255 for i in (0,2,4)] + [1]
mesh.color_attributes.active_color = colors
mat = bpy.data.materials.new("Worn enamel")
mat.use_nodes = True
shader = mat.node_tree.nodes.get("Principled BSDF")
shader.inputs["Roughness"].default_value = .64
node = mat.node_tree.nodes.new("ShaderNodeVertexColor")
node.layer_name = colors.name
mat.node_tree.links.new(node.outputs["Color"], shader.inputs["Base Color"])
mesh.materials.append(mat)
bpy.ops.object.select_all(action="DESELECT")
drum.select_set(True)
bpy.context.view_layer.objects.active = drum
bpy.ops.export_scene.gltf(filepath=str(output), use_selection=True,
                         export_format="GLB", export_vertex_color="ACTIVE")
