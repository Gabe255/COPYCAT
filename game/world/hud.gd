class_name Hud extends Control
## Everything on the glass: map, money, heat, faces, who is noticing him, and what people say. Stays out of the way until it matters.

const HAND := preload("res://assets/fonts/PatrickHand-Regular.ttf")
const MARKER := preload("res://assets/fonts/PermanentMarker-Regular.ttf")
const FONT := preload("res://assets/fonts/BebasNeue-Regular.ttf")
const BRUSH := preload("res://assets/ui/brush.png")
const WIDE := preload("res://assets/ui/wide.png")
const PANEL := preload("res://assets/ui/panel.png")
enum { CALM, SMIRK, LAUGH, THINK, SHOCK, FOCUS }          # everybody's faces, in this order
## who is on the line: their name, their colour, how many faces
const CREW := {"kai": ["Kai", Color(0.10, 0.62, 0.58), 6], "jade": ["Jade", Color(0.80, 0.14, 0.17), 6], "dre": ["Dre", Color(0.88, 0.42, 0.08), 6], "lex": ["Lex", Color(0.55, 0.32, 0.88), 6],
	"elena": ["Det. Cruz", Color(0.52, 0.12, 0.23), 6], "miles": ["Miles", Color(0.44, 0.20, 0.78), 6], "guest": ["???", Color(0.55, 0.58, 0.68), 1], "vincent": ["Vincent", Color(0.52, 0.46, 0.80), 1], "rex": ["Rex Valentine", Color(0.06, 0.46, 0.46), 1], "margot": ["Margot", Color(0.80, 0.42, 0.06), 1]}
const INK := Color(0.07, 0.05, 0.10, 0.72)
const VIOLET := Color(0.66, 0.40, 1.0)
const CYAN := Color(0.22, 0.88, 1.0)
const GOLD := Color(1.0, 0.76, 0.30)
const RED := Color(1.0, 0.27, 0.30)
var MAP := Rect2(22, 22, 208, 188)       # up here for thumbs, down in the corner for everybody else
const PER_M := 2.3
const PAUSE := Vector2(262, 48)
const PHONE := Vector2(324, 48)
static var plan := {}      # the town from above

var game: Game
var _map := Control.new()
var black := 0.0                  # the picture, faded out
var caption := ""
var logo := false
var _logo_t := 0.0
var _name: Array = []
var _split := ColorRect.new()
var _faces := {}
var _guns := {}
var now := ""                      # the line they are on
var _said_at := {}                 # when each line was last heard, so nobody repeats themselves
var _secs := 0.0                   # how much of this one has been said
var _lips := {}                    # how wide the mouth is, thirty times a second (art/lips.py)
static var _acted := RegEx.create_from_string("\\[\\w+( \\w+)?\\] ?")
var _talk_for := 0.0
var _who := "kai"
var _tale := false                # the line on now belongs to the story: nothing interrupts it
var goal := ""                    # what he is meant to be doing, and where
var mark := Vector3.INF
var tone_of_mark := VIOLET
var _title: Array = []
var skip := false                  # he has heard enough of this line
var skip_all := false              # and of this whole scene
var _holding := {}                 # what is being held down to skip it: fingers, keys, buttons
var _held_for := 0.0
var tip := Vector3.INF             # something a stranger told him about
var _route := PackedVector3Array() # the way there on foot, for the map
var _route_in := 0.0
var _wide_map := 1.0
var _flash := 0.0
var _credits := -1.0
var flight := -1.0                 # seconds into a plane ride
var bound := "miami"               # and where to
var _snaps: Array = []             # photographs still drying: picture, words, seconds
var _voice := AudioStreamPlayer.new()
var _line := RichTextLabel.new()
var _papers := {}
var _voices := {}
var _card := {}                   # who he just became
var _card_t := 0.0
var _slow := 0.0
var _clock := 0.0
var _queue: Array = []
var _notes: Array = []
var _dark := 0.0
var veil := 0.0                    # through a door
var _lost := 0
var _word := ""
var _ouch := 0.0
var _shown_money := 0.0


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	for q in game.people:
		if not q.crew:                                            # nobody wears a friend's face
			_pic(q.look().get_file())
	for named: String in ["miles_body", "suit_0", "suit_1", "suit_2", "suit_7", "elena_body"]:
		_pic(named)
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
	_lips = JSON.parse_string(FileAccess.get_file_as_string("res://assets/voice/lips.json"))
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
	_line.add_theme_color_override("font_outline_color", Color(0.025, 0.02, 0.04, 0.95))
	_line.add_theme_constant_override("outline_size", 6)
	_line.add_theme_constant_override("line_separation", -5)
	add_child(_line)
	_voice.volume_db = 2.0
	_voice.bus = "Voice"
	add_child(_voice)
	for id: String in Lines.ALL:
		var at := "res://assets/voice/%s_%s.ogg" % [Lines.ALL[id][0], id]
		_voices[id] = load(at) if ResourceLoader.exists(at) else null
	for g: String in Gun.KINDS:
		_guns[g] = load("res://assets/ui/gun_%s.png" % g)
	var small := (_papers.night as StyleBoxTexture).duplicate() as StyleBoxTexture
	small.set_texture_margin_all(17)
	_papers.tag = small


func _pic(named: String) -> Texture2D:
	if not _faces.has(named):
		_faces[named] = load("res://assets/faces/%s.png" % named)
	return _faces[named]


func talk(id: String, story := false) -> void:
	if not story and (_said_at.has(id) and _clock - _said_at[id] < 240.0 or _queue.any(func(q: Array) -> bool: return q[0] == id)):
		return
	var urgent: bool = Lines.ALL[id][2] == SHOCK and not story
	if urgent and not (_talk_for > 0.0 and _tale):                       # trouble talks over chatter
		_queue = _queue.filter(func(q: Array) -> bool: return q[1])
		_start(id, story)
		return
	if not story:
		_queue = _queue.filter(func(q: Array) -> bool: return q[1])
	_queue.append([id, story])


## After whatever is already waiting, even if he heard it a moment ago.
func queue(id: String) -> void:
	_queue.append([id, false])


## Seconds until this line is over.
func left() -> float:
	return _talk_for


const SKIP := 1.1                 # seconds the skip button has to be held

## Hold the skip button (or its key) to skip a scene. Only a press made while the scene is on counts:
## a thumb still down from running, a stray tap or a release that got lost never does.
func _input(e: InputEvent) -> void:
	if e is InputEventScreenTouch:
		_hold_down("finger%d" % e.index, e.pressed and not e.canceled, skip_at().grow(16.0).has_point(e.position))
	elif e is InputEventMouseButton and e.device != InputEvent.DEVICE_ID_EMULATION:
		_hold_down("mouse%d" % e.button_index, e.pressed, skip_at().grow(6.0).has_point(e.position))
	elif e is InputEventKey and not e.echo:
		_hold_down("key%d" % (e.physical_keycode if e.physical_keycode else e.keycode), e.pressed, e.is_action("jump") or e.is_action("ui_accept"))
	elif e is InputEventJoypadButton:
		_hold_down("pad%d" % e.button_index, e.pressed, e.is_action("jump") or e.is_action("ui_accept"))


func _hold_down(what: String, on: bool, meant: bool) -> void:
	if on and meant and _can_skip():
		_holding[what] = true
	elif not on:
		_holding.erase(what)


func _can_skip() -> bool:
	return game.scene and flight < 0.0 and not skip_all


## A new scene, or the end of one: whatever is being held now was not meant for the next.
func let_go() -> void:
	_holding.clear()
	_held_for = 0.0


func _notification(what: int) -> void:
	if what in [NOTIFICATION_APPLICATION_FOCUS_OUT, NOTIFICATION_WM_WINDOW_FOCUS_OUT, NOTIFICATION_APPLICATION_PAUSED]:
		let_go()                                      # the release will never arrive


func _skipping(dt: float) -> void:
	if not game.scene:
		skip_all = false
	if not _can_skip() or _holding.is_empty():
		_held_for = 0.0
		return
	_held_for += dt
	if _held_for > SKIP:
		let_go()
		skip_all = true
		hush()
		_queue.clear()


func skip_at() -> Rect2:
	return Rect2(size.x - 236.0, 7.0, 216.0, 50.0)


func _draw_skip() -> void:
	if skip_all:
		return
	var r := skip_at()
	var t := game.player.touch
	_plate(r, Color(1, 1, 1, 0.12 if _held_for == 0.0 else 0.22))
	if _held_for > 0.0:
		_plate(Rect2(r.position, Vector2(maxf(r.size.x * minf(_held_for / SKIP, 1.0), 18.0), r.size.y)), Color(GOLD, 0.75))
	_text(r.position + Vector2(0, 34), "Hold to skip" if t.active else "Hold %s to skip" % Player.called("jump", t.pad), 25, Color.WHITE, HORIZONTAL_ALIGNMENT_CENTER, r.size.x)


func hush() -> void:
	skip = false
	_talk_for = 0.0
	_voice.stop()
	if is_instance_valid(Avatar.speaker):
		Avatar.speaker.chat = 0.0


## White, then the picture again.
func flash(much: float) -> void:
	_flash = much


## The names at the end.
func roll() -> void:
	_credits = 0.0
	skip = false
	while _credits < 19.0 and not skip and not skip_all:
		await get_tree().process_frame
	_credits = -1.0
	skip = false


func quiet() -> bool:
	return _talk_for <= 0.0 and _queue.is_empty()


