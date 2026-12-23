extends Node3D
## Free walk around Westbrook, starting at the rooftop party.

var player := Player.new()


func _ready() -> void:
	add_child(load("res://world/westbrook.tscn").instantiate())
	player.position = Vector3(15.5, 17.5, -11.6)
	add_child(player)
	player.add_child(StreetLight.new())
	player.body.rotation.y = PI
	get_window().size_changed.connect(_fit)
	_fit()


func _fit() -> void:          # very sharp screens draw the 3D a little smaller to stay smooth
	get_viewport().scaling_3d_scale = clampf(1700.0 / get_window().size.x, 0.5, 1.0)
