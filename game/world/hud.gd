class_name Hud extends Control
## Everything on the glass: map, money, heat, faces, who is noticing him, and what people say. Stays out of the way until it matters.

const HAND := preload("res://assets/fonts/PatrickHand-Regular.ttf")
const MARKER := preload("res://assets/fonts/PermanentMarker-Regular.ttf")
const FONT := preload("res://assets/fonts/BebasNeue-Regular.ttf")
const BRUSH := preload("res://assets/ui/brush.png")
const WIDE := preload("res://assets/ui/wide.png")
const PANEL := preload("res://assets/ui/panel.png")
enum { CALM, SMIRK, LAUGH, THINK, SHOCK, FOCUS }          # Kai's faces, as they come on his sheet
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
var _kai_mood := 0
var _kai_for := 0.0
var _kai_in := 0.0                # 0 off the bottom of the screen, 1 settled
var _kai_faces: Array[Texture2D] = []
var _kai_voice := AudioStreamPlayer.new()
var _line := RichTextLabel.new()
var _papers := {}
var _voices := {}
var _card := {}                   # who he just became
var _card_t := 0.0
var _slow := 0.0
var _clock := 0.0
var _kai_queue: Array = []
var _notes: Array = []
var _dark := 0.0
var _lost := 0
var _shown_money := 0.0
var _typed := 0.0
var _pace := 40.0                 # letters a second, so they land as he says them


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
	for i in 6:
		_kai_faces.append(load("res://assets/ui/kai_%d.png" % i))
	for named: String in ["night", "talk", "shout"]:
		var b := StyleBoxTexture.new()
		b.texture = load("res://assets/ui/%s.png" % named)
		b.set_texture_margin_all(26)
		_papers[named] = b
	_line.bbcode_enabled = true
	_line.scroll_active = false
	_line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_line.size = Vector2(430, 72)
	_line.add_theme_font_override("normal_font", HAND)
	_line.add_theme_font_size_override("normal_font_size", 27)
	_line.add_theme_constant_override("line_separation", -5)
	add_child(_line)
	_kai_voice.volume_db = 2.0
	add_child(_kai_voice)
	for id: String in Game.KAI:
		_voices[id] = load("res://assets/voice/kai_%s.ogg" % id)
	var small := (_papers.night as StyleBoxTexture).duplicate() as StyleBoxTexture
	small.set_texture_margin_all(17)
	_papers.tag = small


## A word between *stars* is the one he leans on.
func kai(id: String) -> void:
	var line: String = Game.KAI[id][0]
	var mood: int = Game.KAI[id][1]
	if mood == SHOCK:                                                    # trouble talks over everything
		_kai_queue.clear()
	elif _kai_for > 0.0 or game.film > 0.0:
		_kai_queue = [id]
		return
	var secs: float = _voices[id].get_length()
	_kai_voice.stream = _voices[id]
	_kai_voice.play()
	_kai_mood = mood
	_kai_for = secs + 1.1
	_pace = line.length() / secs * 1.1
	var bits := line.split("*")
	_line.text = ""
	for i in bits.size():
		_line.text += "[color=#46f0d8]%s[/color]" % bits[i] if i % 2 else bits[i]
	_line.visible_characters = 0
	_typed = 0.0


func note(line: String, kind: String, under: String) -> void:
	_notes.push_front([line, {"gold": GOLD, "face": Color(0.10, 0.66, 0.62), "low": VIOLET}.get(kind, VIOLET), 0.0, under])
	_notes.resize(mini(_notes.size(), 2))


## The moment he turns into somebody: their name painted across the screen, and time holds its breath the first time.
func became(f: Dictionary, first: bool) -> void:
	_card = {"face": (f.look as String).get_file(), "name": f.name, "over": "you're now" if f.look != "miles/miles_body" else "back to being", "secs": 1.9 if first else 1.1, "first": first}
	_card_t = 0.0
	_slow = 0.55 if first else 0.0


func busted(lost: int) -> void:
	_dark = 3.4
	_lost = lost