## Give the line to the body that is saying it, if that one is standing here and not just on the radio.
func _mouth(secs: float) -> void:
	var cam := get_viewport().get_camera_3d()
	for a: Avatar in get_tree().get_nodes_in_group("avatars"):
		if a.is_visible_in_tree() and (a.get_parent() is Player if _who == "miles" else a.get_parent() is not Player and _who == ("margot" if a.who + a.skin == "people/blazer_4" else a.who.get_file())) and a.global_position.distance_to(cam.global_position) < 14.0:
			if Avatar.speaker != a:
				Avatar.spoke = Avatar.speaker if is_instance_valid(Avatar.speaker) else null
			Avatar.speaker = a
			a.chat = secs
			a.mood = Lines.ALL[now][2]
			a.feels = secs + 0.9
		elif _tale and a.is_visible_in_tree() and a.act == Avatar.STAND and a.global_position.distance_to(cam.global_position) < 9.0 and Lines.ALL[now][2] in [LAUGH, SHOCK]:
			a.mood = SMIRK if Lines.ALL[now][2] == LAUGH else SHOCK          # whoever is listening feels it too
			a.feels = secs + 0.4


func _start(id: String, story: bool) -> void:
	now = id
	_said_at[id] = _clock
	_secs = 0.0
	_who = Lines.ALL[id][0]
	_tale = story
	var line := _acted.sub(Lines.ALL[id][1], "", true)
	var secs := line.length() / 15.0
	_voice.stop()
	if _voices[id]:
		secs = _voices[id].get_length()
		_voice.stream = _voices[id]
		_voice.play()
	_talk_for = secs + (0.45 if story else 1.1)
	_mouth(secs)
	var bits := line.split("*")
	_line.text = "[center]" + ("[color=#%s]%s:[/color] " % [(CREW[_who][1] as Color).lightened(0.5).to_html(false), CREW[_who][0]] if Save.prefs.names else "")
	for i in bits.size():
		_line.text += "[color=#%s]%s[/color]" % [(CREW[_who][1] as Color).lightened(0.35).to_html(false), bits[i]] if i % 2 else bits[i]
	_line.text += "[/center]"
	_line.add_theme_font_size_override("normal_font_size", roundi(27.0 * Save.prefs.text))


## The name of the job, painted across the screen.
func title(name: String, under: String, tone := Color(0.50, 0.24, 0.92)) -> void:
	_title = [name, under, 0.0, tone]


func note(line: String, kind: String, under: String) -> void:
	_notes.push_front([line, {"gold": GOLD, "face": Color(0.10, 0.66, 0.62), "low": VIOLET}.get(kind, VIOLET), 0.0, under])
	_notes.resize(mini(_notes.size(), 2))


## The moment he turns into somebody: their name painted across the screen, and time holds its breath the first time.
func became(f: Dictionary, first: bool) -> void:
	_card = {"face": (f.look as String).get_file(), "name": f.name, "over": "you're now" if f.look != "miles/miles_body" else "back to being", "secs": 1.9 if first else 1.1, "first": first}
	_card_t = 0.0
	_slow = 0.55 if first else 0.0


func busted(lost: int, word: String) -> void:
	_dark = 3.4
	_lost = lost
	_word = word


func _process(dt: float) -> void:
	dt /= Engine.time_scale                      # the screen keeps its own time
	_clock += dt
	_flash = move_toward(_flash, 0.0, dt * 1.4)
	if _credits >= 0.0:
		_credits += dt
	if flight >= 0.0:
		flight += dt
	for n: Array in _snaps:
		n[2] += dt
	_snaps = _snaps.filter(func(n: Array) -> bool: return n[2] < 4.2)
	_skipping(dt)
	_find_way(dt)
	_slow = maxf(_slow - dt, 0.0)
	Engine.time_scale = 0.2 if game.player.gun.wheel else 0.35 if _slow > 0.0 else 1.0
	_talk_for = maxf(_talk_for - dt, 0.0)
	if _talk_for <= 0.0 and not game.title and _queue:
		var next: Array = _queue.pop_front()
		_start(next[0], next[1])
	_secs += dt
	var shape: String = _lips.get("%s_%s" % [_who, now], "") if _talk_for > 0.0 else ""
	Avatar.loud = int(shape[mini(int(_secs * 30.0), shape.length() - 1)]) / 9.0 if shape else -1.0
	Sound.duck(_talk_for > 0.45 and _voices.get(now) != null, dt)
	_card_t += dt
	_logo_t += dt
	if _name:
		_name[3] += dt
		if _name[3] > 3.6:
			_name = []
	if _title:
		_title[2] += dt
		if _title[2] > 3.4:
			_title = []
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
	if game.ask():
		touch.labels.act = game.ask()
	touch.labels.fire = "SMASH" if game.doors.now is Gems and game.doors.now.near_glass >= 0 else "PUNCH" if game.player.gun.now == "" and not game.player.gun.aiming else "FIRE"
	touch.labels.aim = "" if game.player.gun.spare.is_empty() else "AIM"
	touch.labels.jump = game.player.ahead if game.player.ahead else "JUMP"
	touch.labels.sneak = "SLIDE" if game.player._run_on and not game.player.gun.aiming else "SNEAK"
	touch.other = t.now > 0
	touch.labels.throw = "SMOKE" if game.shadows.can_puff() else "COIN" if game.shadows.can_toss() else ""
	touch.whose = _pic(t.touching.look().get_file()) if t.touching else null
	touch.visible = game.film <= 0.0 and not game.title and not game.scene
	_map.visible = touch.visible
	touch.lit = {"sneak": game.player.sneaking, "aim": game.player.gun.aiming}
	touch.driving = game.player.car != null
	MAP.position.y = 22.0 if touch.active else size.y - MAP.size.y - 62.0
	_map.position = MAP.position
	touch.spots = {"swap": [_plate_at(), 40.0], "pause": [PAUSE, 26.0], "phone": [PHONE, 26.0], "map": [MAP.get_center(), 80.0]}
	touch.progress = t.hold
	touch.faces.clear()
	for i in t.faces.size():
		touch.faces.append(_face_at(i))
	if Engine.get_process_frames() % 2 == 0:                             # the little map keeps up fine at half the pace
		_map.queue_redraw()
	queue_redraw()


func _face_at(i: int) -> Vector2:
	return Vector2(54, (300 if game.player.touch.active else 62) + 66 * i)


func _plate_at() -> Vector2:
	return Vector2(size.x - 82.0, 176.0)


func _text(at: Vector2, line: String, px: int, tone := Color.WHITE, align := HORIZONTAL_ALIGNMENT_LEFT, wide := -1.0, font: Font = HAND) -> void:
	draw_string_outline(font, at, line, align, wide, px, 9, Color(0.04, 0.02, 0.07, minf(1.0, 1.3 * tone.a)))
	draw_string(font, at, line, align, wide, px, tone)


