@tool
extends Node3D
## Deterministic foliage in world metres. All vegetation is visual only.
var rng := RandomNumberGenerator.new()
var brush := SurfaceTool.new()

func _ready():
    rng.seed = 70731
    build_hills()
    build_groves()
    build_groundcover()

func triangle(a: Vector3, b: Vector3, c: Vector3, color: Color):
    brush.set_color(color)
    brush.set_normal((c-a).cross(b-a).normalized())
    brush.add_vertex(a)
    brush.add_vertex(b)
    brush.add_vertex(c)

func finish(unlit := false) -> ArrayMesh:
    var mat := StandardMaterial3D.new()
    mat.vertex_color_use_as_albedo = true
    mat.vertex_color_is_srgb = true
    mat.cull_mode = BaseMaterial3D.CULL_DISABLED
    if unlit:
        mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
    mat.roughness = 1.0
    brush.set_material(mat)
    brush.index()
    var result := brush.commit()
    brush.clear()
    return result

func scatter(label: String, mesh: Mesh, transforms: Array, shadows: bool):
    var batch := MultiMesh.new()
    batch.transform_format = MultiMesh.TRANSFORM_3D
    batch.mesh = mesh
    batch.instance_count = transforms.size()
    for i in transforms.size():
        batch.set_instance_transform(i,transforms[i])
    var node := MultiMeshInstance3D.new()
    node.name = label
    node.multimesh = batch
    if not shadows:
        node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
    add_child(node)

func build_hills():
    brush.begin(Mesh.PRIMITIVE_TRIANGLES)
    # Extend the ground past the fence under the distant skyline.
    var grass := Color("568143")
    triangle(Vector3(-125,-0.25,-125), Vector3(125,-0.25,-125), Vector3(125,-0.25,125),grass)
    triangle(Vector3(-125,-0.25,-125), Vector3(125,-0.25,125), Vector3(-125,-0.25,125),grass)
    for layer in 3:
        var tint = [Color("417466"),Color("619597"),Color("91b6c4")][layer]
        var distance := 105.0 + layer*55.0
        var ridge := []
        for i in 120:
            var angle := TAU*i/120.0
            var height = 0.105 + 0.055*layer + 0.054*sin(angle*5+layer*4) + 0.017*sin(angle*13+layer) + rng.randf_range(-0.014,0.014)
            ridge.append(Vector3(cos(angle),height,sin(angle))*distance)
        for i in ridge.size():
            var a: Vector3 = ridge[i]
            var b: Vector3 = ridge[(i+1)%ridge.size()]
            var low_a := Vector3(a.x,-12,a.z)
            var low_b := Vector3(b.x,-12,b.z)
            var mid := low_a.lerp(low_b,0.5).lerp(a,0.54)*0.87
            triangle(a,b,mid,tint.lightened(rng.randf_range(0,0.08)))
            triangle(a,mid,low_a,tint)
            triangle(b,low_b,mid,tint.darkened(0.04))
            triangle(low_a,mid,low_b,tint)
    scatter("Hills",finish(true),[Transform3D.IDENTITY],false)

func branch(start: Vector3, end: Vector3, radius: float):
    var axis := (end-start).normalized()
    var u := axis.cross(Vector3.FORWARD).normalized()*radius
    for i in 7:
        var a := u.rotated(axis,TAU*i/7)
        var b := u.rotated(axis,TAU*(i+1)/7)
        var tint := Color("604332").lightened(rng.randf_range(0.0,0.1))
        triangle(start+a,end+a*0.48,start+b,tint)
        triangle(start+b,end+a*0.48,end+b*0.48,tint)

func crown(center: Vector3, width: float, tint: Color):
    var rim := []
    var upper := []
    for i in 9:
        var angle := TAU*i/9
        var ray := Vector3(cos(angle),rng.randf_range(-0.10,0.10),sin(angle))*width
        rim.append(center+ray*rng.randf_range(0.79,1.12))
        upper.append(center+ray*0.66+Vector3.UP*width*0.42)
    for i in 9:
        var j := (i+1)%9
        var lit := tint.lightened(rng.randf_range(0,0.09))
        triangle(rim[i],rim[j],upper[i],lit)
        triangle(upper[i],rim[j],upper[j],tint)
        triangle(upper[i],upper[j],center+Vector3.UP*width*0.57,lit.lightened(0.05))
        triangle(rim[j],rim[i],center-Vector3.UP*width*0.45,tint.darkened(0.22))