func _process(dt: float) -> void:
	dt /= Engine.time_scale                      # the screen keeps its own time
	_clock += dt
	_slow = maxf(_slow - dt, 0.0)
	Engine.time_scale = 0.35 if _slow > 0.0 else 1.0
	_kai_for = maxf(_kai_for - dt, 0.0)
	if _kai_for <= 0.0 and game.film <= 0.0 and _kai_queue:
		kai(_kai_queue.pop_front())
	_kai_in = move_toward(_kai_in, 1.0 if _kai_for > 0.0 else 0.0, dt * 3.6)
	_typed += dt * _pace
	_line.visible_characters = int(_typed)
	_card_t += dt
	_dark = maxf(_dark - dt, 0.0)
	for n: Array in _notes:
		n[2] += dt
	_notes = _notes.filter(func(n: Array) -> bool: return n[2] < 2.6)
	_shown_money = move_toward(_shown_money, game.money, dt * maxf(120.0, absf(game.money - _shown_money) * 3.0))
	var t := game.player.thief
	var pull := sin(t.torn * PI)
	_split.visible = pull > 0.01
	(_split.material as ShaderMaterial).set_shader_parameter("pull", pull)
	var touch := game.player.touch
	touch.labels.act = t.target.get("verb", "")
	touch.labels.copy = "COPY" if t.touching else ""
	touch.visible = game.film <= 0.0
	_map.visible = game.film <= 0.0
	touch.lit = {"sneak": game.player.sneaking, "run": game.player._run_on}
	touch.progress = t.hold
	touch.faces.clear()
	for i in t.faces.size():
		touch.faces.append(_face_at(i))
	_map.queue_redraw()
	queue_redraw()


func _face_at(i: int) -> Vector2:
	return Vector2(58, 246 + 70 * i)


func _text(at: Vector2, line: String, px: int, tone := Color.WHITE, align := HORIZONTAL_ALIGNMENT_LEFT, wide := -1.0, font: Font = HAND) -> void:
	draw_string_outline(font, at, line, align, wide, px, 7, Color(0.04, 0.02, 0.07, 0.8 * tone.a))
	draw_string(font, at, line, align, wide, px, tone)


## Comes in too big or too far and settles, like something slapped on a wall.
func _slap(t: float, secs := 0.22) -> float:
	var u := clampf(t / secs, 0.0, 1.0) - 1.0
	return 1.0 + 2.7 * u * u * u + 1.7 * u * u


