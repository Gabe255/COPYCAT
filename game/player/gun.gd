class_name Gun extends Node
## What is in his hands. Rubber rounds and a stun gun: people go down, sleep it off and get up again. Dre's one rule.

const KINDS := {
	"pistol": {"name": "Six-Shot", "hit": 50.0, "gap": 0.24, "clip": 6, "load": 0.95, "pellets": 1, "loose": 0.006, "far": 60.0, "sound": "shot", "kick": 0.020, "colour": Color(1.0, 0.72, 0.34), "box": 24, "ammo": 40, "cost": 0, "say": "Rubber. They bounce. Please don't test that indoors."},
	"smg": {"name": "The Buzz", "hit": 24.0, "gap": 0.085, "clip": 28, "load": 1.25, "pellets": 1, "loose": 0.020, "far": 45.0, "sound": "shot", "pitch": 1.45, "kick": 0.006, "colour": Color(0.45, 1.0, 0.82), "box": 56, "ammo": 70, "cost": 1200, "say": "Hold it down. Try not to giggle.", "long": 0.31, "butt": 0.28, "fore": Vector2(0.13, -0.03)},
	"magnum": {"name": "Big Sal", "hit": 120.0, "gap": 0.62, "clip": 5, "load": 1.6, "pellets": 1, "loose": 0.002, "far": 80.0, "sound": "boom", "pitch": 1.30, "kick": 0.058, "shove": 6.0, "shake": 0.13, "colour": Color(1.0, 0.55, 0.30), "box": 15, "ammo": 60, "cost": 1500, "say": "One hand is a suggestion. One shot is a promise."},
	"shotgun": {"name": "Pump", "hit": 17.0, "gap": 0.80, "clip": 5, "load": 1.5, "pellets": 8, "loose": 0.050, "far": 30.0, "sound": "boom", "kick": 0.050, "shove": 4.5, "shake": 0.10, "colour": Color(1.0, 0.62, 0.28), "box": 10, "ammo": 60, "cost": 900, "say": "Knocks people into next Tuesday. They come back Wednesday.", "long": 0.62, "butt": 0.44, "fore": Vector2(0.21, -0.005)},
	"scope": {"name": "The Longshot", "hit": 200.0, "gap": 1.15, "clip": 4, "load": 1.9, "pellets": 1, "loose": 0.0, "far": 170.0, "sound": "boom", "pitch": 1.55, "kick": 0.036, "zoom": 15.0, "colour": Color(0.65, 0.88, 1.0), "box": 12, "ammo": 80, "cost": 2200, "say": "Two streets away and it still ruins their evening.", "long": 0.73, "butt": 0.42, "fore": Vector2(0.18, -0.015)},
	"popper": {"name": "Party Popper", "hit": 200.0, "gap": 0.6, "clip": 1, "load": 1.7, "pellets": 1, "loose": 0.0, "far": 45.0, "sound": "boom", "pitch": 0.80, "kick": 0.060, "blast": 4.6, "shake": 0.16, "colour": Color(1.0, 0.40, 0.70), "box": 5, "ammo": 150, "cost": 2800, "say": "Confetti. So much confetti. Everybody nearby lies down.", "long": 0.34, "butt": 0.25, "fore": Vector2(0.12, -0.01)},
	"zapper": {"name": "Zapper", "hit": 200.0, "gap": 0.5, "clip": 1, "load": 2.0, "pellets": 1, "loose": 0.0, "far": 12.0, "sound": "zap", "kick": 0.008, "colour": Color(0.25, 0.92, 1.0), "box": 0, "ammo": 0, "cost": 650, "say": "Quiet. One shot, then it sulks for two seconds."}}

var player: Player
var game: Game
var spare := {}                    # the guns he owns, and the rounds for each
var clip := {}
var now := ""                      # empty hands
var aiming := false
var mark: Person                   # who the sights are on
var loading := 0.0
var _last := "pistol"
var _next := 0.0
var _up := 0.0                     # seconds the gun stays up after the last shot
var _fist := false                 # this pull was a punch
var wheel := false                 # all of them fanned out, time holding its breath
var pick := Vector2.ZERO           # where on the wheel he is pointing
var _held := -1.0
var casual := false                # held out in one hand, not shooting: a quick tap on AIM, or half a pull of the trigger
var _tap := 0.0
var _out := -1.0                   # the hand is on its way to it
var _climb := 0.0                  # how far the last shots have lifted his aim
var _since := 0.0                  # how long the gun has been up


func give(kind: String, rounds: int) -> void:
	if not spare.has(kind):
		spare[kind] = 0
		_last = kind
		clip[kind] = KINDS[kind].clip
	spare[kind] += rounds


