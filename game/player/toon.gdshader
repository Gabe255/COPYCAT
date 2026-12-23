// People, and what they carry. The light is the same light the walls got: measured every 2 m of the city from six sides (art/westbrook/probes.py),
// so a yellow wall glows on a cheek and the pavement lights a chin. Skin, cloth, leather and hair each take it their own way.
shader_type spatial;
render_mode cull_back, unshaded;
uniform sampler2D tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D grain : filter_linear_mipmap_anisotropic, repeat_enable;      // height of cloth, fleece, leather, skin
uniform float body = 0.0;                         // vertex colour is not a colour: red is how open to the light, green what it is made of (art/miles/surface.py)
uniform bool is_hair = false;
uniform float gloss = 0.0;                        // metal
uniform vec3 tint : source_color = vec3(1.0);
uniform vec3 lamp_dir = vec3(0.0, 1.0, 0.0);      // the strongest lamps nearby, for highlights and shape
uniform vec3 lamp_col = vec3(0.0);
uniform float shift = 0.0;                        // 0 himself, 1 torn between two shapes
uniform vec3 loose = vec3(0.0);                   // how far the jaw hangs, or the hair is flung
uniform vec4 mood = vec4(0.0);                    // corners of the mouth, brows, the inner ends of the brows, and how lopsided it all is
uniform mat4 skull = mat4(1.0);                   // from the body to the head as it was sculpted
uniform float eye = 0.0;                          // this is an eyeball: what follows is only for those
uniform sampler2D skin : source_color, filter_linear;
uniform float lid = 0.0;                          // 1 shut
uniform vec2 gaze = vec2(0.0);
uniform float want = 0.0;                         // worth stealing: a slow gold shimmer
global uniform vec4 key;                          // a film light in close-ups: towards it, and how strong
varying float band;
varying vec3 at;
#include "res://world/party.gdshaderinc"
#include "res://world/pops.gdshaderinc"
#include "res://world/probes.gdshaderinc"
void vertex() {
	VERTEX += loose * (1.0 - COLOR.a);
	if (mood != vec4(0.0)) {
		vec3 q = (skull * vec4(VERTEX, 1.0)).xyz;
		float ax = abs(q.x), way = sign(q.x), front = smoothstep(0.035, 0.060, q.z), uneven = mix(1.0, way * 0.5 + 0.5, mood.w);
		float brow = smoothstep(1.711, 1.724, q.y) * smoothstep(1.785, 1.742, q.y) * smoothstep(0.085, 0.060, ax) * front;
		vec2 to = vec2(ax - 0.032, q.y - 1.632), high = vec2(ax - 0.044, q.y - 1.668);
		float corner = exp(-dot(to, to) / 0.00020) * front * uneven, cheek = exp(-dot(high, high) / 0.00028) * front * uneven;
		vec3 go = vec3(0.0, brow * (mood.y * 0.0105 * uneven + mood.z * clamp(0.040 - ax, -0.02, 0.04) * 0.26), 0.0);
		go += corner * mood.x * vec3(way * 0.0050, 0.0105, -0.0020) + cheek * max(mood.x, 0.0) * vec3(0.0, 0.0030, 0.0025);
		VERTEX += transpose(mat3(skull)) * go;
	}
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	probe_at = probe_spot(MODEL_MATRIX[3].xyz, at);
	band = fract(sin(floor(VERTEX.y * 22.0) * 12.9898 + floor(TIME * 24.0) * 4.1) * 43758.5453);
	VERTEX.x += (band - 0.5) * 0.34 * shift;
	VERTEX.z += (fract(band * 7.0) - 0.5) * 0.20 * shift;
}
// The camera sets itself for people: a fire colours them, it does not repaint them, nor burn them out.
vec3 exposed(vec3 light) {
	float strong = max(light.r, max(light.g, light.b));
	light = mix(light, vec3(dot(light, vec3(0.30, 0.55, 0.15))), 0.22 + 0.30 * smoothstep(0.7, 2.2, strong));
	return light * (strong > 1.0 ? (1.0 + 0.55 * (1.0 - exp((1.0 - strong) / 0.55))) / strong : 1.0);
}
void fragment() {
	vec3 n = normalize(NORMAL), own;
	float open = 1.0, made = 0.25, crease = 0.0;
	if (eye > 0.5) {
		float edge_at = mix(-0.35, 1.0, lid) - UV.y;
		own = mix(texture(tex, UV + gaze).rgb, texture(skin, COLOR.rg).rgb * smoothstep(0.02, 0.10, edge_at), step(0.0, edge_at));
		open = mix(0.35, 1.0, smoothstep(0.24, 0.52, UV.y));                      // the lid and lashes shade the ball
		made = 2.0;
	} else if (UV.x > 1.5) {
		own = COLOR.rgb;                                                       // the mouth is plain colour
	} else if (body > 0.5) {
		vec4 t = texture(tex, UV);
		own = t.rgb;
		crease = max(t.a - 0.157, 0.0) * 1.19;                                  // art/miles/folds.py
		open = COLOR.r;
		made = COLOR.g;
	} else {
		own = texture(tex, UV).rgb * COLOR.rgb;
		made = is_hair ? 1.0 : gloss > 0.0 ? 3.0 : 0.25;
	}
	own *= tint;
	own = own / (1.0 + 0.22 * dot(own, vec3(0.3333)));                              // nothing worn is as white as paper
	float is_skin = step(made, 0.12), fleece = step(abs(made - 0.5), 0.12), leather = step(abs(made - 0.75), 0.12), hair = step(abs(made - 1.0), 0.12), metal = step(2.5, made);
	if (body > 0.5) {
		// weave, pores and the edges of whatever is painted, as real bumps
		vec4 g = texture(grain, UV * (is_skin > 0.5 ? 14.0 : 22.0));
		float bump = is_skin > 0.5 ? g.a * 0.0005 : leather > 0.5 ? g.b * 0.0008 : fleece > 0.5 ? g.g * 0.0030 : g.r * 0.0008 + crease * 0.0105;
		bump += dot(own, vec3(0.3333)) * (is_skin > 0.5 ? 0.0004 : 0.0025);
		vec3 dx = dFdx(VERTEX), dy = dFdy(VERTEX), a = cross(dy, n), b = cross(n, dx);
		float size = dot(dx, a);
		vec3 lean = sign(size) * (dFdx(bump) * a + dFdy(bump) * b);
		n = normalize(max(abs(size), 1e-9) * n - lean);
		open *= is_skin > 0.5 ? 1.0 : mix(0.80, 1.06, crease);
		own *= is_skin > 0.5 ? 1.0 : mix(0.80, 1.14, is_skin + fleece * g.g + leather * g.b + (1.0 - fleece - leather) * g.r);
	}
	vec3 world = mat3(INV_VIEW_MATRIX) * n, look = mat3(INV_VIEW_MATRIX) * VIEW;
	float facing = clamp(dot(n, VIEW), 0.0, 1.0), edge = pow(1.0 - facing, 4.0);
	float shade = mix(0.22, 1.0, smoothstep(0.0, 0.90, open));
	vec3 hidden = pow(vec3(shade), mix(vec3(1.0), vec3(0.72, 1.05, 1.15), is_skin));      // light in a fold of skin comes out red
	float toward = dot(world, lamp_dir);
	vec3 l = normalize((VIEW_MATRIX * vec4(lamp_dir, 0.0)).xyz), h = normalize(l + VIEW);

	vec3 light = probe_light(world);
	light *= mix(0.62, 1.16, smoothstep(-0.70, 0.95, toward));                       // one side of a face is always the lit side
	light = mix(light, vec3(dot(light, vec3(0.30, 0.55, 0.15))), is_skin * 0.42);       // the eye forgives coloured light on a face; so does a film grade
	light += light * is_skin * vec3(0.07, 0.0, -0.01) * (1.0 - abs(toward));          // blood in the turn of the shadow
	light += lamp_col * 0.17 * pow(clamp(toward * 0.5 + 0.5, 0.0, 1.0), 2.0);
	light += vec3(1.0, 0.87, 0.74) * key.w * 0.9 * pow(clamp(dot(world, key.xyz) * 0.5 + 0.5, 0.0, 1.0), 2.0);
	light += party_light(at) * 0.9 + moving_light(at, world) * 0.8;
	light = exposed(light);
	vec3 c = own * light * hidden;

	// what bounces off the surface instead of colouring it
	vec3 around = exposed(probe_light(reflect(-look, world)) + lamp_col * 0.3);
	vec3 behind = exposed(probe_light(-look)), lamp = exposed(lamp_col);
	float shiny = clamp(dot(n, h), 0.0, 1.0);
	float mirror = is_skin * (0.030 + 0.30 * edge) + leather * (0.045 + 0.40 * edge) + hair * (0.020 + 0.05 * edge) + metal * 0.45 + (made < 1.5 ? 0.012 : 0.0);
	c = mix(c, own * around * 1.5, metal * 0.7) + around * mirror * (metal > 0.5 ? own * 1.6 : vec3(1.0)) * shade;
	c += lamp * shade * (is_skin * 0.10 * pow(shiny, 18.0) + leather * 0.22 * pow(shiny, 46.0) + metal * 0.6 * pow(shiny, 60.0));
	float soft = pow(1.0 - facing, 2.6) * (1.0 - is_skin) * (1.0 - leather) * (1.0 - hair) * step(made, 1.5);
	c += mix(own, vec3(dot(own, vec3(0.3333))) + 0.06, 0.4) * (around + behind) * soft * mix(0.20, 0.24, fleece) * shade;      // fibres catch light at the edge of cloth
	c += behind * edge * 0.10 * shade * (1.0 - hair);
	if (hair > 0.5) {
		vec3 strand = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz + n * 0.12);
		float along = dot(strand, h);
		c += (around * 0.05 + lamp * 0.06) * pow(sqrt(max(1.0 - along * along, 0.0)), 26.0) * shade;
	}
	if (made > 1.5 && made < 2.5) {
		float glint = dot(normalize(NORMAL), normalize(vec3(-0.18, 0.24, 0.954)));
		c += (vec3(0.75) + around * 0.4) * smoothstep(0.990, 0.999, glint) * (1.0 - lid) + around * 0.05 * (1.0 - lid);
	}
	c += vec3(1.0, 0.72, 0.25) * want * (0.10 + edge) * (0.55 + 0.45 * sin(TIME * 3.2));
	vec3 torn = band > 0.5 ? vec3(0.55, 0.16, 1.0) : vec3(0.10, 0.85, 1.0);
	c = mix(c, torn * 1.5, shift * 0.8 * step(0.25, fract(band * 3.0)));
	float peak = max(c.r, max(c.g, c.b));                                            // a white shirt under a party lamp is bright, not a lamp
	c *= peak > 0.8 ? (0.8 + 0.36 * (1.0 - exp((0.8 - peak) / 0.36))) / peak : 1.0;
	ALBEDO = c;
}