func _text_on(on: CanvasItem, at: Vector2, line: String, px: int, tone := Color.WHITE, font: Font = HAND, wide := -1.0) -> void:
	var align := HORIZONTAL_ALIGNMENT_CENTER if wide > 0.0 else HORIZONTAL_ALIGNMENT_LEFT
	on.draw_string_outline(font, at, line, align, wide, px, 9, Color(0.04, 0.02, 0.07, minf(1.0, 1.3 * tone.a)))
	on.draw_string(font, at, line, align, wide, px, tone)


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
	if game.title:
		_line.visible = false
		return
	if flight >= 0.0:
		_line.visible = false
		_draw_flight(w)
		return
	if game.scene:                                                       # like a film: nothing on the glass but the words
		draw_rect(Rect2(0, 0, w, 64), Color.BLACK)
		draw_rect(Rect2(0, size.y - 64, w, 65), Color.BLACK)
		if _credits >= 0.0:
			_draw_credits(w)
		_draw_logo(w)
		if _name:
			_draw_name()
		_draw_title(w)
		_draw_talk(w)
		_draw_skip()
		if _flash > 0.0:
			draw_rect(Rect2(Vector2.ZERO, size), Color(1, 1, 1, _flash))
		return
	if game.film > 0.0:
		draw_rect(Rect2(Vector2.ZERO, size), Color.BLACK)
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
	_draw_health()
	_draw_gun(w)
	if not game.player.touch.pad:
		_plate(Rect2(PAUSE - Vector2(20, 20), Vector2(40, 40)))
		draw_rect(Rect2(PAUSE + Vector2(-9, -9), Vector2(6, 18)), Color(1, 1, 1, 0.85))
		draw_rect(Rect2(PAUSE + Vector2(3, -9), Vector2(6, 18)), Color(1, 1, 1, 0.85))
	if game.player.touch.active:
		_plate(Rect2(PHONE - Vector2(23, 23), Vector2(46, 46)))
		draw_rect(Rect2(PHONE - Vector2(10, 16), Vector2(20, 32)), Color.WHITE, false, 2.5)
		draw_line(PHONE + Vector2(-5, 10), PHONE + Vector2(5, 10), Color.WHITE, 2.0, true)
		_text(PHONE + Vector2(-32, 39), "PHONE", 16, Color.WHITE, HORIZONTAL_ALIGNMENT_CENTER, 64)
	# faces: his own and the ones he has copied, with what is left in him around the one he wears
	for i in Thief.SLOTS:
		var c := _face_at(i)
		var on := i == t.now
		var r := 31.0 if on else 25.0
		draw_circle(c, r, INK)
		if i < t.faces.size():
			var f: Dictionary = t.faces[i]
			var key: String = (f.look as String).get_file()
			draw_texture_rect(_pic(key), Rect2(c - Vector2(r, r), Vector2(r, r) * 2.0), false, Color.WHITE if on else Color(0.72, 0.70, 0.80))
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
	if t.bag:
		_text(Vector2(w - 330, 118), "$%d in the bag" % t.worth(), 25, GOLD, HORIZONTAL_ALIGNMENT_RIGHT, 300)
	_text(Vector2(w - 330, 88), Day.clock(game.life.absolute_minute) + ("  rain" if game.life.weather == "rain" else ""), 21, Color(1, 1, 1, 0.72), HORIZONTAL_ALIGNMENT_RIGHT, 300)
	if goal:
		if game.heat > 0:
			_text(Vector2(w * 0.5 - 330, 136), goal, 26, Color.WHITE, HORIZONTAL_ALIGNMENT_CENTER, 660)
		else:
			_text(Vector2(190.0 if game.player.touch.pad else PHONE.x + 44.0, 56), goal, 28, Color.WHITE, HORIZONTAL_ALIGNMENT_LEFT, w - 700.0)
	# heat: how many eyes are open
	if game.heat > 0:
		for i in 5:
			_star(Vector2(w * 0.5 + (i - 2) * 46, 40), 21.0, i < game.heat, not game.searched() or not game.known())
		var cooling := clampf(game.cool / game.cool_for(), 0.0, 1.0)
		draw_rect(Rect2(w * 0.5 - 92, 68, 184, 5), Color(0, 0, 0, 0.5))
		draw_rect(Rect2(w * 0.5 - 92, 68, 184 * (1.0 - cooling), 5), RED.lerp(CYAN, cooling))
		var hidden := not game.known()
		_text(Vector2(w * 0.5 - 150, 101), "Blending in" if game.player.blended() else ("They don't know this car" if game.player.car else "They don't know this face") if hidden else ("Stay out of sight" if game.searched() else "Outside the search. Keep going") if game.cool > 1.0 else "They know this car!" if game.player.car else "They see you!", 25, CYAN if hidden or game.player.blended() else Color.WHITE if game.cool > 1.0 else RED, HORIZONTAL_ALIGNMENT_CENTER, 300)
	_echoes()
	_signs()
	_people()
	_draw_mark()
	_draw_place(w)
	_prompt(t)
	for i in _notes.size():
		var n: Array = _notes[i]
		var a := smoothstep(2.6, 2.2, n[2])
		var at := Vector2(w * 0.5, (190.0 if goal and game.heat > 0 else 152.0) + i * 78.0)
		_painted(at, n[0], 38 if i == 0 else 26, Color(n[1], a), -0.045, 1.0 + 0.8 * (1.0 - _slap(n[2])), Color(0.09, 0.05, 0.13, a) if n[1] == GOLD else Color(1, 1, 1, a))
		if n[3] and i == 0:
			_text(at + Vector2(-200, 50), n[3], 25, Color(1, 1, 1, a * smoothstep(0.12, 0.3, n[2])), HORIZONTAL_ALIGNMENT_CENTER, 400)
	if game.doors.now:
		_draw_inside(game.doors.now, w)
	_draw_street(w)
	if game.picks.pins:
		_draw_picks(game.picks, Vector2(w * 0.5, size.y * 0.44))
	if t.held:
		_draw_struggle(t, w)
	if game.player.gun.wheel:
		_draw_wheel()
	_draw_card(w)
	_draw_title(w)
	_draw_snaps(w)
	_draw_talk(w)
	if _flash > 0.0:
		draw_rect(Rect2(Vector2.ZERO, size), Color(1, 1, 1, _flash))
	if veil > 0.0:
		draw_rect(Rect2(Vector2.ZERO, size), Color(0.02, 0.01, 0.04, veil))
	if _dark > 0.0:
		var k := smoothstep(0.0, 0.7, _dark) * smoothstep(3.4, 2.7, _dark)
		draw_rect(Rect2(Vector2.ZERO, size), Color(0.03, 0.01, 0.05, k))
		var big := 1.0 + 0.6 * (1.0 - _slap(3.2 - _dark, 0.3))
		draw_set_transform(Vector2(w * 0.5, size.y * 0.44), -0.05, Vector2(big, big))
		draw_texture_rect(WIDE, Rect2(-330, -86, 720, 168), false, Color(RED, k))
		draw_string(MARKER, Vector2(-330, 40), _word, HORIZONTAL_ALIGNMENT_CENTER, 640, 112, Color(1, 1, 1, k))
		draw_set_transform(Vector2.ZERO)
		_text(Vector2(0, size.y * 0.44 + 134), ("They kept the bag.  -$%d" % _lost if _lost else "Nothing on you. Lucky.") if _word == "CAUGHT" else ("Dre carried you home. The bag did not make it.  -$%d" % _lost if _lost else "Dre carried you home. Your head hurts."), 34, Color(1, 1, 1, k), HORIZONTAL_ALIGNMENT_CENTER, w)


## An officer has him by the collar.
func _draw_struggle(t: Thief, w: float) -> void:
	var c := Vector2(w * 0.5, size.y * 0.40)
	_painted(c, "BREAK FREE!", 58, RED, -0.05, 1.0 + 0.10 * sin(_clock * 26.0))
	draw_rect(Rect2(c + Vector2(-164, 52), Vector2(328, 24)), INK)
	draw_rect(Rect2(c + Vector2(-160, 56), Vector2(320 * clampf(t.loose, 0.0, 1.0), 16)), RED.lerp(Color(0.40, 0.95, 0.60), t.loose))
	_text(c + Vector2(-200, 108), "tap, tap, tap!" if game.player.touch.active else "mash %s" % Player.called("act", game.player.touch.pad), 30, Color.WHITE, HORIZONTAL_ALIGNMENT_CENTER, 400)


## The way to wherever he is going, on foot, for the map. Looked up twice a second.
func _find_way(dt: float) -> void:
	_route_in -= dt
	if _route_in > 0.0:
		return
	_route_in = 0.5
	var me := game.player.global_position
	if tip != Vector3.INF and me.distance_to(tip) < 5.0:
		tip = Vector3.INF
	var to := mark if mark != Vector3.INF else tip
	_route = PackedVector3Array() if to == Vector3.INF or game.doors.now or me.distance_to(to) < 6.0 else NavigationServer3D.map_get_path(game.get_world_3d().navigation_map, me, to, true)


## A job indoors: the bag on the counter, the clerk's nerve, the clock, and the inside of a safe.
func _draw_inside(r: Inside, w: float) -> void:
	var c := Vector2(w * 0.5, 0)
	if r.coming > 0.0:
		var hurry := r.coming < 10.0 and fmod(r.coming, 0.5) < 0.25
		_plate(Rect2(w - 230, 112, 206, 74), Color(0.30, 0.03, 0.07, 0.86) if hurry else INK)
		_text(Vector2(w - 230, 140), "POLICE IN", 22, Color(1, 0.75, 0.75), HORIZONTAL_ALIGNMENT_CENTER, 206)
		_text(Vector2(w - 230, 178), "0:%02d" % ceili(r.coming), 42, RED, HORIZONTAL_ALIGNMENT_CENTER, 206, FONT)
	if r is Flat and not r.rung:
		var at := Vector2(c.x - 130, 30)
		_plate(Rect2(at - Vector2(16, 8), Vector2(292, 64)))
		_text(at + Vector2(0, 20), "They're up. HIDE." if r.up else "Zzz" + ".".repeat(int(_clock * 1.6) % 4), 26, RED if r.up else Color.WHITE)
		if not r.up:
			_text(at + Vector2(0, 20), "Careful..." if r.stir > 0.55 else "", 24, RED, HORIZONTAL_ALIGNMENT_RIGHT, 260)
		for i in 26:                                                  # how light they are sleeping
			var on: bool = r.up or r.stir * 26.0 > i
			var tall := 6.0 + (absf(sin(i * 1.7 + _clock * 6.0)) * 11.0 if on else 0.0)
			draw_rect(Rect2(at.x + i * 10.0, at.y + 40.0 - tall * 0.5, 6, tall), CYAN.lerp(RED, i / 25.0) if on else Color(1, 1, 1, 0.18))
	if r is Gems and r.near_glass >= 0 and r.reach <= 0.0 and r.fill <= 0.0 and not game.player.touch.active:
		_tag(Vector2(c.x - 70, size.y * 0.80), "RT" if game.player.touch.pad else "", "Smash the glass" if game.player.touch.pad else "Click to smash the glass", RED, 0.0)
	if r.held and r.fill > 0.0 and r.fill < 1.0 and r.clerk.down <= 0.0:
		var on := r.clerk.hands > 0.0
		var wide := 360.0
		var at := Vector2(c.x - wide * 0.5, size.y * 0.70)
		_plate(Rect2(at - Vector2(18, 42), Vector2(wide + 36, 78)))
		_text(at - Vector2(0, 12), "He's filling the bag" if on else "KEEP IT ON HIM!", 26, Color.WHITE if on else RED)
		_text(at - Vector2(0, 12), "$%d" % (int(r.fill * Inside.TILL[r.place[1]] / 5) * 5), 28, GOLD, HORIZONTAL_ALIGNMENT_RIGHT, wide, FONT)
		draw_rect(Rect2(at, Vector2(wide, 12)), Color(1, 1, 1, 0.14))
		draw_rect(Rect2(at, Vector2(wide * r.fill, 12)), GOLD if on else RED)
	if r.reach > 0.0:
		_painted(Vector2(c.x, size.y * 0.36), "HE'S REACHING!", 58, RED, -0.05, 1.0 + 0.12 * sin(_clock * 30.0))
		draw_rect(Rect2(c.x - 130, size.y * 0.36 + 56, 260 * r.reach / 1.5, 8), Color.WHITE)
		if not game.player.touch.active:
			_tag(Vector2(c.x - 48, size.y * 0.36 + 100), Player.called("act", game.player.touch.pad), "Shout", RED, 0.0)
	if r is Hangout and r.dial:
		r.paint(self, w)
	elif not r.dial.is_empty():
		_draw_dial(r.dial, Vector2(c.x, size.y * 0.46))


