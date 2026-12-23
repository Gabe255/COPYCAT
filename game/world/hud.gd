class_name Hud extends Control
## Everything on the glass: map, money, heat, faces, who is noticing him, and what people say. Stays out of the way until it matters.

const FONT := preload("res://assets/fonts/BebasNeue-Regular.ttf")
const INK := Color(0.07, 0.05, 0.10, 0.72)
const VIOLET := Color(0.66, 0.40, 1.0)
const CYAN := Color(0.22, 0.88, 1.0)
const GOLD := Color(1.0, 0.76, 0.30)
const RED := Color(1.0, 0.27, 0.30)
const MAP := Rect2(22, 22, 176, 176)
const PER_M := 2.6
## the block from above, for the map: x0, z0, x1, z1
const BLOCKS: Array[Rect2] = [Rect2(8, -25, 18, 16), Rect2(26, -25, 12, 16), Rect2(38, -25, 14, 16), Rect2(52, -25, 18, 16), Rect2(-24, -25, 16, 16), Rect2(-37, -25, 13, 16), Rect2(-52, -25, 15, 16), Rect2(-70, -25, 18, 16),
	Rect2(-25, 9, 17, 16), Rect2(-39, 9, 14, 16), Rect2(-54, 9, 15, 16), Rect2(-70, 9, 16, 16), Rect2(52, 9, 18, 16), Rect2(8, -56, 16, 31), Rect2(-24, -56, 16, 31), Rect2(8, 25, 16, 31), Rect2(-24, 25, 16, 31)]

var game: Game
var _map := Control.new()
var _split := ColorRect.new()
var _faces := {}
var _kai := ""
var _kai_for := 0.0
var _kai_queue: Array = []
var _notes: Array = []
var _dark := 0.0
var _lost := 0
var _shown_money := 0.0


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	for q in game.people:
		_faces[q.look().get_file()] = load("res://assets/faces/%s.png" % q.look().get_file())
	_faces["miles_body"] = load("res://assets/faces/miles_body.png")
	_split.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_split.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_split.material = ShaderMaterial.new()
	_split.material.shader = load("res://world/split.gdshader")
	_split.show_behind_parent = true
	add_child(_split)
	_map.position = MAP.position
	_map.size = MAP.size
	_map.clip_contents = true
	_map.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_map.draw.connect(_draw_map)
	_map.show_behind_parent = true
	add_child(_map)


func kai(line: String, secs: float) -> void:
	if _kai_for > 0.0 and _kai_queue.size() < 2:
		_kai_queue.append([line, secs])
		_kai_for = minf(_kai_for, 1.2)
	else:
		_kai = line
		_kai_for = secs


func note(line: String, kind: String) -> void:
	_notes.push_front([line, {"gold": GOLD, "face": CYAN, "low": VIOLET}.get(kind, Color.WHITE), 2.6])
	_notes.resize(mini(_notes.size(), 3))


func busted(lost: int) -> void:
	_dark = 3.4
	_lost = lost


func _process(dt: float) -> void:
	_kai_for -= dt
	if _kai_for <= 0.0 and _kai_queue:
		var next: Array = _kai_queue.pop_front()
		_kai = next[0]
		_kai_for = next[1]
	_dark = maxf(_dark - dt, 0.0)
	for n: Array in _notes:
		n[2] -= dt
	_notes = _notes.filter(func(n: Array) -> bool: return n[2] > 0.0)
	_shown_money = move_toward(_shown_money, game.money, dt * maxf(120.0, absf(game.money - _shown_money) * 3.0))
	var t := game.player.thief
	var pull := sin(t.torn * PI)
	_split.visible = pull > 0.01
	(_split.material as ShaderMaterial).set_shader_parameter("pull", pull)
	var touch := game.player.touch
	touch.labels.act = t.target.get("verb", "")
	touch.labels.copy = "COPY" if t.touching else ""
	touch.lit = {"sneak": game.player.sneaking, "run": game.player._run_on}
	touch.progress = t.hold
	touch.faces.clear()
	for i in t.faces.size():
		touch.faces.append(_face_at(i))
	_map.queue_redraw()
	queue_redraw()


func _face_at(i: int) -> Vector2:
	return Vector2(58, 246 + 70 * i)


func _text(at: Vector2, line: String, px: int, tone := Color.WHITE, align := HORIZONTAL_ALIGNMENT_LEFT, wide := -1.0) -> void:
	draw_string_outline(FONT, at, line, align, wide, px, 5, Color(0.04, 0.02, 0.07, 0.75 * tone.a))
	draw_string(FONT, at, line, align, wide, px, tone)


