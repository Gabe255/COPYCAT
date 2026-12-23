extends Node3D
## Free walk around Westbrook, starting at the rooftop party.

var player := Player.new()


func _ready() -> void:
	add_child(load("res://world/westbrook.tscn").instantiate())
	player.position = Vector3(15.5, 17.5, -11.6)
	add_child(player)
	player.add_child(StreetLight.new())
	player.body.rotation.y = PI