## A lock, cut open so he can see what his fingers feel.
func _draw_picks(k: Picks, c: Vector2) -> void:
	c += Vector2(randf_range(-7, 7), randf_range(-3, 3)) * k.bad
	var wide := 96.0 * k.pins + 70.0
	var r := Rect2(c - Vector2(wide * 0.5, 120), Vector2(wide, 240))
	_plate(r.grow(16.0), INK)
	draw_rect(r, Color(0.62, 0.47, 0.20).lerp(RED, k.bad * 0.6))
	draw_rect(Rect2(r.position + Vector2(0, 176), Vector2(wide, 40)), Color(0.10, 0.08, 0.10))        # where the key goes
	var tall := 140.0
	for i in k.pins:
		var x := r.position.x + 35.0 + 96.0 * (i + 0.5)
		var top := r.position.y + 14.0
		draw_rect(Rect2(x - 23, top, 46, tall + 24), Color(0.16, 0.13, 0.12))
		var up := k.goal if i == k.done else 0.5
		if i == k.done:
			draw_rect(Rect2(x - 23, top + (1.0 - k.goal - Picks.NEAR) * tall, 46, Picks.NEAR * 2.0 * tall + 24.0), Color(CYAN, 0.55 + 0.25 * sin(_clock * 9.0)))
			up = k.at
		elif i > k.done:
			up = 0.0
		var y := top + (1.0 - up) * tall
		for j in 6:                                                 # its spring
			draw_line(Vector2(x - 14, top + (y - top) * j / 6.0), Vector2(x + 14, top + (y - top) * (j + 0.6) / 6.0), Color(0.75, 0.76, 0.82, 0.7), 2.5, true)
		draw_rect(Rect2(x - 17, y, 34, 24), GOLD if i >= k.done else CYAN)
		if i == k.done:                                             # the pick, under the one he is feeling
			draw_polyline(PackedVector2Array([Vector2(r.position.x - 60, r.position.y + 204), Vector2(x - 26, r.position.y + 200), Vector2(x, y + 28)]), Color(0.86, 0.88, 0.94), 7.0, true)
	_text(Vector2(c.x - 220, r.end.y + 52), "Tap when the pin is in the light" if game.player.touch.active else "%s when the pin is in the light" % Player.called("act", game.player.touch.pad), 26, Color.WHITE, HORIZONTAL_ALIGNMENT_CENTER, 440)


## The shot, and the three cups.
func _draw_street(w: float) -> void:
	var st := game.street
	if st.on == "hoops":
		_plate(Rect2(w * 0.5 - 130, 26, 260, 58))
		for i in 2:
			_text(Vector2(w * 0.5 - 118 + 122 * i, 65), "%s %d" % [["You", st.rival.face_name][i], st.score[i]], 28, [CYAN, GOLD][i], HORIZONTAL_ALIGNMENT_CENTER, 114)
	if st.meter:
		var r := Rect2(w * 0.5 + 130, size.y * 0.5 - 130, 40, 260)
		_plate(r.grow(9.0), INK)
		draw_rect(r, Color(0.16, 0.13, 0.20))
		draw_rect(Rect2(r.position.x, r.end.y - (st.meter.goal + st.meter.near) * r.size.y, r.size.x, st.meter.near * 2.0 * r.size.y), Color(CYAN, 0.6 + 0.25 * sin(_clock * 9.0)))
		var c := Vector2(r.get_center().x, r.end.y - st.meter.at * r.size.y)
		draw_circle(c, 21.0, INK)
		draw_circle(c, 18.0, Color(0.95, 0.46, 0.14))
		draw_arc(c + Vector2(-20, 0), 16.0, -0.9, 0.9, 10, INK, 2.5, true)
		draw_arc(c + Vector2(20, 0), 16.0, PI - 0.9, PI + 0.9, 10, INK, 2.5, true)
		_text(Vector2(w * 0.5 - 220, size.y * 0.5 + 196), "Tap when the ball is in the light" if game.player.touch.active else "%s when the ball is in the light" % Player.called("act", game.player.touch.pad), 26, Color.WHITE, HORIZONTAL_ALIGNMENT_CENTER, 440)
	if st.cups:
		var d: Dictionary = st.cups
		var o := Vector2(w * 0.5, size.y * 0.46)
		_plate(Rect2(o - Vector2(250, 120), Vector2(500, 230)), INK)
		draw_rect(Rect2(o - Vector2(238, -30), Vector2(476, 68)), Color(0.10, 0.36, 0.24))
		var order := [0, 1, 2]
		order.sort_custom(func(a: int, b: int) -> bool: return d.y[a] < d.y[b])
		if d.lift > 0.02:
			draw_circle(o + Vector2((d.x[d.pea] - 1.0) * 150.0, 58), 13.0, Color(0.45, 0.95, 0.40))
		for i: int in order:                                          # the ones at the back first
			var c := o + Vector2((d.x[i] - 1.0) * 150.0, 34.0 + d.y[i] * 26.0 - d.lift * 64.0)
			var k: float = 1.0 + d.y[i] * 0.10
			var hot: bool = d.say == "pick" and d.look == i
			if hot:
				draw_circle(c, 74.0, Color(CYAN, 0.35 + 0.15 * sin(_clock * 12.0)))
			draw_colored_polygon(PackedVector2Array([c + Vector2(-36, -54) * k, c + Vector2(36, -54) * k, c + Vector2(50, 38) * k, c + Vector2(-50, 38) * k]), Color(0.86, 0.20, 0.16) if not hot else Color(1.0, 0.34, 0.26))
			draw_colored_polygon(PackedVector2Array([c + Vector2(-36, -54) * k, c + Vector2(-14, -54) * k, c + Vector2(-20, 38) * k, c + Vector2(-50, 38) * k]), Color(1, 1, 1, 0.16))
			draw_rect(Rect2(c + Vector2(-53, 28) * k, Vector2(106, 12) * k), Color(0.98, 0.80, 0.34))
		var key := "Tap" if game.player.touch.active else Player.called("act", game.player.touch.pad)
		_text(o + Vector2(-240, 148), {"pick": "%s when the light is on the one with the pea" % key, "again": "$%d.  %s: double it.  Walk away: keep it." % [d.pot, key]}.get(d.say, "$%d on the table" % d.pot), 26, GOLD if d.say == "again" else Color.WHITE, HORIZONTAL_ALIGNMENT_CENTER, 480)


## A little round sign: what is there, without having to read it.
static func badge(on: CanvasItem, c: Vector2, r: float, what: String, open := true) -> void:
	var tone: Color = {"corner": Color(0.93, 0.52, 0.18), "gems": Color(0.24, 0.72, 0.95), "bank": Color(0.90, 0.70, 0.22), "arcade": Color(0.93, 0.30, 0.62), "wash": Color(0.30, 0.62, 0.86), "hoop": Color(0.90, 0.42, 0.14), "cups": Color(0.80, 0.22, 0.20), "race": Color(0.30, 0.30, 0.36), "job": Color(0.36, 0.80, 0.45)}.get(what, VIOLET)
	on.draw_circle(c, r + 1.8, INK)
	on.draw_circle(c, r, tone if open else tone.darkened(0.55))
	var k := r / 9.0
	var ink := Color.WHITE if open else Color(1, 1, 1, 0.55)
	var tri := func(a: Vector2, b: Vector2, d: Vector2) -> void: on.draw_colored_polygon(PackedVector2Array([c + a * k, c + b * k, c + d * k]), ink)
	match what:
		"corner":
			on.draw_rect(Rect2(c + Vector2(-4, -1.5) * k, Vector2(8, 6.5) * k), ink)
			on.draw_arc(c + Vector2(0, -1.5) * k, 2.6 * k, PI, TAU, 10, ink, 1.4 * k, true)
		"gems":
			tri.call(Vector2(-5, -1), Vector2(5, -1), Vector2(0, 5.5))
			on.draw_colored_polygon(PackedVector2Array([c + Vector2(-5, -1.8) * k, c + Vector2(-2.8, -4.6) * k, c + Vector2(2.8, -4.6) * k, c + Vector2(5, -1.8) * k]), ink)
		"bank":
			tri.call(Vector2(-5.6, -1.6), Vector2(0, -5.6), Vector2(5.6, -1.6))
			for x: float in [-3.8, 0.0, 3.8]:
				on.draw_rect(Rect2(c + Vector2(x - 0.8, -0.8) * k, Vector2(1.6, 4.0) * k), ink)
			on.draw_rect(Rect2(c + Vector2(-5.2, 3.6) * k, Vector2(10.4, 1.5) * k), ink)
		"arcade":
			on.draw_rect(Rect2(c + Vector2(-4.6, 2.2) * k, Vector2(9.2, 2.8) * k), ink)
			on.draw_line(c + Vector2(0, 2.4) * k, c + Vector2(1.2, -2.4) * k, ink, 1.6 * k)
			on.draw_circle(c + Vector2(1.3, -3.4) * k, 2.2 * k, ink)
		"wash":
			on.draw_arc(c, 4.8 * k, 0.0, TAU, 20, ink, 1.6 * k, true)
			on.draw_arc(c, 2.6 * k, 0.0, PI, 10, ink, 2.0 * k, true)
		"hoop":
			on.draw_arc(c, 5.4 * k, 0.0, TAU, 20, ink, 1.3 * k, true)
			on.draw_line(c - Vector2(0, 5.4) * k, c + Vector2(0, 5.4) * k, ink, 1.2 * k)
			on.draw_line(c - Vector2(5.4, 0) * k, c + Vector2(5.4, 0) * k, ink, 1.2 * k)
		"cups":
			on.draw_colored_polygon(PackedVector2Array([c + Vector2(-2.6, -4.6) * k, c + Vector2(2.6, -4.6) * k, c + Vector2(4.4, 4.4) * k, c + Vector2(-4.4, 4.4) * k]), ink)
		"race":
			for i in 9:
				if i % 2 == 0:
					on.draw_rect(Rect2(c + Vector2(-4.5 + 3.0 * (i % 3), -4.5 + 3.0 * (i / 3)) * k, Vector2(3, 3) * k), ink)
		"job":
			on.draw_string(FONT, c + Vector2(-9, 6.4) * k, "$", HORIZONTAL_ALIGNMENT_CENTER, 18 * k, roundi(18 * k), ink)


