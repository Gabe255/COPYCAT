extends Node3D
## Works out where people can walk on the block and saves it. Run after the map changes: godot --headless --path game res://tests/bake_nav.tscn

const WAYS := {
	"westbrook": [["up Tenth to the clock", Vector3(0, 0, 0), Vector3(0, 0.15, -141)], ["into Market Hall", Vector3(0, 0, -125), Vector3(24, 0.17, -153)], ["up the library steps", Vector3(0, 0, -125), Vector3(24.6, 0.6, -193)], ["over the bridge", Vector3(-79, 0, -125), Vector3(-49, 1.3, -176)], ["to the bandstand", Vector3(0, 0, -125), Vector3(-36.5, 0.61, -197)],
			["the back lane", Vector3(79, 0, -125), Vector3(109.5, 0.15, -170)], ["somebody's porch", Vector3(79, 0, -125), Vector3(91.4, 0.6, -143.1)], ["the last garden", Vector3(140, 0, -125), Vector3(150.6, 0.15, -212)], ["the court", Vector3(0, 0, -214), Vector3(30, 0.15, -233)], ["the canal alley", Vector3(0, 0, -65), Vector3(-30, 0.15, -94)], ["an open window", Vector3(79, 0, -125), Vector3(96.6, 0.15, -164.4)],
			["street to roof", Vector3(0, 0, 0), Vector3(15.5, 17.4, -11.6)], ["street to garage", Vector3(-30, 0, 0), Vector3(19.2, 0.15, 14.2)], ["court to deli", Vector3(40, 0.15, 17), Vector3(15, 0.15, -8.0)], ["end to end", Vector3(-65, 0, 0), Vector3(65, 0, 0)], ["up Tenth", Vector3(0, 0, 48), Vector3(0, 0, -48)],
			["street to the cat", Vector3(80, 0, 0), Vector3(129.5, 0.3, 2.0)], ["yard to staff room", Vector3(145, 0.15, 6), Vector3(134, 0.3, -8.0)], ["fire door to office", Vector3(128, 0.15, 17), Vector3(133, 0.3, 11.5)],
			["pier to cinema", Vector3(0, 0.15, 118), Vector3(-86, 0.15, 6)], ["back lot to the ring", Vector3(40, 0.15, -30), Vector3(79, 0, -50)], ["square to the harbour", Vector3(94, 0.15, 8), Vector3(40, 0.15, 77)]],
	"losangeles": [["street to the snack bar", Vector3(0, 0, 0), Vector3(31, 0.15, -22.4)], ["snack bar to the screen", Vector3(31, 0.15, -22.4), Vector3(30, 0.15, -47)], ["street to stage 4's set", Vector3(0, 0, 0), Vector3(-42, 0.25, -48)], ["street to the ring on stage 9", Vector3(0, 0, 0), Vector3(-18, 0.35, -43.4)], ["ring to the archive", Vector3(-18, 0.35, -43.4), Vector3(-23, 0.15, -53)], ["the fake street", Vector3(-30, 0.15, -14), Vector3(-43, 0.15, -20)],
		["street to rex's pool", Vector3(0, 0, 0), Vector3(-35.4, 0.15, 14.6)], ["pool to his sofa", Vector3(-35.4, 0.15, 14.6), Vector3(-44.4, 0.4, 23.0)], ["street to the taco truck", Vector3(0, 0, 0), Vector3(17, 0.15, 36.4)], ["street to the court", Vector3(0, 0, 0), Vector3(-18, 0.15, 22)], ["street to the lookout", Vector3(0, 0, 0), Vector3(90, 6.4, 0)], ["street to the river", Vector3(0, 0, 0), Vector3(-85, -4, 30)], ["ring", Vector3(-60, 0, -65), Vector3(60, 0, 65)],
		["cab for miami", Vector3(0, 0, 0), Vector3(26.4, 0.15, -6.8)]],
	"miami": [["street to motel", Vector3(0, 0, 0), Vector3(20, 0.15, 25.6)], ["motel to the pool's far side", Vector3(20, 0.15, 25.6), Vector3(31, 0.15, 44)], ["street to the beach", Vector3(0, 0, 0), Vector3(95, 0.1, 10)], ["up a lifeguard's ramp", Vector3(95, 0.1, -10), Vector3(102.6, 1.9, -30)], ["street to the park", Vector3(0, 0, 0), Vector3(-30, 0.15, 15)],
		["valet to Art Walk", Vector3(52, 0.15, 17), Vector3(-30, 0.15, -30)], ["park to the bandstand", Vector3(-30, 0.15, 15), Vector3(-30, 0.7, 50)], ["street to the yacht", Vector3(0, 0, 0), Vector3(-90, 1.2, 14)], ["yacht to the study", Vector3(-90, 1.2, 14), Vector3(-91.6, 1.2, -9.4)],
		["yacht to the galley", Vector3(-84.6, 1.2, 0), Vector3(-87.4, 1.2, -8.8)], ["yacht to the sun deck", Vector3(-90, 1.2, 14), Vector3(-90, 4.5, 0)], ["along the docks", Vector3(-72, 0.15, 0), Vector3(-101, 0.15, 50)], ["back lane", Vector3(28, 0.15, -30), Vector3(60, 0, -25.5)], ["ring", Vector3(-60, 0, -65), Vector3(60, 0, 65)], ["study to the bow", Vector3(-91.6, 1.2, -9.4), Vector3(-90, 1.2, -22)]]}


func _ready() -> void:
	add_child(load(City.at("scene")).instantiate())
	for i in 6:                                                              # what stands on the pavement comes a moment after the pavement
		await get_tree().physics_frame
	var nav := NavigationMesh.new()
	nav.geometry_parsed_geometry_type = NavigationMesh.PARSED_GEOMETRY_STATIC_COLLIDERS
	nav.cell_size = 0.15
	nav.cell_height = 0.1
	nav.agent_radius = 0.3
	nav.agent_height = 1.8
	nav.agent_max_climb = 0.3
	nav.agent_max_slope = 50.0
	nav.region_min_size = 12.0
	nav.edge_max_error = 1.1
	nav.filter_baking_aabb = City.at("walk")
	var from := NavigationMeshSourceGeometryData3D.new()
	NavigationServer3D.parse_source_geometry_data(nav, from, self)
	NavigationServer3D.bake_from_source_geometry_data(nav, from)
	print("nav polygons ", nav.get_polygon_count())
	print("saved ", error_string(ResourceSaver.save(nav, City.file("nav.res"), ResourceSaver.FLAG_COMPRESS)))
	var map := get_world_3d().navigation_map
	NavigationServer3D.map_set_cell_size(map, nav.cell_size)
	NavigationServer3D.map_set_cell_height(map, nav.cell_height)
	var region := NavigationRegion3D.new()
	region.navigation_mesh = nav
	add_child(region)
	while NavigationServer3D.map_get_iteration_id(map) == 0 or NavigationServer3D.map_get_path(map, Vector3(-30, 0, 0), Vector3(30, 0, 0), true).is_empty():
		await get_tree().physics_frame
	var fails := 0
	for t: Array in WAYS[City.now]:
		var way := NavigationServer3D.map_get_path(map, t[1], t[2], true)
		var miss := way[-1].distance_to(t[2]) if way.size() else 999.0
		print("PASS " if miss < 0.8 else "FAIL ", t[0], ": ", way.size(), " points, ends ", snappedf(miss, 0.01), " m away")
		fails += 0 if miss < 0.8 else 1
	get_tree().quit(fails)
