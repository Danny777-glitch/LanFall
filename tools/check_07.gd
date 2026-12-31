extends SceneTree
func _initialize():
    call_deferred("run")
func run():
    var building = load("res://scenes/maps/warehouse/props/bgmi_tdm_warehouse.tscn").instantiate()
    root.add_child(building)
    await physics_frame
    await physics_frame
    var detail = building.get_node("Warehouse07")
    if detail.mesh == null:
        quit(1)
        return
    print("bounds ",detail.mesh.get_aabb()," triangles ",detail.mesh.surface_get_array_len(0)/3)
    for slope in [building.get_node("RoofSlopeWest"),building.get_node("RoofSlopeEast")]:
        var edge = slope.mesh.size.x/2.0 * sign(slope.position.x)
        var ridge = slope.to_global(Vector3(-edge,0,0))
        var eave = slope.to_global(Vector3(edge,0,0))
        if abs(ridge.x)>0.015 or ridge.y-eave.y<1.8 or abs(eave.y-7.0)>0.08:
            push_error("Roof pitch or alignment failed")
            quit(1)
            return
    print("Both roof slopes meet at the ridge")
    var space = building.get_world_3d().direct_space_state
    var tests := 0
    for s in [-1,1]:
        for offset in [0.0,1.8,2.1,2.6,5.5]:
            for side in [false,true]:
                var p = Vector3(6*s,1.6,offset) if side else Vector3(offset,1.6,12*s)
                var q = Vector3(10*s,1.6,offset) if side else Vector3(offset,1.6,16*s)
                var hit = space.intersect_ray(PhysicsRayQueryParameters3D.create(p,q))
                if hit.is_empty() != (offset < (2.0 if side else 2.5)):
                    push_error(str("Blocked or missing wall: ",p))
                    quit(1)
                    return
                tests += 1
    print(tests," entry and wall probes passed")
    for side in [-1,1]:
        for probe in [[4.2,2.5,1.32],[5.5,2.2,1.045]]:
            var top = Vector3(side*probe[0],2.5,side*probe[1])
            var hit = space.intersect_ray(PhysicsRayQueryParameters3D.create(top,top-Vector3.UP*3))
            if hit.is_empty() or abs(hit.position.y-probe[2])>0.01:
                push_error(str("Unexpected cover height below ",top))
                quit(1)
                return
    print("Both indoor crate stacks and drums have matching collision heights")
    quit()