## Words on a stroke of paint, centred on a point.
func _painted(c: Vector2, line: String, px: int, tone: Color, tilt := -0.04, grow := 1.0, ink := Color.WHITE) -> void:
	var wide := MARKER.get_string_size(line, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x
	draw_set_transform(c, tilt, Vector2(grow, grow))
	draw_texture_rect(BRUSH, Rect2(-wide * 0.5 - px * 0.75, -px * 0.72, wide + px * 1.7, px * 1.42), false, tone)
	draw_string(MARKER, Vector2(-wide * 0.5, px * 0.34), line, HORIZONTAL_ALIGNMENT_LEFT, -1, px, ink)
	draw_set_transform(Vector2.ZERO)


func _plate(r: Rect2, tone := INK) -> void:
	var b := StyleBoxFlat.new()
	b.bg_color = tone
	b.set_corner_radius_all(9)
	draw_style_box(b, r)


func _wide(line: String, px: int, font: Font = HAND) -> float:
	return font.get_string_size(line, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x


func _draw() -> void:
	var t := game.player.thief
	var w := size.x
	if game.film > 0.0:
		_draw_opening(w, 4.8 - game.film)
		return
	if _card and _card.first and _card_t < 1.7:                         # the picture goes wide, like film
		var bar := 62.0 * smoothstep(0.0, 0.18, _card_t) * smoothstep(1.7, 1.4, _card_t)
		draw_rect(Rect2(0, 0, w, bar), Color.BLACK)
		draw_rect(Rect2(0, size.y - bar, w, bar + 1), Color.BLACK)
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
				_painted(c + Vector2(r + (42 if on else 28), 20 if on else 2), "HOT", 15, RED)
			if on:
				var left := t.stamina / 100.0
				draw_arc(c, r + 6.0, 0.0, TAU, 48, Color(1, 1, 1, 0.16), 5.0, true)
				draw_arc(c, r + 6.0, -PI / 2.0, -PI / 2.0 + TAU * left, 48, RED if left < 0.22 and i > 0 else CYAN if i else VIOLET, 5.0, true)
				_text(c + Vector2(r + 16, 3 if game.is_hot(f.look) else 9), f.name, 26)
			elif not game.player.touch.active:
				_text(c + Vector2(-38 - 7, 8), "" if game.player.touch.pad else str(i + 1), 18, Color(1, 1, 1, 0.6))
		else:
			draw_arc(c, r, 0.0, TAU, 40, Color(1, 1, 1, 0.14), 2.0, true)
	# money, and what is in the bag
	_text(Vector2(w - 330, 62), "$%d" % roundi(_shown_money), 44, Color.WHITE, HORIZONTAL_ALIGNMENT_RIGHT, 300, MARKER)
	_text(Vector2(w - 330, 88), "$%d by sunrise" % game.target, 23, Color(0.80, 0.76, 0.90), HORIZONTAL_ALIGNMENT_RIGHT, 300)
	if t.bag:
		_text(Vector2(w - 330, 116), "$%d in the bag. Dre's garage!" % t.worth(), 25, GOLD, HORIZONTAL_ALIGNMENT_RIGHT, 300)
	# heat: how many eyes are open
	if game.heat > 0:
		var x := w * 0.5 - 62.0
		for i in 3:
			_eye(Vector2(x + i * 62, 44), i < game.heat)
		var cooling := clampf(game.cool / game.cool_for(), 0.0, 1.0)
		draw_rect(Rect2(w * 0.5 - 92, 68, 184, 5), Color(0, 0, 0, 0.5))
		draw_rect(Rect2(w * 0.5 - 92, 68, 184 * (1.0 - cooling), 5), RED.lerp(CYAN, cooling))
		var hidden := not game.is_hot(t.look())
		_text(Vector2(w * 0.5 - 150, 101), "Blending in" if game.player.blended() else "They don't know this face" if hidden else "Stay out of sight" if game.cool > 1.0 else "They see you!", 25, CYAN if hidden or game.player.blended() else Color.WHITE if game.cool > 1.0 else RED, HORIZONTAL_ALIGNMENT_CENTER, 300)
	_people()
	_prompt(t)
	for i in _notes.size():
		var n: Array = _notes[i]
		var a := smoothstep(2.6, 2.2, n[2])
		var at := Vector2(w * 0.5, 152.0 + i * 78.0)
		_painted(at, n[0], 38 if i == 0 else 26, Color(n[1], a), -0.045, 1.0 + 0.8 * (1.0 - _slap(n[2])), Color(0.09, 0.05, 0.13, a) if n[1] == GOLD else Color(1, 1, 1, a))
		if n[3] and i == 0:
			_text(at + Vector2(-200, 50), n[3], 25, Color(1, 1, 1, a * smoothstep(0.12, 0.3, n[2])), HORIZONTAL_ALIGNMENT_CENTER, 400)
	_draw_card(w)
	_draw_kai(w)
	if _dark > 0.0:
		var k := smoothstep(0.0, 0.7, _dark) * smoothstep(3.4, 2.7, _dark)
		draw_rect(Rect2(Vector2.ZERO, size), Color(0.03, 0.01, 0.05, k))
		var big := 1.0 + 0.6 * (1.0 - _slap(3.2 - _dark, 0.3))
		draw_set_transform(Vector2(w * 0.5, size.y * 0.44), -0.05, Vector2(big, big))
		draw_texture_rect(WIDE, Rect2(-330, -86, 720, 168), false, Color(RED, k))
		draw_string(MARKER, Vector2(-330, 40), "CAUGHT", HORIZONTAL_ALIGNMENT_CENTER, 640, 112, Color(1, 1, 1, k))
		draw_set_transform(Vector2.ZERO)
		_text(Vector2(0, size.y * 0.44 + 134), "They kept the bag.  -$%d" % _lost if _lost else "Nothing on you. Lucky.", 34, Color(1, 1, 1, k), HORIZONTAL_ALIGNMENT_CENTER, w)


## Kai in his ear: his face, his name in paint, the words arriving as he says them.
func _draw_kai(w: float) -> void:
	_line.visible = _kai_in > 0.6 and _dark <= 0.0
	if _kai_in <= 0.0:
		return
	var up := (1.0 - _slap(_kai_in, 1.0)) * 210.0
	var talking := _kai_voice.playing
	var at := Vector2((w - 130.0) * 0.5 - 296.0, size.y - 128.0 + up)
	var lean := sin(_clock * 17.0) * 0.012 if talking else 0.0
	draw_set_transform(at + Vector2(62, 52), -0.42)                      # a swipe of his colour behind him, then the slab, then Kai
	draw_texture_rect(WIDE, Rect2(-92, -66, 250, 112), false, Color(0.10, 0.62, 0.58))
	draw_set_transform(Vector2.ZERO)
	draw_texture_rect(PANEL, Rect2(at + Vector2(52, -4), Vector2(552, 121)), false)
	_line.position = at + Vector2(146, 28)
	draw_set_transform(at + Vector2(66, 114), lean, Vector2(1.0, 1.0 - lean))
	draw_texture_rect(_kai_faces[_kai_mood], Rect2(-68, -183, 136, 183), false)
	draw_set_transform(Vector2.ZERO)
	_painted(at + Vector2(184, 6), "Kai", 25, Color(0.10, 0.62, 0.58))
	for i in 16:                                                         # his voice on the line
		var loud := absf(sin(_clock * (9.0 + i * 1.7) + i * 2.1)) * (14.0 if talking else 2.5) * (0.4 + 0.6 * sin((i + 0.5) / 16.0 * PI))
		draw_line(at + Vector2(476 + i * 6, 14 - loud * 0.5), at + Vector2(476 + i * 6, 16 + loud * 0.5), Color(0.28, 0.94, 0.85, 0.9), 3.0)


## Black bars, the party, and on the cut the name of the film.
func _draw_opening(w: float, t: float) -> void:
	var bar := 84.0 * smoothstep(4.8, 4.3, t)
	draw_rect(Rect2(0, 0, w, bar), Color.BLACK)
	draw_rect(Rect2(0, size.y - bar, w, bar + 1.0), Color.BLACK)
	draw_rect(Rect2(Vector2.ZERO, size), Color(0, 0, 0, smoothstep(0.5, 0.0, t)))
	if t < 2.3:
		_text(Vector2(0, size.y - 34), "Westbrook. Friday, 11:48 PM. Somebody else's roof.", 30, Color(1, 1, 1, smoothstep(0.4, 0.8, t)), HORIZONTAL_ALIGNMENT_CENTER, w)
		return
	var there := smoothstep(4.8, 4.4, t)
	var big := 1.0 + 0.7 * (1.0 - _slap(t - 2.3, 0.28)) + (t - 2.3) * 0.014
	draw_set_transform(Vector2(w * 0.5, size.y * 0.42), -0.045, Vector2(big, big))
	draw_texture_rect(WIDE, Rect2(-400, -92, 860, 180), false, Color(0.50, 0.24, 0.92, there))
	draw_string(MARKER, Vector2(-400, 42), "COPYCAT", HORIZONTAL_ALIGNMENT_CENTER, 790, 122, Color(1, 1, 1, there))
	draw_set_transform(Vector2.ZERO)
	_text(Vector2(0, size.y - 34), "Everybody has a face. Only one is yours.", 32, Color(1, 1, 1, there * smoothstep(2.7, 3.0, t)), HORIZONTAL_ALIGNMENT_CENTER, w)


func _draw_card(w: float) -> void:
	if _card.is_empty() or _card_t > _card.secs:
		return
	var a := smoothstep(_card.secs, _card.secs - 0.25, _card_t)
	var slide := (1.0 - _slap(_card_t, 0.26)) * 700.0
	var mine: bool = _card.face == "miles_body"
	var c := Vector2(w - 330.0 + slide, 262.0)
	draw_set_transform(c, -0.05)
	draw_texture_rect(WIDE, Rect2(-285, -92, 645, 178), false, Color(Color(0.50, 0.24, 0.92) if mine else Color(0.10, 0.60, 0.72), a))
	var px := 78
	while MARKER.get_string_size(_card.name, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x > 370.0:
		px -= 4
	draw_string_outline(MARKER, Vector2(-86, 44), _card.name, HORIZONTAL_ALIGNMENT_LEFT, -1, px, 12, Color(0.05, 0.02, 0.09, a))
	draw_string(MARKER, Vector2(-86, 44), _card.name, HORIZONTAL_ALIGNMENT_LEFT, -1, px, Color(1, 1, 1, a))
	draw_string(HAND, Vector2(-82, -38), _card.over, HORIZONTAL_ALIGNMENT_LEFT, -1, 32, Color(1, 1, 1, a))
	var grow := 1.0 + 0.7 * (1.0 - _slap(_card_t - 0.08, 0.24))
	draw_set_transform(c + Vector2(-172, 10), 0.06, Vector2(grow, grow))
	draw_circle(Vector2.ZERO, 84.0, Color(1, 1, 1, a))
	draw_texture_rect(_faces[_card.face], Rect2(-78, -78, 156, 156), false, Color(1, 1, 1, a))
	draw_set_transform(Vector2.ZERO)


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
		if q.alert > 0.04 or q.cop and q.mood != Person.CALM:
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
			_bubble(q, at, far)


## What somebody on the street says: quiet on plain paper, shouted on yellow in marker.
func _bubble(q: Person, at: Vector2, far: float) -> void:
	var loud := q.says.ends_with("!")
	var font: Font = MARKER if loud else HAND
	var px := int(clampf(34.0 - far * 0.6, 20.0, 31.0) * (0.86 if loud else 1.0))
	var box := Vector2(_wide(q.says, px, font) + 46.0, px + 34.0)
	var c := at - Vector2(0, (76 if q.alert > 0.04 or q.cop and q.mood != Person.CALM else 34) + box.y * 0.5)
	c.x = clampf(c.x, 215.0 + box.x * 0.5, maxf(size.x - box.x * 0.5 - 20.0, 215.0 + box.x * 0.5))
	c.y = clampf(c.y, 210.0, size.y - 230.0)
	var tilt := (0.035 if q.get_index() % 2 else -0.035) + (sin(_clock * 46.0) * 0.012 if loud and q.said < 0.5 else 0.0)
	var grow := maxf(_slap(q.said), 0.05)
	var tip := (at - c).limit_length(box.y * 0.5 + 22.0)
	draw_set_transform(c, tilt, Vector2(grow, grow))
	draw_colored_polygon(PackedVector2Array([Vector2(clampf(tip.x, -box.x * 0.3, box.x * 0.3) - 11, box.y * 0.5 - 12), Vector2(clampf(tip.x, -box.x * 0.3, box.x * 0.3) + 11, box.y * 0.5 - 12), Vector2(clampf(tip.x, -box.x * 0.4, box.x * 0.4), box.y * 0.5 + 15)]), Color(0.93, 0.60, 0.16) if loud else Color(0.56, 0.41, 0.89))
	draw_style_box(_papers.shout if loud else _papers.talk, Rect2(-box * 0.5, box))
	draw_string(font, Vector2(-box.x * 0.5 + 23.0, px * 0.34), q.says, HORIZONTAL_ALIGNMENT_LEFT, -1, px, Color(0.10, 0.06, 0.15) if loud else Color.WHITE)
	draw_set_transform(Vector2.ZERO)


func _prompt(t: Thief) -> void:
	var touch := game.player.touch
	var line := ""
	if t.target:
		var at := _on_screen(t.target.node.global_position + Vector3(0, 1.35 if t.target.kind != "pocket" else 1.15, 0))
		if at != Vector2.INF:
			line = t.target.name + ("   $%d" % t.target.worth if t.target.worth else "")
			_tag(at, "" if touch.active else "X" if touch.pad else "E", (t.target.verb as String).to_lower().capitalize().replace("In", "in") + " " + line if not touch.active else line, GOLD, t.hold)
	if t.touching and not touch.active:
		var at := _on_screen(t.touching.global_position + Vector3(0, 1.55, 0))
		if at != Vector2.INF:
			_tag(at, "Y" if touch.pad else "F", "Copy " + t.touching.face_name, CYAN, 0.0)


func _tag(at: Vector2, key: String, line: String, tone: Color, full: float) -> void:
	var wide := _wide(line, 26) + (36 if key else 0) + 44
	var r := Rect2(clampf(at.x - wide * 0.5, 215, size.x - wide - 20), clampf(at.y - 24, 130, size.y - 190), wide, 50)
	draw_style_box(_papers.tag, r)
	if full > 0.0:
		draw_rect(Rect2(r.position + Vector2(9, 10), Vector2((r.size.x - 18) * full, 30)), Color(tone, 0.55))
	if key:
		_plate(Rect2(r.position + Vector2(17, 11), Vector2(28, 28)), tone)
		draw_string(MARKER, r.position + Vector2(17, 33), key, HORIZONTAL_ALIGNMENT_CENTER, 28, 21, Color(0.08, 0.05, 0.12))
	draw_string(HAND, r.position + Vector2(22 + (34 if key else 0), 34), line, HORIZONTAL_ALIGNMENT_LEFT, -1, 26, Color.WHITE)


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