func draw(kind: String) -> void:
	if kind == now:
		return
	now = kind
	loading = 0.0
	casual = false
	if kind:
		_last = kind
	_next = 0.40
	if game.out_of_play() or not game.shadows.den.is_empty():
		player.body.hold(kind)
		_out = -1.0
	else:                                                        # a hand to the hip or over the shoulder, and then it is there
		var big: String = kind if kind else player.body._gun_kind
		player.body.play("unsling" if big and KINDS[big].has("butt") else "draw", 0.44)
		_out = 0.20
	Sound.play("empty", -12.0, 0.8)


## What the wheel offers: empty hands first, then everything he owns.
func all() -> Array:
	return [""] + KINDS.keys().filter(func(k: String) -> bool: return spare.has(k))


func picked() -> String:
	var a := all()
	return now if pick.length() < 0.35 else a[posmod(roundi((pick.angle() + PI / 2.0) / TAU * a.size()), a.size())]


## A tap puts the last one away or brings it back. Held, the wheel opens.
func swap() -> void:
	draw(_last if now == "" and spare else "")


func _physics_process(dt: float) -> void:
	if _out > 0.0:
		_out -= dt
		if _out <= 0.0:
			player.body.hold(now)
	if _climb > 0.0005 and _next <= 0.05:                          # and the barrel comes back down by itself
		var back := _climb * (1.0 - exp(-9.0 * dt))
		_climb -= back
		player.nudge(0.0, -back, 1.0)
	_next -= dt
	_up -= dt
	var free := not game.out_of_play() and player.thief.held == null and not player.car and not player.slow and not player.body.down
	if free and Input.is_action_just_pressed("swap"):
		_held = 0.0
		pick = Vector2.ZERO
	if _held >= 0.0:
		_held += dt / Engine.time_scale
		wheel = free and _held > 0.2
		if not free or not Input.is_action_pressed("swap"):
			if free and _held <= 0.2:
				swap()
			elif free:
				draw(picked())
			wheel = false
			_held = -1.0
	if wheel:
		return
	if free and now == "" and _up <= 0.0 and Input.is_action_just_pressed("fire"):       # empty hands: he can still swing
		var foe := player.thief.in_reach()
		_fist = true
		player.thief.swing(foe)
	_fist = _fist and Input.is_action_pressed("fire")
	var pull := free and not _fist and Input.is_action_pressed("fire")
	_tap = _tap + dt if Input.is_action_pressed("aim") else _tap
	if free and Input.is_action_just_pressed("aim"):
		_tap = 0.0
	if free and Input.is_action_just_released("aim"):
		casual = _tap < 0.2 and not casual
	var tease := Input.get_action_raw_strength("fire") > 0.12 and not Input.is_action_pressed("fire")
	aiming = free and (Input.is_action_pressed("aim") or pull or tease or casual or _up > 0.0)
	casual = casual and aiming
	if spare.is_empty():                                       # nobody has given him one yet
		aiming = false
	_since = _since + dt if aiming else 0.0
	if aiming and now == "":
		draw(_last)
	if now == "":
		mark = null
		player.body.aiming = false
		return
	player.body.aiming = aiming
	player.body.one = light() and (player.body.loot > 0.0 or not Input.is_action_pressed("aim") or Vector2(player.velocity.x, player.velocity.z).length() > 3.0)
	player.body.loading = 1.0 - loading / load_for() if loading > 0.0 else 0.0
	var k: Dictionary = KINDS[now]
	if loading > 0.0:
		loading -= dt
		if loading <= 0.0:
			var want: int = k.clip - clip[now]
			var got: int = want if now == "zapper" else mini(want, spare[now])
			clip[now] += got
			if now != "zapper":
				spare[now] -= got
	elif clip[now] < k.clip and (clip[now] == 0 or free and Input.is_action_just_pressed("reload")) and (spare[now] > 0 or now == "zapper"):
		loading = load_for()
		if now != "zapper":
			Sound.play("reload", -9.0)
	if not aiming:
		mark = null
		return
	_find_mark(dt)
	if pull and player.body.steady() and _next <= 0.0 and loading <= 0.0:
		if clip[now] <= 0:
			_next = 0.4
			Sound.play("empty")
			game.note("Out of rounds", "low", "Dre sells more")
			return
		_shoot(k)