func _draw_dial(d: Dictionary, c: Vector2) -> void:
	var r := 128.0
	c += Vector2(randf_range(-7, 7), randf_range(-3, 3)) * d.bad
	draw_circle(c, r + 34.0, INK)
	draw_circle(c, r, Color(0.16, 0.15, 0.20))
	draw_arc(c, r, 0.0, TAU, 72, Color(0.78, 0.76, 0.72).lerp(RED, d.bad), 7.0, true)
	draw_arc(c, r - 17.0, d.goal - 0.30 - PI / 2.0, d.goal + 0.30 - PI / 2.0, 24, Color(CYAN, 0.75 + 0.25 * sin(_clock * 9.0)), 20.0, true)      # the soft spot
	for i in 40:
		var a := Vector2.from_angle(TAU * i / 40.0)
		draw_line(c + a * (r - (22.0 if i % 5 == 0 else 13.0)), c + a * (r - 5.0), Color(1, 1, 1, 0.9 if i % 5 == 0 else 0.45), 3.0 if i % 5 == 0 else 1.6, true)
	var way := Vector2.from_angle(d.a - PI / 2.0)
	draw_circle(c, 62.0, Color(0.30, 0.28, 0.35))
	draw_circle(c, 48.0, Color(0.10, 0.09, 0.13))
	draw_colored_polygon(PackedVector2Array([c + way * (r - 8.0), c + way.rotated(0.13) * 60.0, c + way.rotated(-0.13) * 60.0]), GOLD)
	for i: int in d.of:
		draw_circle(c + Vector2((i - (d.of - 1) * 0.5) * (30.0 if d.of < 4 else 19.0), 0), 9.0 if d.of < 4 else 7.0, CYAN if i < d.n else Color(1, 1, 1, 0.16))
	_text(c + Vector2(-160, r + 64), "Listen for it" if game.player.touch.active else "Listen for it, then %s" % (Player.called("act", game.player.touch.pad)), 26, Color.WHITE, HORIZONTAL_ALIGNMENT_CENTER, 320)


## Voice-first comms: one readable caption, never a conversation panel during play.
func _draw_talk(w: float) -> void:
	_line.visible = _talk_for > 0.0 and _dark <= 0.0 and (Save.prefs.subs or _voices[now] == null)      # no recording: the words are all there is
	if not _line.visible:
		return
	var width := minf(w * 0.68, 760.0 if not game.player.touch.active or game.scene else 560.0)
	_line.size = Vector2(width, 0.0)
	_line.position = Vector2((w - width) * 0.5, size.y - (78.0 if game.scene else 118.0) - _line.get_content_height())


func _draw_credits(w: float) -> void:
	var y := size.y - 60.0 - _credits * 52.0
	draw_rect(Rect2(0, 64, w, size.y - 128), Color(0.02, 0.01, 0.05, 0.55 * smoothstep(0.0, 1.0, _credits)))
	for l: Array in [["COPYCAT", 76, MARKER], ["Act One", 40, HAND], ["", 40, HAND], ["Miles, the shifter", 34, HAND], ["Kai, in his ear", 34, HAND], ["Jade, the driver", 34, HAND], ["Dre, the mechanic", 34, HAND], ["Lex, the rookie", 34, HAND], ["Detective Elena Cruz", 34, HAND],
			["Vivian Lark, twice", 34, HAND], ["and a man nobody saw", 34, HAND], ["", 30, HAND], ["Made in Godot", 30, HAND], ["Voices by Kokoro and Chatterbox, both free", 30, HAND], ["No real people were copied", 30, HAND], ["", 30, HAND], ["Everybody has a face.", 40, MARKER], ["Only one is yours.", 40, MARKER]]:
		y += l[1] * 1.3
		if l[0] and y > 90.0 and y < size.y - 70.0:
			_text(Vector2(0, y), l[0], l[1], Color(1, 1, 1, smoothstep(90.0, 150.0, y) * smoothstep(size.y - 70.0, size.y - 130.0, y)), HORIZONTAL_ALIGNMENT_CENTER, w, l[2])


## A picture of now, on paper, with a line under it.
func snap(words: String) -> void:
	if DisplayServer.get_name() == "headless":
		return
	await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image()
	var tall := int(im.get_height() * 0.76)
	im = im.get_region(Rect2i((im.get_width() - tall * 5 / 4) / 2, (im.get_height() - tall) / 2, tall * 5 / 4, tall))
	im.resize(500, 400, Image.INTERPOLATE_BILINEAR)
	_snaps.append([ImageTexture.create_from_image(im), words, 0.0])


func _draw_snaps(w: float) -> void:
	for n: Array in _snaps:
		var a := smoothstep(4.2, 3.8, n[2])
		draw_set_transform(Vector2(w - 250.0, 270.0 - 600.0 * (1.0 - _slap(n[2], 0.35))), 0.07)
		draw_rect(Rect2(-172, -142, 352, 318), Color(0, 0, 0, 0.35 * a))
		draw_rect(Rect2(-176, -148, 352, 318), Color(0.97, 0.95, 0.91, a))
		draw_texture_rect(n[0], Rect2(-160, -132, 320, 256), false, Color(1, 1, 1, a).lerp(Color(0.25, 0.2, 0.2, a), smoothstep(0.9, 0.0, n[2])))
		draw_string(HAND, Vector2(-160, 156), n[1], HORIZONTAL_ALIGNMENT_CENTER, 320, 30, Color(0.16, 0.12, 0.2, a))
		draw_set_transform(Vector2.ZERO)


## Between cities: evening outside, and a small plane drawing a line from one name to the other.
func _draw_flight(w: float) -> void:
	var h := size.y
	var a := smoothstep(0.0, 0.5, flight)
	draw_polygon(PackedVector2Array([Vector2.ZERO, Vector2(w, 0), Vector2(w, h), Vector2(0, h)]), PackedColorArray([Color(0.07, 0.05, 0.17, a), Color(0.12, 0.06, 0.24, a), Color(0.98, 0.46, 0.42, a), Color(0.55, 0.20, 0.46, a)]))
	draw_circle(Vector2(w * 0.74, h * 0.80), 92.0, Color(1.0, 0.80, 0.52, a))
	for i in 9:                                                          # clouds going by underneath
		var x := fposmod(i * 337.0 - flight * (60.0 + 16.0 * (i % 4)), w + 520.0) - 260.0
		var y := h * (0.80 + 0.03 * (i % 6))
		for k in 5:
			draw_circle(Vector2(x + k * 44.0, y + 14.0 * absf(k - 2)), 46.0 - 9.0 * absf(k - 2), Color(0.30 + 0.05 * (i % 3), 0.14, 0.36, a))
		draw_rect(Rect2(x - 40, y + 20, 256, h), Color(0.30 + 0.05 * (i % 3), 0.14, 0.36, a))
	var from := Vector2(w * 0.20, h * 0.50)
	var to := Vector2(w * 0.80, h * 0.44)
	var way := func(u: float) -> Vector2: return from.lerp(to, u) + Vector2(0, -170.0 * sin(u * PI))
	var u := smoothstep(0.4, 3.9, flight)
	for i in 60:
		if i % 2 == 0 and i / 60.0 < u:
			draw_line(way.call(i / 60.0), way.call((i + 1) / 60.0), Color(1, 1, 1, a), 5.0, true)
	var here: Vector2 = way.call(u)
	draw_set_transform(here, (way.call(minf(u + 0.01, 1.01)) as Vector2 - here).angle(), Vector2(1.6, 1.6))
	draw_colored_polygon(PackedVector2Array([Vector2(30, 0), Vector2(20, -5), Vector2(6, -5), Vector2(-10, -30), Vector2(-18, -30), Vector2(-8, -5), Vector2(-22, -4), Vector2(-30, -13), Vector2(-35, -13), Vector2(-31, 0),
		Vector2(-35, 13), Vector2(-30, 13), Vector2(-22, 4), Vector2(-8, 5), Vector2(-18, 30), Vector2(-10, 30), Vector2(6, 5), Vector2(20, 5)]), Color(1, 1, 1, a))
	draw_set_transform(Vector2.ZERO)
	for c: Array in [[from, City.at("name"), VIOLET], [to, City.ALL[bound].name, Color(0.95, 0.30, 0.50)]]:
		draw_circle(c[0], 9.0, Color(1, 1, 1, a))
		_painted(c[0] + Vector2(0, 56), c[1], 40, Color(c[2], a), -0.04, 1.0, Color(1, 1, 1, a))
	_text(Vector2(0, h - 46), "Five seats, none of them together.", 30, Color(1, 1, 1, a * smoothstep(0.8, 1.4, flight)), HORIZONTAL_ALIGNMENT_CENTER, w)
	draw_rect(Rect2(Vector2.ZERO, size), Color(0, 0, 0, smoothstep(3.9, 4.35, flight)))


