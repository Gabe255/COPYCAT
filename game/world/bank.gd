class_name Bank extends Gems
## Meridian Trust. Marble, three guards, five windows of which two are open, and a round door at the very back.
## Go in as the manager, go in the back way at night, or go in like a movie.

const BOX := 5                     # the first of the little doors, in the list of what there is to take


func _open_up() -> void:
	super()
	roles["people/officer_0"] = "guard"
	roles["people/officer_2"] = "guard"
	var beat: Array = marks.guards
	hire("people/officer", 2, "Security", [[spot(beat[0]), PI, 8.0], [spot(beat[1]), 0.0, 6.0]]).guard = true
	hire("people/officer", 0, "Security", [[spot(beat[2]), 0.0, 7.0], [spot([-5.6, 9.6]) if closed else spot([-3.0, 1.6]), PI, 6.0], [spot([-1.6, 9.4]) if closed else spot([-2.6, 3.8]), 1.0, 6.0]]).guard = true
	if not closed:
		var q := game.stranger()                             # the other window, and the queue for it
		roles[q.look()] = "clerk"
		q.role = "clerk"
		q.post = spot(marks.clerk2)
		q.position = q.post
		add_child(q)
		for i in 3:
			var w := game.stranger()
			w.post = spot([[0.0, 5.6], [0.1, 6.5], [-0.85, 7.35]][i])
			w.position = w.post
			w.facing = PI
			add_child(w)
	for i in 3:
		var l: Array = stock.filter(func(s: Dictionary) -> bool: return s.name == marks.take[BOX + i][0])
		if l.is_empty():
			piece("box%d" % i).rotation.y = -1.9
			continue
		game.loot.erase(l[0])
		var u := [true]
		var b: Array = marks.boxes[i]
		use("PICK", "box %d" % [117, 214, 308][i], spot([b[0] - 0.3, b[1]], minf(b[2], 1.2)), 1.35, 0.25, func() -> void: game.picks.begin("a deposit box", 3, func() -> void:
			u[0] = false
			_slide(piece("box%d" % i), "rotation:y", -1.9, 0.5)
			Sound.play("creak", -10.0, 1.6)
			game.loot.append(l[0])), func() -> bool: return u[0] and _safe_open, true)


func ring(late := 0.0) -> void:
	if not rung:
		game.heat = maxi(game.heat, 2)
	super(late)


func _storm() -> void:
	game.heat = maxi(game.heat, 3)
	super()
