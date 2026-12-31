@tool
extends MeshInstance3D
## One deterministic vertex-painted mesh. The parent owns gameplay collisions.
const IVORY = Color("c9af81")
const INK = Color("32444a")
const TEAL = Color("226975")
const GOLD = Color("ffb62c")
const PAINT = Color("e0d3b6")
const PITCH = 0.212556
var brush := SurfaceTool.new()
var rng := RandomNumberGenerator.new()
var frame := Basis.IDENTITY

func _ready() -> void:
    rng.seed = 707
    brush.begin(Mesh.PRIMITIVE_TRIANGLES)
    for angle in [0.0, PI]:
        frame = Basis(Vector3.UP, angle)
        frontage()
        long_wall()
        interior()
    frame = Basis.IDENTITY
    box(0,8.92,0,0.36,0.15,29.55,INK)
    for z in [-9.5,-4.75,0,4.75,9.5]:
        truss(z)
    var mat := StandardMaterial3D.new()
    mat.vertex_color_use_as_albedo = true
    mat.vertex_color_is_srgb = true
    mat.roughness = 0.86
    brush.set_material(mat)
    mesh = brush.commit()
    brush.clear()

func tri(a: Vector3,b: Vector3,c: Vector3,col: Color):
    brush.set_normal(frame * (c-a).cross(b-a).normalized())
    brush.set_color(col)
    for v in [a,b,c]:
        brush.add_vertex(frame*v)

func quad(a: Vector3,b: Vector3,c: Vector3,d: Vector3,col: Color):
    tri(a,b,c,col)
    tri(a,c,d,col)

func face(o: Vector3,u: Vector3,v: Vector3,col: Color):
    quad(o-u+v,o+u+v,o+u-v,o-u-v,col)

func box(x,y,z,w,h,d,col: Color,roll=0.0):
    var p := Vector3(x,y,z)
    var rot := Basis(Vector3.BACK,roll)
    var a: Vector3 = rot.x*w*0.5
    var b: Vector3 = rot.y*h*0.5
    var c: Vector3 = rot.z*d*0.5
    for s in [-1,1]:
        face(p+s*c,s*a,b,col)
        face(p+s*a,-s*c,b,col)
        face(p+s*b,a,-s*c,col)

func beam(x,y,u,v,z,h,d,col):
    var delta := Vector2(u-x,v-y)
    box((x+u)/2.0,(y+v)/2.0,z,delta.length(),h,d,col,delta.angle())

func truss(z):
    box(0,6.95,z,16.6,0.22,0.24,IVORY)
    box(0,7.74,z,0.21,1.65,0.24,IVORY)
    for s in [-1,1]:
        beam(0,8.63,s*8.46,6.83,z,0.21,0.25,IVORY)
        beam(s*0.2,7,s*3.28,7.92,z,0.15,0.2,IVORY)
        box(s*3.4,7.43,z,0.15,0.95,0.22,IVORY)
        box(s*3.4,6.95,z,0.34,0.32,0.28,INK)