func _draw_title(w: float) -> void:
	if _title.is_empty() or _dark > 0.0:
		return
	var t: float = _title[2]
	var a := smoothstep(3.4, 3.0, t) if not game.scene else smoothstep(2.9, 2.55, t)
	var big := 1.0 + 0.8 * (1.0 - _slap(t, 0.28)) + t * 0.012
	var px := 84
	while MARKER.get_string_size(_title[0], HORIZONTAL_ALIGNMENT_LEFT, -1, px).x > 760.0:
		px -= 4
	draw_set_transform(Vector2(w * 0.5, size.y * 0.36), -0.045, Vector2(big, big))
	draw_texture_rect(WIDE, Rect2(-470, -80, 980, 160), false, Color(_title[3], a))
	draw_string_outline(MARKER, Vector2(-450, px * 0.34), _title[0], HORIZONTAL_ALIGNMENT_CENTER, 900, px, 10, Color(0.05, 0.02, 0.09, a))
	draw_string(MARKER, Vector2(-450, px * 0.34), _title[0], HORIZONTAL_ALIGNMENT_CENTER, 900, px, Color(1, 1, 1, a))
	draw_set_transform(Vector2.ZERO)
	_text(Vector2(0, size.y * 0.36 + 112), _title[1], 30, Color(1, 1, 1, a * smoothstep(0.25, 0.5, t)), HORIZONTAL_ALIGNMENT_CENTER, w)


## Where to go: a diamond standing over the place, or on the edge of the screen on the side it is on.
func _draw_mark() -> void:
	if mark == Vector3.INF:
		return
	var far := game.player.global_position.distance_to(mark)
	if far < 2.5:
		return
	var cam := game.player.cam
	var to := cam.global_transform.affine_inverse() * (mark + Vector3(0, 1.9, 0))
	var at := cam.unproject_position(mark + Vector3(0, 1.9, 0)) if to.z < -0.1 else size * 0.5 + Vector2(to.x, 0.4).normalized() * 4000.0
	var inside := Rect2(230, 130, size.x - 290, size.y - 320)
	var c := at.clamp(inside.position, inside.end) if not inside.has_point(at) else at
	c.y += sin(_clock * 3.0) * 4.0
	var d := PackedVector2Array([c + Vector2(0, -17), c + Vector2(13, 0), c + Vector2(0, 17), c + Vector2(-13, 0)])
	draw_colored_polygon(PackedVector2Array([c + Vector2(0, -23), c + Vector2(18, 0), c + Vector2(0, 23), c + Vector2(-18, 0)]), INK)
	draw_colored_polygon(d, tone_of_mark)
	draw_circle(c, 4.0, Color.WHITE)
	_text(c + Vector2(-60, 44), "%d m" % roundi(far), 22, Color.WHITE, HORIZONTAL_ALIGNMENT_CENTER, 120)


## Inside the Lantern House: whose room this is, and whether the face he has on may be in it.
func _draw_place(w: float) -> void:
	if game.doors.now and (game.doors.now is Flat):        # that spot is taken
		return
	var room: String = game.house.room(game.player.global_position)
	if room == "" or game.heat > 0 or goal and game.doors.now:
		return
	var fine: bool = game.house.allowed(game.player.thief.look(), game.player.global_position)
	_painted(Vector2(w * 0.5, 44), room if fine else room + ": not with that face", 24, Color(0.10, 0.60, 0.56) if fine else RED, -0.02)


## What the first minute says without anybody saying it: where and when, then, at the right moment, the name of the thing.
func _draw_logo(w: float) -> void:
	if black > 0.0:
		draw_rect(Rect2(Vector2.ZERO, size), Color(0, 0, 0, black))
	if caption:
		_text(Vector2(56, size.y - 96), caption, 34, Color(1, 1, 1, smoothstep(0.0, 0.5, _logo_t) * smoothstep(3.6, 3.0, _logo_t)), HORIZONTAL_ALIGNMENT_LEFT, w - 112.0)
	if not logo:
		return
	var a := smoothstep(5.2, 4.6, _logo_t)
	var big := 1.0 + 1.4 * (1.0 - _slap(_logo_t, 0.22)) + _logo_t * 0.018
	draw_set_transform(Vector2(w * 0.5, size.y * 0.44), -0.045, Vector2(big, big))
	draw_texture_rect(WIDE, Rect2(-530, -124, 1120, 240), false, Color(0.50, 0.24, 0.92, a))
	draw_string_outline(MARKER, Vector2(-520, 58), "COPYCAT", HORIZONTAL_ALIGNMENT_CENTER, 1040, 168, 14, Color(0.05, 0.02, 0.09, a))
	draw_string(MARKER, Vector2(-520, 58), "COPYCAT", HORIZONTAL_ALIGNMENT_CENTER, 1040, 168, Color(1, 1, 1, a))
	draw_set_transform(Vector2.ZERO)
	_text(Vector2(0, size.y * 0.44 + 176), "Everybody has a face. Only one is yours.", 36, Color(1, 1, 1, a * smoothstep(1.3, 1.9, _logo_t)), HORIZONTAL_ALIGNMENT_CENTER, w)


## Who this is, painted low on the left so their face stays clear.
func introduce(who: String, what: String, tone: Color) -> void:
	_name = [who, what, tone, 0.0]


func _draw_name() -> void:
	var t: float = _name[3]
	var a := smoothstep(3.6, 3.2, t)
	var slide := (1.0 - _slap(t, 0.25)) * -520.0
	draw_set_transform(Vector2(70 + slide, size.y - 190.0), -0.035)
	draw_texture_rect(WIDE, Rect2(-60, -66, 470, 112), false, Color(_name[2], a))
	draw_string_outline(MARKER, Vector2(20, 22), _name[0], HORIZONTAL_ALIGNMENT_LEFT, -1, 74, 10, Color(0.05, 0.02, 0.09, a))
	draw_string(MARKER, Vector2(20, 22), _name[0], HORIZONTAL_ALIGNMENT_LEFT, -1, 74, Color(1, 1, 1, a))
	draw_set_transform(Vector2.ZERO)
	_text(Vector2(92 + slide, size.y - 112.0), _name[1], 28, Color(1, 1, 1, a))


func say_where(words: String) -> void:
	caption = words
	logo = false
	_logo_t = 0.0


func show_logo(on: bool) -> void:
	caption = ""
	logo = on
	_logo_t = 0.0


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
	draw_texture_rect(_pic(_card.face), Rect2(-78, -78, 156, 156), false, Color(1, 1, 1, a))
	draw_set_transform(Vector2.ZERO)


## What is left of him, under the map. Only there when it matters.
func _draw_health() -> void:
	var p := game.player
	_ouch = 1.0 if p._hurt < 0.05 else move_toward(_ouch, 0.0, get_process_delta_time() * 1.6)
	var t := p.thief
	if p.car:                                                             # and how much more the car will take
		var at := MAP.position + Vector2(24, MAP.size.y + 36)
		draw_rect(Rect2(at - Vector2(2, 2), Vector2(MAP.size.x - 20, 13)), INK)
		draw_rect(Rect2(at, Vector2((MAP.size.x - 24) * p.car.fit / 100.0, 9)), RED if p.car.fit < 30.0 else GOLD)
		draw_rect(Rect2(at + Vector2(-22, 2), Vector2(14, 6)), GOLD)
		draw_rect(Rect2(at + Vector2(-19, -2), Vector2(8, 5)), GOLD)
	for b: Array in [[0.0, p.health / 100.0, RED if p.health < 35.0 else Color(0.36, 0.90, 0.52)], [14.0, t.stamina / 100.0, CYAN if t.stamina > 25.0 or fmod(_clock, 0.5) < 0.25 else RED]]:      # his health; how much shape-shifting is left in him
		var at := MAP.position + Vector2(24, MAP.size.y + 8 + b[0])
		draw_rect(Rect2(at - Vector2(2, 2), Vector2(MAP.size.x - 20, 13)), INK)
		draw_rect(Rect2(at, Vector2((MAP.size.x - 24) * b[1], 9)), b[2])
	var heart := MAP.position + Vector2(9, MAP.size.y + 12)
	draw_circle(heart + Vector2(-3, -1), 4.0, RED)
	draw_circle(heart + Vector2(3, -1), 4.0, RED)
	draw_colored_polygon(PackedVector2Array([heart + Vector2(-6.6, 1), heart + Vector2(6.6, 1), heart + Vector2(0, 8)]), RED)
	var mask := MAP.position + Vector2(9, MAP.size.y + 27)
	draw_circle(mask, 6.5, CYAN)
	draw_circle(mask + Vector2(-2.6, -1), 1.6, INK)
	draw_circle(mask + Vector2(2.6, -1), 1.6, INK)
	var red := maxf(_ouch * 0.55, smoothstep(45.0, 5.0, p.health) * (0.40 + 0.12 * sin(_clock * 7.0)))
	if red > 0.01:                                                       # the edges of the picture close in
		var in_by := 190.0
		var none := Color(RED, 0.0)
		var some := Color(0.75, 0.03, 0.08, red)
		for side: Array in [[Vector2.ZERO, Vector2(size.x, 0), Vector2(size.x, in_by * 0.7), Vector2(0, in_by * 0.7)], [Vector2(0, size.y), Vector2(size.x, size.y), Vector2(size.x, size.y - in_by * 0.7), Vector2(0, size.y - in_by * 0.7)],
				[Vector2.ZERO, Vector2(0, size.y), Vector2(in_by, size.y), Vector2(in_by, 0)], [Vector2(size.x, 0), Vector2(size.x, size.y), Vector2(size.x - in_by, size.y), Vector2(size.x - in_by, 0)]]:
			draw_polygon(PackedVector2Array(side), PackedColorArray([some, some, none, none]))


