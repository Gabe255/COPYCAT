extends Node3D
## Works out where people can walk on the block and saves it. Run after the map changes: godot --headless --path game res://tests/bake_nav.tscn


func _ready() -> void:
	add_child(load("res://world/westbrook.tscn").instantiate())
	await get_tree().physics_frame
	var nav := NavigationMesh.new()
	nav.geometry_parsed_geometry_type = NavigationMesh.PARSED_GEOMETRY_STATIC_COLLIDERS
	nav.cell_size = 0.1
	nav.cell_height = 0.1
	nav.agent_radius = 0.3
	nav.agent_height = 1.8
	nav.agent_max_climb = 0.3
	nav.agent_max_slope = 50.0
	nav.region_min_size = 12.0
	nav.edge_max_error = 1.1
	nav.filter_baking_aabb = AABB(Vector3(-70, -1, -52), Vector3(140, 20.5, 104))
	var from := NavigationMeshSourceGeometryData3D.new()
	NavigationServer3D.parse_source_geometry_data(nav, from, self)
	NavigationServer3D.bake_from_source_geometry_data(nav, from)
	print("nav polygons ", nav.get_polygon_count())
	print("saved ", error_string(ResourceSaver.save(nav, "res://assets/westbrook/nav.res", ResourceSaver.FLAG_COMPRESS)))
	var map := get_world_3d().navigation_map
	NavigationServer3D.map_set_cell_size(map, nav.cell_size)
	NavigationServer3D.map_set_cell_height(map, nav.cell_height)
	var region := NavigationRegion3D.new()
	region.navigation_mesh = nav
	add_child(region)
	while NavigationServer3D.map_get_iteration_id(map) == 0 or NavigationServer3D.map_get_path(map, Vector3(-30, 0, 0), Vector3(30, 0, 0), true).is_empty():
		await get_tree().physics_frame
	var fails := 0
	for t: Array in [["street to roof", Vector3(0, 0, 0), Vector3(15.5, 17.4, -11.6)], ["street to garage", Vector3(-30, 0, 0), Vector3(19.2, 0.15, 14.2)], ["court to deli", Vector3(40, 0.15, 17), Vector3(15, 0.15, -8.0)], ["end to end", Vector3(-65, 0, 0), Vector3(65, 0, 0)], ["up Tenth", Vector3(0, 0, 48), Vector3(0, 0, -48)]]:
		var way := NavigationServer3D.map_get_path(map, t[1], t[2], true)
		var miss := way[-1].distance_to(t[2]) if way.size() else 999.0
		print("PASS " if miss < 0.8 else "FAIL ", t[0], ": ", way.size(), " points, ends ", snappedf(miss, 0.01), " m away")
		fails += 0 if miss < 0.8 else 1
	get_tree().quit(fails)