func build_groves():
    brush.begin(Mesh.PRIMITIVE_TRIANGLES)
    branch(Vector3(0,-0.4,0),Vector3(0.22,6.7,0),0.53)
    for i in 8:
        var ray := Vector3.RIGHT.rotated(Vector3.UP,2.4*i)
        var end := ray*rng.randf_range(2.1,3.3)+Vector3.UP*(5.5+i*0.41)
        var fork := ray*1.25+Vector3.UP*(3.8+i*0.44)
        branch(Vector3(0.1,2.8+i*0.45,0),fork,0.26)
        branch(fork,end,0.16)
        crown(end,2.55,Color("366625").lerp(Color("85a733"),i/9.0))
        crown(end+ray*1.82-Vector3.UP*0.36,1.28,Color("60922a"))
    crown(Vector3(0,8.8,0),3.1,Color("84a72b"))
    var placements := []
    for side in [-1,1]:
        for z in range(-30,34,8):
            placements.append(plant(Vector3(side*28,0,z),1.0,1.51))
        for x in range(-24,25,8):
            placements.append(plant(Vector3(x,0,side*60),0.86,1.46))
        for z in range(-55,57,7):
            if abs(abs(z)-42) < 11:
                continue
            placements.append(plant(Vector3(side*40,0,z),0.74,1.85))
    scatter("Canopy",finish(),placements,true)

func plant(pos: Vector3, minimum: float, maximum: float) -> Transform3D:
    var size := rng.randf_range(minimum,maximum)
    return Transform3D(Basis(Vector3.UP,rng.randf()*TAU).scaled(Vector3.ONE*size),pos)

func build_groundcover():
    brush.begin(Mesh.PRIMITIVE_TRIANGLES)
    for i in 23:
        var ray := Vector3.RIGHT.rotated(Vector3.UP,i*2.4)
        var foot := ray*rng.randf_range(0.02,0.29)
        var span := ray.cross(Vector3.UP)*rng.randf_range(0.018,0.05)
        var tip := foot+ray*rng.randf_range(0.05,0.24)+Vector3.UP*rng.randf_range(0.13,0.38)
        var mid := foot.lerp(tip,0.48)+Vector3.UP*0.045
        var color := Color("476521").lerp(Color("aac338"),rng.randf())
        triangle(foot-span,mid+span,foot+span,color.darkened(0.21))
        triangle(foot-span,mid-span,mid+span,color)
        triangle(mid-span,tip,mid+span,color.lightened(0.08))
    var clumps := []
    for s in [-1,1]:
        for i in 240:
            clumps.append(plant(Vector3(s*rng.randf_range(22.4,23.8),0,rng.randf_range(-50,50)),0.5,1.65))
        for i in 100:
            var z := rng.randf_range(4.65,13.9)*(-1 if i%2 else 1)
            clumps.append(plant(Vector3(s*rng.randf_range(8.41,9.03),0,z),0.45,1.15))
        for i in 72:
            clumps.append(plant(Vector3(s*rng.randf_range(-9.8,-5.4),0,s*rng.randf_range(22.5,23.22)),0.38,0.89))
        for i in 130:
            var offset := rng.randf_range(-3.15,3.15)
            var edge := rng.randf_range(1.37,1.77)
            if offset < 1.0:
                clumps.append(plant(Vector3(s*(-6.5+offset),0,s*(24.5+edge)),0.3,0.83))
            var band := rng.randf_range(11.4,11.95)
            clumps.append(plant(Vector3(s*band,0,rng.randf_range(40.2,47.7)),0.47,1.26))
        for i in 95:
            var x := rng.randf_range(11.0,17.9)
            clumps.append(plant(Vector3(x,0,s*rng.randf_range(10.97,11.42)),0.35,1.07))
    scatter("Grass",finish(),clumps,false)
