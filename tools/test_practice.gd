# Run with --headless --script res://tools/test_practice.gd
extends SceneTree

func _initialize() -> void:
	call_deferred("_run")


func _run() -> void:
	var packed: PackedScene = load("res://scenes/maps/warehouse/warehouse_map.tscn")
	var world := packed.instantiate()
	root.add_child(world)
	current_scene = world
	var actor := world.get_node("Players/Player_1")
	var target := world.get_node("TargetDummyCenter")
	var hud := get_first_node_in_group("hud")
	actor.position = Vector3(0, 0.05, 6)
	actor._select_weapon(0)
	for frame in range(10):
		await physics_frame
	actor.head.look_at(target.position + Vector3.UP * 1.32)
	for shot in range(4):
		actor._shoot()
		await create_timer(0.15).timeout
	if not target.is_dead or hud.kill_count != 1 or actor.get_current_weapon().current_ammo != 26:
		push_error("Expected four rifle hits, one elimination and 26 rounds")
		quit(1)
		return
	actor._reload()
	await create_timer(3.3).timeout
	if target.is_dead or target.current_health != 100 or actor.get_current_weapon().current_ammo != 30:
		push_error("Practice target reset or rifle reload failed")
		quit(1)
		return
	print("PRACTICE PASS - hits, score, ammunition, reload and target reset")
	quit()
