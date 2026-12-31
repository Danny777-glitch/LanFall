# Start two Godot processes with --headless --script res://tools/test_lan.gd
# and pass -- host to the first and -- join to the second.
extends SceneTree

func _initialize() -> void:
	call_deferred("_run")


func _run() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() != 1 or args[0] not in ["host", "join"]:
		push_error("Expected -- host or -- join")
		quit(1)
		return
	create_timer(25.0).timeout.connect(func():
		push_error("Timed out waiting for the other process")
		quit(1))
	var host := args[0] == "host"
	var net := root.get_node("NetworkManager")
	var packed: PackedScene = load("res://scenes/maps/warehouse/warehouse_map.tscn")
	if host:
		if net.host_game("host", 38871) != OK:
			quit(1)
			return
	else:
		if net.join_game("127.0.0.1", "join", 38871) != OK:
			quit(1)
			return
		await net.server_joined
		# Simulate a slower PC loading the map.
		await create_timer(0.5).timeout
	var world := packed.instantiate()
	root.add_child(world)
	current_scene = world
	var actors := world.get_node("Players")
	while actors.get_child_count() < 2:
		await process_frame
	var a := actors.get_node("Player_1")
	var b := actors.get_child(1)
	if a.is_local_player != host or b.is_local_player == host or a.position.z * b.position.z >= 0:
		push_error("Invalid ownership or spawns")
		quit(1)
		return
	while net.viewers.get(1, []).is_empty() or net.viewers.get(b.peer_id, []).is_empty():
		await process_frame
	await process_frame
	if not get_nodes_in_group("targets").is_empty():
		push_error("Practice targets leaked into LAN")
		quit(1)
		return
	if host:
		a.position.x += 1.0
		while b.position.x > 3.2:
			await process_frame
		await create_timer(3.5).timeout
		b.take_damage_with_attacker(150, "host", 1)
	else:
		while a.position.x < -3.2:
			await process_frame
		b.position.x -= 1.0
	while not b.is_dead:
		await process_frame
	while b.is_dead:
		await process_frame
	if b.current_health != b.max_health or absf(b.position.x - 4.0) > 0.1 or net.players[1].kills != 1:
		push_error("Respawn or score mismatch")
		quit(1)
		return
	if host:
		while actors.get_child_count() > 1:
			await process_frame
	print("LAN PASS ", args[0])
	net.disconnect_game()
	quit()