## The sights settle on whoever is nearest to them; with a thumb or a stick they get a little help.
func _find_mark(dt: float) -> void:
	var cam := player.cam
	var from := cam.global_position
	var look := -cam.global_basis.z
	mark = null
	var best := 0.24
	for q in game.people:
		if q.down > 0.0:
			continue
		var at := q.chest()
		var to := from.direction_to(at)
		var off := look.angle_to(to) * (1.0 if q.law() else 1.7)
		if off < best and from.distance_to(at) < KINDS[now].far and player.can_see(at):
			best = off
			mark = q
	if mark == null:
		return
	var close := look.angle_to(from.direction_to(mark.chest()))
	if player.touch.active or player.touch.pad:
		var to := from.direction_to(mark.chest())
		player.nudge(wrapf(atan2(-to.x, -to.z) - player.yaw, -PI, PI), asin(to.y) - player.pitch, 1.0 - exp(-(10.0 if _since < 0.35 else 3.0 if player._idle_look > 0.15 and Input.is_action_pressed("fire") else 0.0) * dt))
	if close > 0.055:
		if not player.touch.active and not player.touch.pad:
			mark = null
	elif not mark.law():
		mark.stick_up(player)


## Something he can point with one hand. The pump only when the other one is full of money.
func light() -> bool:
	return now in ["pistol", "smg", "magnum", "zapper"] or now == "shotgun" and player.body.loot > 0.0


func load_for() -> float:
	return KINDS[now].load * (1.3 if player.body.loot > 0.0 and light() else 1.0)


func _shoot(k: Dictionary) -> void:
	var wild := 1.6 if player.body.one else 1.0              # one hand is quick, two are accurate
	clip[now] -= 1
	_next = k.gap
	_up = 0.7
	player.body.kick = 1.0
	player.nudge(0.0, k.kick * wild, 1.0)
	_climb = minf(_climb + k.kick * wild * 0.7, 0.12)
	player.shake(k.get("shake", 0.025 if now == "smg" else 0.045))
	Sound.play(k.sound, -9.0 if now == "smg" else -5.0, randf_range(0.95, 1.05) * k.get("pitch", 1.0))
	var cam := player.cam
	var muzzle := player.body.muzzle()
	var straight := -cam.global_basis.z
	if mark and (player.touch.active or player.touch.pad) and straight.angle_to(cam.global_position.direction_to(mark.chest())) < 0.09:
		straight = cam.global_position.direction_to(mark.chest())
	var struck := {}
	for i in k.pellets:
		var way: Vector3 = (straight + (cam.global_basis.x * randfn(0.0, 1.0) + cam.global_basis.y * randfn(0.0, 1.0)) * (k.loose + 0.006 * (wild - 1.0)) * wild).normalized()
		var start: Vector3 = cam.global_position + way * cam.global_position.distance_to(player.global_position + Vector3(0, 1.4, 0)) * 0.9
		var hit := _ray(start, start + way * k.far)
		var end: Vector3 = hit.position if hit else start + way * k.far
		var near := _ray(muzzle, end + way * 0.05)                 # what the barrel itself can reach
		if near:
			hit = near
			end = near.position
		if i < 4:
			Fx.shot(game, muzzle, end, k.colour)
		if k.has("blast"):
			_pop(end - way * 0.3, k, struck)
			continue
		if not hit:
			continue
		if hit.collider is Person:
			struck[hit.collider] = struck.get(hit.collider, 0.0) + k.hit
			Fx.sparks(game, end, k.colour, 5, -way)
		elif hit.collider is Car:
			(hit.collider as Car).hurt(k.hit * 0.16 if now != "zapper" else 30.0)
			Fx.sparks(game, end, Color(1.0, 0.75, 0.4), 8, hit.normal)
		else:
			Fx.sparks(game, end, Color(1.0, 0.8, 0.55), 5, hit.normal)
	for q: Person in struck:
		q.struck(struck[q], (muzzle.direction_to(q.global_position) * Vector3(1, 0, 1) if k.has("blast") else straight) * k.get("shove", 2.4), player)
	game.bang(player.global_position, now != "zapper")


## Confetti, and everybody near it lies down.
func _pop(at: Vector3, k: Dictionary, struck: Dictionary) -> void:
	Fx.confetti(game, at)
	Sound.play("sticker", -2.0, 0.7)
	for q in game.people:
		if not q.crew and q.down <= 0.0 and q.chest().distance_to(at) < k.blast and not _ray_wall(at, q.chest()):
			struck[q] = k.hit
	for c in game.traffic.cars:
		if c.global_position.distance_to(at) < k.blast and c != player.car:
			c.hurt(35.0)


func _ray_wall(a: Vector3, b: Vector3) -> bool:
	return not player.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a, b, 1)).is_empty()


func _ray(a: Vector3, b: Vector3) -> Dictionary:
	var q := PhysicsRayQueryParameters3D.create(a, b, 1 | 2 | 8)
	return player.get_world_3d().direct_space_state.intersect_ray(q)