func frontage():
    # Triangular infill on both faces closes the daylight gap.
    for s in [-1,1]:
        tri(Vector3(-8.31*s,6.96,14.0),Vector3(0,8.84,14.0),Vector3(8.31*s,6.96,14.0),TEAL.darkened(0.23))
    for i in range(-37,38):
        var x = i*0.215
        var low = 4.2 if abs(x)<2.51 else 1.18
        box(x,(low+7)/2.0,14.215,0.044,7-low,0.047,TEAL.lightened(rng.randf_range(0,0.09)))
        var h = 1.7-abs(x)*PITCH
        box(x,7+h/2,14.025,0.043,h,0.06,TEAL)
    truss(14.48)
    for s in [-1,1]:
        beam(0,8.78,s*8.7,6.93,14.71,0.26,0.15,INK)
        beam(0,8.66,s*8.7,6.81,14.72,0.08,0.16,IVORY)
        box(s*5.28,0.62,14.22,5.52,1.24,0.1,Color("a99983"))
        box(s*5.28,1.24,14.23,5.52,0.065,0.15,INK)
        box(s*7.99,3.46,14.35,0.29,6.92,0.21,IVORY)
        # Framed high windows and metal sill.
        box(s*4,6.45,14.27,7.68,0.71,0.13,INK)
        for i in range(8):
            var x = s*(0.72+0.94*i)
            var glass = Color("497086").lightened(rng.randf_range(0,0.15))
            face(Vector3(x,6.46,14.344),Vector3.RIGHT*0.44,Vector3.UP*0.28,glass)
            tri(Vector3(x-0.44,6.74,14.347),Vector3(x+0.34,6.74,14.347),Vector3(x-0.44,6.32,14.347),glass.lightened(0.12))
        box(s*4,6.08,14.32,7.78,0.075,0.23,IVORY)
        box(s*2.69,2.12,14.29,0.38,4.24,0.22,INK)
        box(s*2.69,1.11,14.414,0.36,2.22,0.06,Color("252f33"))
        for i in range(4):
            var y = 0.55*i
            quad(Vector3(2.69*s-0.18,y+0.22,14.45),Vector3(2.69*s+0.18,y+0.52,14.45),Vector3(2.69*s+0.18,y+0.3,14.45),Vector3(2.69*s-0.18,y,14.45),GOLD)
        box(s*2.15,0.033,17.2,0.085,0.006,5.6,GOLD)
        for j in range(3):
            box(s*(0.46+j*0.72),0.033,14.9,0.14,0.006,0.9,GOLD)
        # Break up the paint with rust flecks, panel seams and bolt heads.
        for level in [1.36,3.47,5.96]:
            box(s*5.35,level,14.243,5.05,0.016,0.01,Color("264e50"))
            for rivet in range(11):
                var px = s*(3.01+rivet*0.43)
                box(px,level,14.255,0.042,0.042,0.017,Color("84968a"))
        for j in range(85):
            var px = s*rng.randf_range(2.93,7.82)
            var y = 1.28+rng.randf()**3*0.66
            if j%4 == 0:
                y = 3.47-rng.randf()*0.10
            var r = rng.randf_range(0.009,0.036)
            var start = Vector3(px,y,14.251)
            var tint = Color("ac7046") if j%3 else Color("7f5238")
            tri(start+Vector3.LEFT*r,start+Vector3.UP*r*rng.randf_range(0.6,3),start+Vector3.RIGHT*r,tint)
        vines(s)
    box(0,4.32,14.34,5.84,0.24,0.37,INK)
    box(0,4.46,14.36,5.96,0.085,0.42,IVORY)
    # Painted 07 with chamfered corners and stencil breaks.
    for y in [4.76,5.78]:
        box(-0.59,y,14.26,0.58,0.225,0.018,PAINT)
    for s in [-1,1]:
        for t in [-1,1]:
            box(-0.59+s*0.38,5.27+t*0.215,14.26,0.23,0.38,0.018,PAINT)
            beam(-0.59+s*0.38,5.27+t*0.34,-0.59+s*0.21,5.27+t*0.51,14.26,0.23,0.018,PAINT)
    box(0.57,5.78,14.26,0.96,0.23,0.018,PAINT)
    beam(0.95,5.72,0.38,4.67,14.26,0.26,0.018,PAINT)

func long_wall():
    for s in [-1,1]:
        box(8.21,0.62,s*8,0.095,1.24,12,Color("a99983"))
        box(8.23,1.24,s*8,0.13,0.065,12,INK)
        for i in range(56):
            box(8.215,4.1,s*(2.07+i*0.214),0.05,5.71,0.042,TEAL)
        for z in [2.1,6,10]:
            box(8.29,3.5,s*z,0.18,7,0.2,IVORY)
        for k in [4,8,12]:
            box(8.25,6.18,s*k,0.1,0.88,3.66,INK)
            for j in range(5):
                box(8.31,6.18,s*(k-1.4+j*0.7),0.03,0.7,0.62,Color("507687"))
        for j in range(65):
            var p := Vector3(8.4+rng.randf()*0.4,0.0,s*(3.1+rng.randf()*10.8))
            leaf(p,Vector3(0.25,rng.randf_range(0.14,0.45),0.08),Color("6f8b14"))
    for i in range(-9,10):
        box(8.215,5.25,i*0.214,0.05,2.95,0.044,TEAL)
    box(8.26,3.7,0,0.2,0.2,4.4,INK)
    box(8.49,6.87,0,0.32,0.25,29.4,INK)

