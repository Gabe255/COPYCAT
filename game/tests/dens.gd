extends Node3D
## Where a trunk or a laundry cart would stand well: floor under it, a wall behind it, room in front. Prints candidates.

func _ready() -> void:
	add_child(load(City.at("scene")).instantiate())
	var region := NavigationRegion3D.new()
	region.navigation_mesh = load(City.file("nav.res"))
	add_child(region)
	var map := get_world_3d().navigation_map
	NavigationServer3D.map_set_active(map, true)
	while NavigationServer3D.map_get_iteration_id(map) < 2:
		await get_tree().physics_frame
	for i in 5:
		await get_tree().physics_frame
	var space := get_world_3d().direct_space_state
	for spec: String in OS.get_environment("NEAR").split(" ", false):
		var n := spec.split_floats(",")                       # x,y,z,how far around
		var best: Array = []
		for i in 9000:
			var at := Vector3(n[0], n[1], n[2]) + Vector3(randf_range(-n[3], n[3]), 0, randf_range(-n[3], n[3]))
			var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(at + Vector3(0, 1.4, 0), at - Vector3(0, 0.9, 0), 1))
			if not hit or hit.normal.y < 0.99:
				continue
			at = hit.position
			for k in 4:
				var yaw := k * PI / 2.0
				var back := Vector3(0, 0, 1).rotated(Vector3.UP, yaw)
				var wall := space.intersect_ray(PhysicsRayQueryParameters3D.create(at + Vector3(0, 0.6, 0), at + Vector3(0, 0.6, 0) + back * 1.0, 1))
				if not wall or absf(wall.normal.dot(back)) < 0.99:
					continue
				var spot: Vector3 = wall.position - back * 0.46 - Vector3(0, 0.6, 0)
				var q := PhysicsShapeQueryParameters3D.new()
				q.shape = BoxShape3D.new()
				q.shape.size = Vector3(1.36, 1.5, 0.80)
				q.transform = Transform3D(Basis(Vector3.UP, yaw), spot + Vector3(0, 0.80, 0))
				q.collision_mask = 9
				if space.intersect_shape(q, 1):
					continue
				q.shape.size = Vector3(1.0, 1.5, 1.3)
				q.transform.origin = spot + Vector3(0, 0.80, 0) - back * 1.1
				if space.intersect_shape(q, 1):
					continue
				var walk := spot - back * 1.1
				if NavigationServer3D.map_get_closest_point(map, walk).distance_to(walk) > 0.35:
					continue
				var both := true
				for s: float in [-0.6, 0.6]:                 # a wall behind both ends of it
					var end := spot + Basis(Vector3.UP, yaw) * Vector3(s, 0.6, 0)
					both = both and not space.intersect_ray(PhysicsRayQueryParameters3D.create(end, end + back * 0.6, 1)).is_empty()
				if both:
					best.append([spot.distance_to(Vector3(n[0], n[1], n[2])), spot, yaw])
		best.sort()
		print("DEN ", spec, " ", best.slice(0, 1).map(func(b: Array) -> String: return "[Vector3(%.2f, %.2f, %.2f), %.2f]" % [b[1].x, b[1].y, b[1].z, b[2]]))
	get_tree().quit()
