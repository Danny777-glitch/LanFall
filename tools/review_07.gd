extends SceneTree
# Run with --script res://tools/review_07.gd -- before (or after).
func _initialize():
    call_deferred("capture")

func capture():
    var scene = load("res://scenes/maps/warehouse/warehouse_map.tscn").instantiate()
    root.add_child(scene)
    current_scene = scene
    await process_frame
    for layer in scene.find_children("*", "CanvasLayer", true, false):
        layer.hide()
    var cam = Camera3D.new()
    root.add_child(cam)
    cam.make_current()
    # Free camera captures would otherwise show a floating first-person weapon.
    for player in scene.get_node("Players").get_children():
        player.hide()
    cam.fov = 54
    var prefix = OS.get_cmdline_user_args()[0]
    var views = {
        "south": [Vector3(0,1.7,27),Vector3(0,4.08,14)],
        "side": [Vector3(17,3.2,22),Vector3(2,3.8,8)],
        "north": [Vector3(0,1.7,-27),Vector3(0,4.08,-14)],
        "inside": [Vector3(0,1.7,11),Vector3(0,3,-8)]
    }
    var folder = ProjectSettings.globalize_path("res://../Warehouse07-Review/")
    DirAccess.make_dir_recursive_absolute(folder)
    for key in views:
        cam.look_at_from_position(views[key][0],views[key][1])
        for i in range(28):
            await process_frame
        await RenderingServer.frame_post_draw
        var result = root.get_texture().get_image().save_png(folder+prefix+"-"+key+".png")
        print("capture ",key,": ",error_string(result))
    quit()