func _plate(r: Rect2, tone := INK) -> void:
	var b := StyleBoxFlat.new()
	b.bg_color = tone
	b.set_corner_radius_all(9)
	draw_style_box(b, r)


func _wide(line: String, px: int) -> float:
	return FONT.get_string_size(line, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x


func _draw() -> void:
	var t := game.player.thief
	var w := size.x
	# map frame
	var frame := StyleBoxFlat.new()
	frame.draw_center = false
	frame.set_border_width_all(3)
	frame.border_color = RED if game.heat > 0 and fmod(Time.get_ticks_msec() * 0.002, 1.0) < 0.5 else VIOLET
	frame.set_corner_radius_all(6)
	draw_style_box(frame, MAP.grow(1.5))
	# faces: his own and the ones he has copied, with what is left in him around the one he wears
	for i in Thief.SLOTS:
		var c := _face_at(i)
		var on := i == t.now
		var r := 31.0 if on else 25.0
		draw_circle(c, r, INK)
		if i < t.faces.size():
			var f: Dictionary = t.faces[i]
			var key: String = (f.look as String).get_file()
			draw_texture_rect(_faces[key], Rect2(c - Vector2(r, r), Vector2(r, r) * 2.0), false, Color.WHITE if on else Color(0.72, 0.70, 0.80))
			if game.is_hot(f.look):
				draw_arc(c, r + 1.0, 0.0, TAU, 40, RED, 3.0, true)
				_text(c + Vector2(r + 16 if on else r + 8, 24 if on else 7), "HOT", 18, RED)
			if on:
				var left := t.stamina / 100.0
				draw_arc(c, r + 6.0, 0.0, TAU, 48, Color(1, 1, 1, 0.16), 5.0, true)
				draw_arc(c, r + 6.0, -PI / 2.0, -PI / 2.0 + TAU * left, 48, RED if left < 0.22 and i > 0 else CYAN if i else VIOLET, 5.0, true)
				_text(c + Vector2(r + 16, 4 if game.is_hot(f.look) else 9), f.name, 24)
			elif not game.player.touch.active:
				_text(c + Vector2(-38 - 7, 8), "" if game.player.touch.pad else str(i + 1), 18, Color(1, 1, 1, 0.6))
		else:
			draw_arc(c, r, 0.0, TAU, 40, Color(1, 1, 1, 0.14), 2.0, true)
	# money, and what is in the bag
	_text(Vector2(w - 330, 62), "$%d" % roundi(_shown_money), 46, Color.WHITE, HORIZONTAL_ALIGNMENT_RIGHT, 300)
	_text(Vector2(w - 330, 88), "tonight  $%d" % game.target, 22, Color(0.80, 0.76, 0.90), HORIZONTAL_ALIGNMENT_RIGHT, 300)
	if t.bag:
		_text(Vector2(w - 330, 116), "bag  $%d   to dre's garage" % t.worth(), 24, GOLD, HORIZONTAL_ALIGNMENT_RIGHT, 300)
	# heat: how many eyes are open
	if game.heat > 0:
		var x := w * 0.5 - 62.0
		for i in 3:
			_eye(Vector2(x + i * 62, 44), i < game.heat)
		var cooling := clampf(game.cool / game.cool_for(), 0.0, 1.0)
		draw_rect(Rect2(w * 0.5 - 92, 68, 184, 5), Color(0, 0, 0, 0.5))
		draw_rect(Rect2(w * 0.5 - 92, 68, 184 * (1.0 - cooling), 5), RED.lerp(CYAN, cooling))
		var hidden := not game.is_hot(t.look())
		_text(Vector2(w * 0.5 - 150, 94), "they don't know this face" if hidden else "stay out of sight" if game.cool > 1.0 else "seen", 22, CYAN if hidden else Color.WHITE if game.cool > 1.0 else RED, HORIZONTAL_ALIGNMENT_CENTER, 300)
	_people()
	_prompt(t)
	for i in _notes.size():
		var n: Array = _notes[i]
		_text(Vector2(0, 138 + i * 34 - 14 * maxf(n[2] - 2.35, 0.0) * 4.0), n[0], 34 if i == 0 else 26, Color(n[1], minf(n[2] * 2.0, 1.0) * (1.0 if i == 0 else 0.6)), HORIZONTAL_ALIGNMENT_CENTER, w)
	if _kai_for > 0.0:
		var px := 25
		var wide := _wide(_kai, px)
		var a := minf(_kai_for * 3.0, 1.0)
		var at := Vector2(w * 0.47 - wide * 0.5, size.y - 40)
		_plate(Rect2(at.x - 62, at.y - 27, wide + 78, 38), Color(INK, 0.72 * a))
		_text(at - Vector2(50, 0), "KAI", px, Color(0.25, 0.90, 0.80, a))
		_text(at, _kai, px, Color(1, 1, 1, a))
	if _dark > 0.0:
		var k := smoothstep(0.0, 0.7, _dark) * smoothstep(3.4, 2.7, _dark)
		draw_rect(Rect2(Vector2.ZERO, size), Color(0.03, 0.01, 0.05, k))
		_text(Vector2(0, size.y * 0.47), "CAUGHT", 120, Color(RED, k), HORIZONTAL_ALIGNMENT_CENTER, w)
		_text(Vector2(0, size.y * 0.47 + 44), "they kept the bag  -$%d" % _lost if _lost else "nothing on you. lucky.", 32, Color(1, 1, 1, k), HORIZONTAL_ALIGNMENT_CENTER, w)


func _eye(c: Vector2, open: bool) -> void:
	var lid := PackedVector2Array()
	for i in 25:
		var u := i / 24.0 * TAU
		lid.append(c + Vector2(cos(u) * 24.0, sin(u) * (13.0 if open else 2.5) * (1.0 - 0.35 * absf(cos(u)))))
	draw_colored_polygon(lid.slice(0, 24), Color(1, 1, 1, 0.95) if open else Color(0, 0, 0, 0.5))
	if open:
		draw_circle(c, 9.5, RED)
		draw_circle(c, 4.5, Color(0.05, 0.02, 0.08))
	draw_polyline(lid, INK if open else Color(1, 1, 1, 0.4), 2.5, true)


func _on_screen(at: Vector3) -> Vector2:
	var cam := game.player.cam
	return Vector2.INF if cam.is_position_behind(at) else cam.unproject_position(at)


func _people() -> void:
	var me := game.player.global_position
	for q in game.people:
		var far := q.global_position.distance_to(me)
		if far > 32.0 or absf(q.global_position.y - me.y) > 7.0:
			continue
		var at := _on_screen(q.get_global_transform_interpolated().origin + Vector3(0, 2.05, 0))
		if q.alert > 0.04 and not q.body.dancing or q.cop and q.mood != Person.CALM:
			var tone := RED if q.mood == Person.CHASE else Color.WHITE.lerp(GOLD, q.alert * 2.0) if q.alert < 0.5 else GOLD.lerp(RED, q.alert * 2.0 - 1.0)
			if at != Vector2.INF:                               # fills up as they make up their mind
				var mark := "!" if q.mood == Person.CHASE or q.alert >= 1.0 else "?"
				var c := at - Vector2(0, 20)
				draw_circle(c, 19.0, INK)
				draw_circle(c, 15.0, Color(tone, 1.0 if mark == "!" else 0.25))
				if mark == "?":
					draw_arc(c, 17.0, -PI / 2.0, -PI / 2.0 + TAU * q.alert, 32, tone, 4.5, true)
				draw_string(FONT, c + Vector2(-15, 10), mark, HORIZONTAL_ALIGNMENT_CENTER, 30, 28, Color.WHITE)
			if q.alert > 0.04 or q.mood == Person.CHASE:                 # and an arc on the side they are on
				var to := q.global_position - me
				var a := -PI / 2.0 + wrapf(atan2(-to.z, to.x) * -1.0 + PI / 2.0 + game.player.yaw, -PI, PI)
				draw_arc(size * 0.5, 205.0, a - 0.16, a + 0.16, 12, Color(tone, 0.35 + 0.6 * q.alert), 5.0 + 7.0 * q.alert, true)
		if q.says != "" and at != Vector2.INF and far < 24.0:
			var px := int(clampf(30.0 - far * 0.5, 19.0, 27.0))
			var wide := _wide(q.says, px)
			at.x = clampf(at.x, wide * 0.5 + 20, size.x - wide * 0.5 - 20)
			at.y = clampf(at.y - (58 if q.alert > 0.04 or q.cop and q.mood != Person.CALM else 6), 215, size.y - 190)
			_plate(Rect2(at.x - wide * 0.5 - 12, at.y - px, wide + 24, px + 11), Color(0.97, 0.94, 0.88, 0.95))
			draw_string(FONT, Vector2(at.x - wide * 0.5, at.y), q.says, HORIZONTAL_ALIGNMENT_LEFT, -1, px, Color(0.10, 0.06, 0.15))


func _prompt(t: Thief) -> void:
	var touch := game.player.touch
	var line := ""
	if t.target:
		var at := _on_screen(t.target.node.global_position + Vector3(0, 1.35 if t.target.kind != "pocket" else 1.15, 0))
		if at != Vector2.INF:
			line = t.target.name + ("   $%d" % t.target.worth if t.target.worth else "")
			_tag(at, "" if touch.active else "X" if touch.pad else "E", t.target.verb + "  " + line if not touch.active else line, GOLD, t.hold)
	if t.touching and not touch.active:
		var at := _on_screen(t.touching.global_position + Vector3(0, 1.55, 0))
		if at != Vector2.INF:
			_tag(at, "Y" if touch.pad else "F", "COPY  " + t.touching.face_name, CYAN, 0.0)


func _tag(at: Vector2, key: String, line: String, tone: Color, full: float) -> void:
	var wide := _wide(line, 25) + (40 if key else 0)
	var r := Rect2(clampf(at.x - wide * 0.5 - 12, 220, size.x - wide - 40), clampf(at.y - 20, 130, size.y - 170), wide + 24, 38)
	_plate(r)
	if full > 0.0:
		_plate(Rect2(r.position, Vector2(maxf(r.size.x * full, 18.0), r.size.y)), Color(tone, 0.55))
	if key:
		_plate(Rect2(r.position + Vector2(8, 6), Vector2(27, 26)), tone)
		draw_string(FONT, r.position + Vector2(8, 27), key, HORIZONTAL_ALIGNMENT_CENTER, 27, 23, Color(0.08, 0.05, 0.12))
	draw_string(FONT, r.position + Vector2(12 + (32 if key else 0), 28), line, HORIZONTAL_ALIGNMENT_LEFT, -1, 25, Color.WHITE)


func _draw_map() -> void:
	var p := game.player
	var me := Vector2(p.global_position.x, p.global_position.z)
	var mid := MAP.size * 0.5
	_map.draw_rect(Rect2(Vector2.ZERO, MAP.size), Color(0.15, 0.13, 0.20, 0.88))
	_map.draw_set_transform_matrix(Transform2D(p.yaw, Vector2(PER_M, PER_M), 0.0, mid) * Transform2D(0.0, -me))
	_map.draw_rect(Rect2(-70, -5, 140, 10), Color(0.34, 0.31, 0.42))
	_map.draw_rect(Rect2(-4, -52, 8, 104), Color(0.34, 0.31, 0.42))
	for b in BLOCKS:
		_map.draw_rect(b, Color(0.07, 0.06, 0.10))
	_map.draw_rect(Rect2(8, 9, 20, 16), Color(0.10, 0.34, 0.34))
	_map.draw_rect(Rect2(28, 9, 24, 16), Color(0.24, 0.18, 0.34))
	for q in game.people:
		if q.cop:
			var at := Vector2(q.global_position.x, q.global_position.z)
			var tone := RED if q.mood == Person.CHASE else GOLD if q.mood != Person.CALM else Color(0.35, 0.60, 1.0)
			var ahead := Vector2(sin(q.body.rotation.y), cos(q.body.rotation.y))
			_map.draw_colored_polygon(PackedVector2Array([at, at + ahead.rotated(-0.9) * 11.0, at + ahead * 14.0, at + ahead.rotated(0.9) * 11.0]), Color(tone, 0.22))
			_map.draw_circle(at, 1.7, tone)
	for l in game.loot:
		if l.there:
			var at := Vector2(l.node.global_position.x, l.node.global_position.z)
			_map.draw_colored_polygon(PackedVector2Array([at + Vector2(0, -2.1), at + Vector2(2.1, 0), at + Vector2(0, 2.1), at + Vector2(-2.1, 0)]), GOLD)
	_map.draw_set_transform_matrix(Transform2D.IDENTITY)
	var home := (Vector2(Game.DROP.x, Game.DROP.z) - me).rotated(p.yaw) * PER_M + mid             # the garage stays on the edge when it is far
	home = home.clamp(Vector2(13, 13), MAP.size - Vector2(13, 13))
	_map.draw_circle(home, 9.0, Color(0.14, 0.72, 0.68))
	_map.draw_string(FONT, home + Vector2(-9, 6), "D", HORIZONTAL_ALIGNMENT_CENTER, 18, 17, Color.WHITE)
	var nose := Vector2(0, -9).rotated(p.yaw - p.body.rotation.y + PI)
	_map.draw_colored_polygon(PackedVector2Array([mid + nose, mid + nose.rotated(2.5) * 0.8, mid - nose * 0.25, mid + nose.rotated(-2.5) * 0.8]), Color.WHITE)