## The gun in his hand, what is in it, and where it is pointing.
func _draw_gun(w: float) -> void:
	var g := game.player.gun
	if game.player.car:
		return
	if g.now == "":
		if game.player.touch.active:
			draw_circle(_plate_at(), 34.0, INK)
			draw_arc(_plate_at(), 34.0, 0.0, TAU, 40, Color(1, 1, 1, 0.25), 2.0, true)
			draw_texture_rect(_guns[g._last], Rect2(_plate_at() - Vector2(27, 18), Vector2(54, 36)), false, Color(1, 1, 1, 0.45))
		_text(_plate_at() + Vector2(-150, 56), "tap: take it out" if game.player.touch.active else "%s: take it out" % Player.called("swap", game.player.touch.pad), 19, Color(1, 1, 1, 0.55), HORIZONTAL_ALIGNMENT_CENTER, 220)
		return
	var at := _plate_at()
	var k: Dictionary = Gun.KINDS[g.now]
	draw_texture_rect(_guns[g.now], Rect2(at + Vector2(-66, -44), Vector2(126, 84)), false)
	if g.now == "zapper":
		_text(at + Vector2(-260, 62), "charging" if g.loading > 0.0 else "ready", 24, CYAN, HORIZONTAL_ALIGNMENT_RIGHT, 312)
	else:
		_text(at + Vector2(-260, 64), "%d / %d" % [g.clip[g.now], g.spare[g.now]], 30, RED if g.clip[g.now] == 0 else Color.WHITE, HORIZONTAL_ALIGNMENT_RIGHT, 312, MARKER)
	_text(at + Vector2(-210, 88), "tap: put away   hold: all guns" if game.player.touch.active else "%s: put away" % Player.called("swap", game.player.touch.pad), 19, Color(1, 1, 1, 0.55), HORIZONTAL_ALIGNMENT_RIGHT, 262)
	if game.player.scoped():
		_draw_scope(g)
	elif g.aiming:
		var c := size * 0.5
		var tone := RED if g.mark else Color.WHITE
		var wide: float = 9.0 + 260.0 * k.loose + 14.0 * game.player.body.kick
		draw_circle(c, 2.2, tone)
		for i in 4:
			var d := Vector2.from_angle(i * PI / 2.0)
			draw_line(c + d * wide, c + d * (wide + 9.0), Color(0, 0, 0, 0.6), 5.0)
			draw_line(c + d * wide, c + d * (wide + 9.0), tone, 2.5)
		if g.loading > 0.0:
			draw_arc(c, 24.0, -PI / 2.0, -PI / 2.0 + TAU * (1.0 - g.loading / k.load), 40, CYAN, 4.0, true)


## Down the glass of the Longshot.
func _draw_scope(g: Gun) -> void:
	var c := size * 0.5
	var r := size.y * 0.46
	draw_arc(c, r + size.x * 0.5, 0.0, TAU, 96, Color(0.02, 0.01, 0.03), size.x, false)
	for i in 6:
		draw_arc(c, r - i * 5.0, 0.0, TAU, 96, Color(0.02, 0.01, 0.03, 0.5 - i * 0.08), 6.0, true)
	var tone := RED if g.mark else Color(0.65, 0.92, 1.0, 0.9)
	for d: Vector2 in [Vector2.LEFT, Vector2.RIGHT, Vector2.UP, Vector2.DOWN]:
		draw_line(c + d * 14.0, c + d * r * 0.94, tone, 1.6, true)
		draw_line(c + d * r * 0.45, c + d * r * 0.94, tone, 4.0, true)
		for i in 4:
			var at: Vector2 = c + d * (40.0 + 32.0 * i)
			draw_line(at - d.orthogonal() * 6.0, at + d.orthogonal() * 6.0, tone, 1.6, true)
	draw_circle(c, 2.4, tone)
	if g.loading > 0.0:
		draw_arc(c, 24.0, -PI / 2.0, -PI / 2.0 + TAU * (1.0 - g.loading / Gun.KINDS[g.now].load), 40, CYAN, 4.0, true)


## Everything he owns in a ring, and time nearly stopped while he makes up his mind.
func _draw_wheel() -> void:
	var g := game.player.gun
	var all := g.all()
	var c := size * 0.5
	var pick := g.picked()
	draw_rect(Rect2(Vector2.ZERO, size), Color(0.05, 0.03, 0.09, 0.62))
	for i in all.size():
		var kind: String = all[i]
		var a := i * TAU / all.size() - PI / 2.0
		var half := PI / all.size() - 0.03
		var on := kind == pick
		draw_arc(c, 205.0, a - half, a + half, 24, Color(VIOLET, 0.92) if on else INK, 150.0 if on else 134.0)
		draw_arc(c, 284.0 if on else 274.0, a - half, a + half, 24, CYAN if on else Color(1, 1, 1, 0.18), 5.0, true)
		var at := c + Vector2.from_angle(a) * 206.0
		if kind:
			draw_texture_rect(_guns[kind], Rect2(at - Vector2(63, 48) * (1.12 if on else 0.95), Vector2(126, 84) * (1.12 if on else 0.95)), false, Color.WHITE if on else Color(0.8, 0.78, 0.88))
			_text(at + Vector2(-70, 58), "%d" % (g.clip[kind] + g.spare[kind]) if kind != "zapper" else "quiet", 22, Color.WHITE, HORIZONTAL_ALIGNMENT_CENTER, 140, MARKER)
		else:
			_text(at + Vector2(-70, 10), "Hands", 28, Color.WHITE, HORIZONTAL_ALIGNMENT_CENTER, 140, MARKER)
	draw_circle(c, 118.0, INK)
	_text(c + Vector2(-110, 8), Gun.KINDS[pick].name if pick else "Empty", 32, Color.WHITE, HORIZONTAL_ALIGNMENT_CENTER, 220, MARKER)
	if g.pick.length() > 0.05:
		draw_line(c + g.pick.normalized() * 96.0, c + g.pick.normalized() * 116.0, CYAN, 7.0, true)


## How badly they want him, one star at a time. They blink once he is out of sight.
func _star(c: Vector2, r: float, on: bool, lost: bool) -> void:
	var p := PackedVector2Array()
	for i in 10:
		p.append(c + Vector2.from_angle(i * PI / 5.0 - PI / 2.0) * (r if i % 2 == 0 else r * 0.46))
	var edge := p.duplicate()
	edge.append(p[0])
	draw_polyline(edge, Color(0.04, 0.02, 0.07, 0.95), 7.0, true)
	draw_colored_polygon(p, Color(1, 1, 1, 0.16) if not on else GOLD if not lost or fmod(_clock, 0.8) < 0.45 else Color(1, 1, 1, 0.55))


func _on_screen(at: Vector3) -> Vector2:
	var cam := game.player.cam
	return Vector2.INF if cam.is_position_behind(at) else cam.unproject_position(at)


## What can be walked into, and who has work: over the door, and over their head.
func _signs() -> void:
	var me := game.player.global_position
	if game.doors.now or game.story.on and game.scene:
		return
	for d: Array in City.at("doors"):
		var far := me.distance_to(d[3])
		if d[1] == "flat" or far > 17.0 or far < 2.4:
			continue
		var at := _on_screen(d[3] + Vector3(sin(d[4]) * 0.3, 2.45, cos(d[4]) * 0.3))
		if at != Vector2.INF:
			var open: bool = game.day.open(d[1]) and not game.doors.gone(d[0], "shut")
			var fade := clampf((17.0 - far) / 4.0, 0.0, 1.0)
			var line: String = d[2].substr(0, 1).to_upper() + d[2].substr(1)
			var wide := _wide(line, 22) + 44.0
			_plate(Rect2(at.x - wide * 0.5, at.y - 20, wide, 34), Color(INK, INK.a * fade))
			draw_circle(at + Vector2(-wide * 0.5 + 16, -3), 5.0, Color(Color(0.40, 0.95, 0.55) if open else RED, fade))
			_text(Vector2(at.x - wide * 0.5 + 29, at.y + 5), line, 22, Color(1, 1, 1, fade))
	for i in game.gigs.givers.size():
		var q := game.gigs.givers[i]
		if q.says == "" and game.gigs.open(i) and me.distance_to(q.global_position) < 34.0:
			var at := _on_screen(q.global_position + Vector3(0, 2.28, 0))
			if at != Vector2.INF:
				at.y -= 5.0 * absf(sin(_clock * 2.6))
				draw_circle(at, 17.0, INK)
				draw_circle(at, 14.0, Color(0.36, 0.80, 0.45))
				draw_string(FONT, at + Vector2(-14, 9), "$", HORIZONTAL_ALIGNMENT_CENTER, 28, 26, Color.WHITE)


## The Echo Lens: everybody near, as warm shapes behind the walls.
func _echoes() -> void:
	if not game.own.has("lens") or not game.player.sneaking:
		return
	for q in game.people:
		var far := q.global_position.distance_to(game.player.global_position)
		if far > 28.0 or not q.visible or absf(q.global_position.y - game.player.global_position.y) > 6.0:
			continue
		var top := _on_screen(q.global_position + Vector3(0, 1.72, 0))
		var low := _on_screen(q.global_position)
		if top == Vector2.INF or low == Vector2.INF:
			continue
		var h := low.y - top.y
		var tone := Color(RED if q.law() else CYAN, 0.42 * clampf((28.0 - far) / 8.0, 0.0, 1.0))
		draw_circle(top + Vector2(0, h * 0.07), h * 0.075, tone)
		draw_line(top + Vector2(0, h * 0.30), low - Vector2(0, h * 0.42), tone, h * 0.24, true)
		for s: float in [-1.0, 1.0]:
			draw_line(low + Vector2(s * h * 0.05, -h * 0.42), low + Vector2(s * h * 0.08, 0), tone, h * 0.08, true)


