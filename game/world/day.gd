class_name Day extends Node
## What time it is, and what that looks like: sun, sky, street lamps, wet ground and rain. The clock itself is research/living_city_state.gd.

## the hour, the sky's colour, the sun's colour, how many of the city's own lights are on
const HOURS := [[0.0, Color(0, 0, 0), Color(0, 0, 0), 1.0], [4.8, Color(0, 0, 0), Color(0, 0, 0), 1.0], [6.0, Color(0.30, 0.28, 0.50), Color(0.24, 0.10, 0.08), 0.75], [7.2, Color(1.16, 1.02, 1.12), Color(1.05, 0.62, 0.38), 0.12],
	[9.5, Color(1.90, 1.74, 1.52), Color(0.96, 0.87, 0.74), 0.0], [15.5, Color(1.90, 1.72, 1.48), Color(1.00, 0.89, 0.74), 0.0], [17.8, Color(1.24, 0.96, 0.98), Color(1.38, 0.72, 0.30), 0.10],
	[19.2, Color(0.44, 0.30, 0.56), Color(0.62, 0.20, 0.12), 0.70], [20.4, Color(0, 0, 0), Color(0, 0, 0), 1.0], [24.0, Color(0, 0, 0), Color(0, 0, 0), 1.0]]
## When each kind of place is open. People leave a window up only when they are asleep behind it.
const OPEN := {"corner": [6, 3], "gems": [10, 23], "bank": [8, 20], "flat": [21, 6], "arcade": [11, 4], "wash": [5, 3]}
const DRY := {"clear": 0.0, "cloudy": 0.0, "rain": 1.0}
static var sky := Color(0, 0, 0)
static var sun := Color(0, 0, 0)
static var lamps := 1.0             # how many of the city's own lights are on
static var _shade: Image            # where the sun reaches, for highlights
static var _box := Rect2()

var game: Game
var _night := {}                    # the look of this place after dark, as it was made
var _env: Environment
var _rain: CPUParticles3D
var _bed: Dictionary
var _cloud := 0.0
var _next := 240.0                  # seconds until the weather thinks again


func _ready() -> void:
	_env = get_viewport().find_world_3d().environment
	_night = {"fog": _env.fog_light_color, "thick": _env.fog_density, "fill": _env.ambient_light_color, "much": _env.ambient_light_energy, "glow": _env.glow_intensity, "white": _env.tonemap_white}
	var there := has(City.now)
	_shade = (load(City.file("probes_day.png")) as Texture2D).get_image() if there else null
	_box = City.at("map")
	if there:
		RenderingServer.global_shader_parameter_set("probes_day", load(City.file("probes_day.png")))
		RenderingServer.global_shader_parameter_set("env_day", load(City.file("env_day.png")))
	_rain = _drops()
	add_child(_rain)
	_cloud = float(game.life.weather != "clear")
	var bed := Node3D.new()
	bed.position = Vector3(20.9, 0.9, 16.6) if City.now == "westbrook" else City.at("home")
	add_child(bed)
	game.uses.append({"verb": "REST", "name": "until morning" if dark() else "until tonight", "node": bed, "near": 1.7, "secs": 0.6, "do": rest,
		"when": func() -> bool: return not game.story.on and game.heat == 0 and not game.side.busy() and game.player.thief.bag.is_empty()})
	_bed = game.uses[-1]
	Fx.wet = DRY[game.life.weather]
	paint()


static func has(city: String) -> bool:
	return ResourceLoader.exists("res://assets/%s/probes_day.png" % city)


func dark() -> bool:
	return game.life.hour() >= 20 or game.life.hour() < 5


func open(kind: String) -> bool:
	return game.story.on or game.life.business_open(OPEN[kind][0], OPEN[kind][1])


static func clock(minute: int) -> String:
	var h := minute / 60 % 24
	return "%d:%02d %s" % [(h + 11) % 12 + 1, minute % 60, "AM" if h < 12 else "PM"]


## Feet up on Dre's sofa.
func rest() -> void:
	game.doors.moving = true
	await game.doors._veil(1.0)
	var to := 8 if dark() else 21
	var life := game.life
	life.advance((posmod(to - life.hour() - 1, 24) * 60 + 60 - life.absolute_minute % 60))
	life.set_weather(["clear", "clear", "cloudy", "rain"].pick_random())
	Fx.wet = DRY[life.weather]
	_cloud = float(life.weather != "clear")
	game.player.health = 100.0
	game.player.thief.stamina = 100.0
	paint()
	Save.store(game)
	await get_tree().create_timer(0.5).timeout
	game.doors.moving = false
	await game.doors._veil(0.0)
	game.hud.title(clock(life.absolute_minute), {"clear": "Not a cloud", "cloudy": "Grey out", "rain": "Raining"}[life.weather])