func interior():
    # Line the inside faces behind the same collision planes.
    for s in [-1,1]:
        box(s*5.16,0.71,13.79,5.32,1.4,0.035,Color("9b9982"))
        box(s*5.16,1.43,13.76,5.32,0.095,0.05,GOLD)
        box(s*2.61,2.13,13.73,0.2,4.26,0.14,IVORY)
        box(7.79,0.71,7.91*s,0.035,1.4,11.78,Color("9b9982"))
        box(7.76,1.43,7.91*s,0.05,0.095,11.78,GOLD)
        for z in [2.12,4.75,9.5,13.67]:
            box(7.71,3.44,z*s,0.18,6.88,0.19,IVORY)
        for z in [3.4,7.1,11.6]:
            box(7.73,6.18,z*s,0.08,0.87,2.3,INK)
            for j in [-1,0,1]:
                box(7.68,6.18,z*s+j*0.72,0.04,0.71,0.65,Color("98b8cb"))
        for i in range(7):
            box(s*2.15,0.05,1.0+i*1.94,0.09,0.007,1.17,GOLD)
        # Flush shutter bays and conduit stay outside the usable lanes.
        box(7.74,3.2,s*7.1,0.08,3.35,4.22,INK)
        for i in range(14):
            box(7.689,1.68+0.23*i,s*7.1,0.028,0.21,3.96,Color("47777a"))
        box(7.65,4.91,s*7.1,0.19,0.22,4.32,IVORY)
        box(7.62,5.36,s*7.8,0.09,0.085,11.8,INK)
        for z in [3.1,11.4]:
            box(7.63,3.12,z*s,0.1,3.4,0.082,INK)
            box(7.56,2.2,z*s,0.2,0.59,0.45,Color("54615e"))
            box(7.45,2.24,z*s,0.025,0.11,0.29,GOLD)
        # Exposed diagonal framing on the inner gable.
        beam(2.8*s,4.6,7.6*s,6.73,13.62,0.16,0.14,IVORY)
        box(5.15*s,4.5,13.64,5.05,0.15,0.14,IVORY)
    box(0,4.31,13.71,5.44,0.22,0.19,IVORY)

func vines(s):
    for k in range(9):
        var x = s*(7.97-k*0.275)
        var top = 8.81-abs(x)*PITCH
        var count = int((10-k)*rng.randf_range(1.7,3.3))
        box(x,top,14.68,0.055,0.056,0.48,Color("435126"))
        box(x,top-count*0.09,14.84,0.038,count*0.18,0.04,Color("435126"))
        for j in range(count):
            var y = top-j*0.18
            var side = 1 if j%2 else -1
            var p := Vector3(x+0.018*sin(j*0.56),y,14.85+0.016*cos(k*4+j))
            var size = rng.randf_range(0.16,0.33)
            var dr := Vector3(side*size,-size*1.7,0.08)
            leaf(p,dr,Color("45711c").lightened(rng.randf_range(0,0.21)) if j<4 else Color("26521c").lightened(rng.randf_range(0,0.19)))
    for j in range(16):
        var flower := Vector3(s*rng.randf_range(5.1,8.25),rng.randf_range(0.24,0.5),15.0)
        box(flower.x,flower.y/2,flower.z,0.014,flower.y,0.015,Color("58871e"))
        face(flower,Vector3(0.045,0.023,0),Vector3(-0.021,0.036,0),Color("ffcb11"))
    for j in range(80):
        var p := Vector3(s*rng.randf_range(5.0,8.55),0,14.4+rng.randf_range(0.1,0.62))
        var h := rng.randf_range(0.18,0.53)
        leaf(p,Vector3(rng.randf_range(-0.28,0.28),h,0.13),Color("78a02e").darkened(rng.randf_range(0,0.45)))

func leaf(p: Vector3,dr: Vector3,col: Color):
    var u := Vector3(-dr.y,dr.x,0)*0.30
    var mid := p+dr*0.44
    var ridge := mid+Vector3.BACK*0.053
    for s in [-1,1]:
        var a: Vector3 = mid+s*u
        var b := col if s==1 else col.darkened(0.18)
        var shoulder: Vector3 = p+dr*0.11+s*u*0.77
        if s==-1:
            tri(p,shoulder,a,b)
            quad(p,ridge,p+dr,a,b)
        else:
            tri(p,a,shoulder,b)
            quad(p,a,p+dr,ridge,b)