func _people() -> void:
	var me := game.player.global_position
	for q in game.people:
		var far := q.global_position.distance_to(me)
		if far > 32.0 or absf(q.global_position.y - me.y) > 7.0:
			continue
		var at := _on_screen(q.get_global_transform_interpolated().origin + Vector3(0, 2.05, 0))
		if q.alert > 0.04 or q.law() and q.mood != Person.CALM:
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
	var c := at - Vector2(0, (76 if q.alert > 0.04 or q.law() and q.mood != Person.CALM else 34) + box.y * 0.5)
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
	if t.target and t.target.kind != "out":
		var at := _on_screen(t.target.node.global_position + Vector3(0, 1.35 if t.target.kind != "pocket" else 1.15, 0))
		if at != Vector2.INF:
			line = t.target.name + ("   $%d" % t.target.worth if t.target.worth else "")
			_tag(at, "" if touch.active else Player.called("act", touch.pad), (t.target.verb as String).to_lower().capitalize().replace("In", "in").replace("Out", "out") + " " + line if not touch.active else line, GOLD, t.hold)


func _tag(at: Vector2, key: String, line: String, tone: Color, full: float) -> void:
	var wide := _wide(line, 26) + (36 if key else 0) + 44
	var r := Rect2(clampf(at.x - wide * 0.5, 215, size.x - wide - 20), clampf(at.y - 24, 256 if _notes and goal else 218 if _notes else 130, size.y - 190), wide, 50)          # below whatever was just announced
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
	_map.draw_rect(Rect2(Vector2.ZERO, MAP.size), Color(0.20, 0.18, 0.26, 0.94))
	var room := game.doors.now
	var per_m := PER_M * (4.0 if room else 1.0)
	if not room:                                    # the faster he goes, the further he needs to see
		_wide_map = lerpf(_wide_map, 0.62 if p.car and absf(p.car.speed()) > 6.0 else 1.0, 0.06)
		per_m *= _wide_map
		me += Vector2(p.body.velocity.x, p.body.velocity.z).limit_length(20.0) * 0.8 if p.car else Vector2.ZERO
	if room:                                        # a room is small enough to see all of it
		me = me.lerp(Vector2(room.centre.x, room.centre.z), 0.6)
	_map.draw_set_transform_matrix(Transform2D(p.yaw, Vector2(per_m, per_m), 0.0, mid) * Transform2D(0.0, -me))
	var near := Rect2(me - Vector2(105, 105), Vector2(210, 210))
	for part: Array in [["water", Color(0.07, 0.15, 0.27)], ["sand", Color(0.42, 0.34, 0.30)], ["park", Color(0.18, 0.30, 0.24)], ["paved", Color(0.31, 0.27, 0.37)], ["roads", Color(0.50, 0.48, 0.58)], ["blocks", Color(0.09, 0.08, 0.13)], ["hall", Color(0.40, 0.24, 0.20)]]:
		for r: Array in plan.get(part[0], []):
			var box := Rect2(r[0], r[1], r[2], r[3])
			if near.intersects(box):
				_map.draw_rect(box, part[1])
				if part[0] == "blocks":
					_map.draw_rect(box, Color(0.36, 0.33, 0.46), false, 0.5)
	if plan.has("house"):
		_map.draw_rect(Rect2(plan.house[0], -plan.house[3], plan.house[2] - plan.house[0], plan.house[3] - plan.house[1]), Color(0.42, 0.27, 0.12))
		_map.draw_rect(Rect2(28, 9, 24, 16), Color(0.24, 0.18, 0.34))
	_map.draw_rect(City.at("base"), Color(0.10, 0.34, 0.34))
	for c: Array in [["pool", Color(0.14, 0.50, 0.58)], ["boat", Color(0.62, 0.60, 0.72)]]:
		for r: Array in plan.get(c[0], []):
			_map.draw_rect(Rect2(r[0], r[1], r[2], r[3]), c[1])
	if _route.size() > 1:
		var line := PackedVector2Array()
		for v in _route:
			line.append(Vector2(v.x, v.z))
		line[0] = Vector2(p.global_position.x, p.global_position.z)
		_map.draw_polyline(line, Color(0.05, 0.02, 0.08, 0.8), 3.6)
		_map.draw_polyline(line, tone_of_mark.lightened(0.25) if mark != Vector3.INF else GOLD, 2.2)
	for q in game.people:
		if q.law():
			var at := Vector2(q.global_position.x, q.global_position.z)
			var tone := RED if q.mood == Person.CHASE else GOLD if q.mood != Person.CALM else Color(0.35, 0.60, 1.0) if q.cop else Color(0.85, 0.55, 0.25)
			var ahead := Vector2(sin(q.body.rotation.y), cos(q.body.rotation.y))
			var small := 0.3 if room else 1.0
			_map.draw_colored_polygon(PackedVector2Array([at, at + ahead.rotated(-0.9) * 11.0 * small, at + ahead * 14.0 * small, at + ahead.rotated(0.9) * 11.0 * small]), Color(tone, 0.22))
			_map.draw_circle(at, 1.7 * small, tone)
	for c in game.traffic.cars:
		var at := Vector2(c.global_position.x, c.global_position.z)
		if at.distance_squared_to(me) < 3000.0 and c != p.car:
			var f := Vector2(c.fwd().x, c.fwd().z) * 2.2
			_map.draw_line(at - f, at + f, (RED if fmod(_clock, 0.5) < 0.25 else Color(0.3, 0.5, 1.0)) if c.siren else Color(0.72, 0.70, 0.78, 0.75), 2.2)
	for l in game.loot:
		if l.there:
			var at := Vector2(l.node.global_position.x, l.node.global_position.z)
			var r := 0.5 if room else 2.1
			_map.draw_colored_polygon(PackedVector2Array([at + Vector2(0, -r), at + Vector2(r, 0), at + Vector2(0, r), at + Vector2(-r, 0)]), GOLD)
	if game.heat > 0 and not room:                      # where they are looking for him
		var last := Vector2(game.last_known.x, game.last_known.z)
		_map.draw_circle(last, game.ring(), Color(RED, 0.10 + 0.05 * sin(_clock * 4.0)))
		_map.draw_arc(last, game.ring(), 0.0, TAU, 48, Color(RED, 0.75), 0.9)
		var up := game.traffic.chopper
		if up.visible:
			var over := Vector2(up.global_position.x, up.global_position.z)
			_map.draw_circle(Vector2(up.at.x, up.at.z), Chopper.WIDE, Color(0.85, 0.94, 1.0, 0.6))
			for k in 2:
				var blade := Vector2(3.4, 0).rotated(_clock * 9.0 + k * PI / 2.0)
				_map.draw_line(over - blade, over + blade, Color.WHITE, 1.0)
	_map.draw_set_transform_matrix(Transform2D.IDENTITY)
	if room:
		var nose := Vector2(0, -10).rotated(p.yaw - p.body.rotation.y + PI)
		var spot := (Vector2(p.global_position.x, p.global_position.z) - me).rotated(p.yaw) * per_m + mid
		_map.draw_colored_polygon(PackedVector2Array([spot + nose, spot + nose.rotated(2.5) * 0.8, spot - nose * 0.25, spot + nose.rotated(-2.5) * 0.8]), Color.WHITE)
		return
	var spot := func(v: Vector3) -> Vector2: return (Vector2(v.x, v.z) - me).rotated(p.yaw) * per_m + mid
	var inside := Rect2(Vector2.ZERO, MAP.size).grow(-10)
	for pl: Array in game.street.places():                 # shops, work, games
		var c: Vector2 = spot.call(pl[0])
		if inside.has_point(c):
			badge(_map, c, 8.0, pl[1], pl[3])
	var up_there := Vector2(0, -400).rotated(p.yaw) + mid      # north
	up_there = mid + (up_there - mid) * minf((mid.x - 9.0) / maxf(absf(up_there.x - mid.x), 0.1), (mid.y - 10.0) / maxf(absf(up_there.y - mid.y), 0.1))
	_map.draw_string_outline(FONT, up_there + Vector2(-8, 6), "N", HORIZONTAL_ALIGNMENT_CENTER, 16, 15, 5, INK)
	_map.draw_string(FONT, up_there + Vector2(-8, 6), "N", HORIZONTAL_ALIGNMENT_CENTER, 16, 15, Color(1, 1, 1, 0.8))
	var home: Vector2 = spot.call(City.at("drop")).clamp(Vector2(13, 13), MAP.size - Vector2(13, 13))             # the garage stays on the edge when it is far
	_map.draw_circle(home, 9.0, Color(0.14, 0.72, 0.68))
	_map.draw_string(FONT, home + Vector2(-9, 6), "D", HORIZONTAL_ALIGNMENT_CENTER, 18, 17, Color.WHITE)
	if game.garage._alive() and game.garage.car != p.car:
		var c: Vector2 = spot.call(game.garage.car.global_position)
		if inside.has_point(c):
			_map.draw_rect(Rect2(c - Vector2(7, 4), Vector2(14, 8)), CYAN)
	if tip != Vector3.INF:
		var there: Vector2 = spot.call(tip).clamp(Vector2(11, 11), MAP.size - Vector2(11, 11))
		_map.draw_circle(there, 7.5, INK)
		_map.draw_circle(there, 5.5, GOLD)
	if mark != Vector3.INF:
		var to: Vector2 = spot.call(mark).clamp(Vector2(11, 11), MAP.size - Vector2(11, 11))
		_map.draw_colored_polygon(PackedVector2Array([to + Vector2(0, -10), to + Vector2(8, 0), to + Vector2(0, 10), to + Vector2(-8, 0)]), Color.WHITE)
		_map.draw_colored_polygon(PackedVector2Array([to + Vector2(0, -7), to + Vector2(5.5, 0), to + Vector2(0, 7), to + Vector2(-5.5, 0)]), tone_of_mark)
	mid = spot.call(p.global_position)
	var nose := Vector2(0, -9).rotated(p.yaw - p.body.rotation.y + PI)
	_map.draw_colored_polygon(PackedVector2Array([mid + nose, mid + nose.rotated(2.5) * 0.8, mid - nose * 0.25, mid + nose.rotated(-2.5) * 0.8]), Color.WHITE)