## The jobs are night work. Taking one in the afternoon means doing it tonight.
func tonight() -> void:
	if not dark():
		game.life.absolute_minute += (21 - game.life.hour()) * 60 - game.life.absolute_minute % 60


func _process(dt: float) -> void:
	dt /= Engine.time_scale
	if not game.out_of_play() and not game.story.on:                      # the night waits for a job to be over
		game.life.advance(dt)
		_next -= dt
		if _next < 0.0:
			_next = randf_range(200.0, 420.0)
			game.life.set_weather(["clear", "clear", "cloudy", "rain"].pick_random() if City.now != "losangeles" else ["clear", "clear", "clear", "cloudy"].pick_random())
	Fx.wet = move_toward(Fx.wet, DRY[game.life.weather], dt * 0.12)
	_cloud = move_toward(_cloud, float(game.life.weather != "clear"), dt * 0.10)
	paint()
	_bed.name = "until morning" if dark() else "until tonight"
	Sound.rain = Fx.wet * (0.25 if game.doors.now else 1.0)
	var inside := game.doors.now != null
	_rain.emitting = Fx.wet > 0.25 and not inside
	_rain.visible = not inside
	_rain.global_position = get_viewport().get_camera_3d().global_position + Vector3(0, 7.0, 0)


## The light at this hour, for everything outdoors. grey: how much cloud there is.
static func light(h: float, grey: float) -> void:
	var i := 0
	while HOURS[i + 1][0] < h:
		i += 1
	var k: float = smoothstep(HOURS[i][0], HOURS[i + 1][0], h)
	sky = HOURS[i][1].lerp(HOURS[i + 1][1], k)
	sun = HOURS[i][2].lerp(HOURS[i + 1][2], k)
	lamps = lerpf(HOURS[i][3], HOURS[i + 1][3], k)
	sun *= 1.0 - grey
	sky = sky.lerp(Color(0.92, 0.95, 1.0) * sky.v * 0.95, grey)
	RenderingServer.global_shader_parameter_set("day", Vector4(sky.r, sky.g, sky.b, lamps))
	RenderingServer.global_shader_parameter_set("sunny", Vector4(sun.r, sun.g, sun.b, clampf(maxf(lamps, Fx.wet) + Fx.wet * 0.25, 0.12, 1.25)))


func paint() -> void:
	var h: float = fposmod(game.life.absolute_minute + game.life._fraction, 1440.0) / 60.0
	light(h if _shade and not game.doors.now else 0.0, maxf(_cloud * 0.75, Fx.wet * 0.96))      # indoors, and in cities that only have an evening: no daylight
	var bright := 1.0 - lamps
	_env.fog_light_color = _night.fog.lerp(Color(0.52, 0.60, 0.70) * sky.v + sun * 0.12, bright)
	_env.fog_density = lerpf(_night.thick, 0.0022, bright) + Fx.wet * 0.004
	_env.ambient_light_color = _night.fill.lerp(Color(0.80, 0.86, 0.96), bright)
	_env.ambient_light_energy = lerpf(_night.much, 0.55 + sun.v * 0.75, bright)
	_env.glow_intensity = lerpf(_night.glow, 0.35, bright)


## How much sun lands on somebody here.
static func sun_at(p: Vector3) -> float:
	if not _shade or lamps > 0.99:
		return 0.0
	var x := clampf((p.x - _box.position.x) / _box.size.x, 0.0, 0.999)
	var y := clampf((p.z - _box.position.y) / _box.size.y, 0.0, 0.999)
	return _shade.get_pixel(int((x + 2.0) / 6.0 * _shade.get_width()), int((y * 0.5 + (0.5 if p.y > 9.0 else 0.0)) * _shade.get_height())).a


func _drops() -> CPUParticles3D:
	var p := CPUParticles3D.new()
	p.emitting = false
	p.amount = 420
	p.lifetime = 0.75
	p.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	p.emission_box_extents = Vector3(13, 0.5, 13)
	p.direction = Vector3(0.10, -1, 0.04)
	p.spread = 1.5
	p.gravity = Vector3.ZERO
	p.initial_velocity_min = 13.0
	p.initial_velocity_max = 16.0
	p.particle_flag_align_y = true
	p.local_coords = false
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.billboard_mode = BaseMaterial3D.BILLBOARD_FIXED_Y
	m.albedo_color = Color(0.72, 0.80, 0.98, 0.22)
	var q := QuadMesh.new()
	q.size = Vector2(0.012, 0.55)
	q.material = m
	p.mesh = q
	return p
