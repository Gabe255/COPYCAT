class_name Gun extends Node
## What is in his hands. Rubber rounds and a stun gun: people go down, sleep it off and get up again. Dre's one rule.

const KINDS := {
	"pistol": {"name": "Six-Shot", "hit": 50.0, "gap": 0.24, "clip": 6, "load": 0.95, "pellets": 1, "loose": 0.006, "far": 60.0, "sound": "shot", "kick": 0.020, "colour": Color(1.0, 0.72, 0.34), "box": 24},
	"shotgun": {"name": "Pump", "hit": 17.0, "gap": 0.80, "clip": 5, "load": 1.5, "pellets": 8, "loose": 0.050, "far": 30.0, "sound": "boom", "kick": 0.050, "colour": Color(1.0, 0.62, 0.28), "box": 10},
	"zapper": {"name": "Zapper", "hit": 200.0, "gap": 0.5, "clip": 1, "load": 2.0, "pellets": 1, "loose": 0.0, "far": 12.0, "sound": "zap", "kick": 0.008, "colour": Color(0.25, 0.92, 1.0), "box": 0}}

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
var _idle := 0.0
var _fist := false                 # this pull was a punch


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
	if kind:
		_last = kind
	player.body.hold(kind)
	_next = 0.28
	_idle = 0.0
	Sound.play("empty", -12.0, 0.8)


func swap() -> void:
	var all := [""] + KINDS.keys().filter(func(k: String) -> bool: return spare.has(k))
	draw(all[(all.find(now) + 1) % all.size()])


func _physics_process(dt: float) -> void:
	_next -= dt
	_up -= dt
	var free := not game.out_of_play() and not player.car and not player.slow and not player.body.down
	if free and Input.is_action_just_pressed("swap"):
		swap()
	if free and now == "" and _up <= 0.0 and Input.is_action_just_pressed("fire"):       # empty hands: he can still swing
		var foe := player.thief.in_reach()
		if foe or spare.is_empty():
			_fist = true
			player.thief.swing(foe)
	_fist = _fist and Input.is_action_pressed("fire")
	var pull := free and not _fist and Input.is_action_pressed("fire")
	aiming = free and (Input.is_action_pressed("aim") or pull or _up > 0.0)
	if spare.is_empty():                                       # nobody has given him one yet
		aiming = false
	if aiming and now == "":
		draw(_last)
	if now == "":
		mark = null
		player.body.aiming = false
		return
	player.body.aiming = aiming
	_idle = 0.0 if aiming or game.heat > 0 else _idle + dt
	if _idle > 5.0:                                            # nobody waves it about for no reason
		draw("")
		return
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
		loading = k.load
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
		player.nudge(wrapf(atan2(-to.x, -to.z) - player.yaw, -PI, PI), asin(to.y) - player.pitch, 1.0 - exp(-(9.0 if Input.is_action_pressed("fire") else 4.0) * dt))
	if close > 0.055:
		if not player.touch.active and not player.touch.pad:
			mark = null
	elif not mark.law():
		mark.stick_up(player)


func _shoot(k: Dictionary) -> void:
	clip[now] -= 1
	_next = k.gap
	_up = 0.7
	player.body.kick = 1.0
	player.nudge(0.0, k.kick, 1.0)
	player.shake(0.10 if now == "shotgun" else 0.045)
	Sound.play(k.sound, -5.0, randf_range(0.95, 1.05))
	var cam := player.cam
	var muzzle := player.body.muzzle()
	var straight := -cam.global_basis.z
	if mark and (player.touch.active or player.touch.pad) and straight.angle_to(cam.global_position.direction_to(mark.chest())) < 0.09:
		straight = cam.global_position.direction_to(mark.chest())
	var struck := {}
	for i in k.pellets:
		var way: Vector3 = (straight + (cam.global_basis.x * randfn(0.0, 1.0) + cam.global_basis.y * randfn(0.0, 1.0)) * k.loose).normalized()
		var start: Vector3 = cam.global_position + way * cam.global_position.distance_to(player.global_position + Vector3(0, 1.4, 0)) * 0.9
		var hit := _ray(start, start + way * k.far)
		var end: Vector3 = hit.position if hit else start + way * k.far
		var near := _ray(muzzle, end + way * 0.05)                 # what the barrel itself can reach
		if near:
			hit = near
			end = near.position
		if i < 4:
			Fx.shot(game, muzzle, end, k.colour)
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
		q.struck(struck[q], straight * (4.5 if now == "shotgun" else 2.4), player)
	game.bang(player.global_position, now != "zapper")


func _ray(a: Vector3, b: Vector3) -> Dictionary:
	var q := PhysicsRayQueryParameters3D.create(a, b, 1 | 2 | 8)
	return player.get_world_3d().direct_space_state.intersect_ray(q)
