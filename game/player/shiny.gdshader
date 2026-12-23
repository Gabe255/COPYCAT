// Cars, guns and other hard, polished things: paint, a mirror of the street, and lamps that glow.
// Vertex alpha: 0 is bodywork (takes the paint colour), 1 is anything else, in between is a light.
shader_type spatial;
render_mode cull_disabled;
uniform sampler2D env : source_color, filter_linear_mipmap, repeat_enable;
uniform vec3 coat : source_color = vec3(0.5);
uniform float polish = 0.55;
uniform float lights = 1.0;
uniform vec2 siren = vec2(0.0);                       // red, blue
uniform vec3 lamp_dir = vec3(0.0, 1.0, 0.0);
uniform vec3 lamp_col = vec3(0.0);
uniform float hurt = 0.0;
uniform float want = 0.0;
uniform sampler2D decal : source_color, filter_linear_mipmap, repeat_disable, hint_default_transparent;      // what is painted on the doors
uniform vec4 seams = vec4(9.0);                        // where the door gaps are along the car, then the bonnet and boot lines
varying vec3 mine;
varying vec3 at;
varying float highlight;
#include "res://world/pops.gdshaderinc"
#include "res://world/day.gdshaderinc"
void vertex() {
	mine = VERTEX;
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}
vec3 street(vec3 r, float lod) {
	return seen_at(env, vec2(atan(r.x, -r.z) / TAU + 0.5, 0.5 - asin(clamp(r.y, -1.0, 1.0)) / PI), lod);
}
float paint_or_door(float a, vec3 p) {
	return a < 0.3 || a > 0.9 && p.y > 0.36 && p.y < 0.98 ? 1.0 : 0.0;
}
void fragment() {
	vec3 n = normalize(NORMAL);
	float paint = 1.0 - step(0.3, COLOR.a);
	float lamp = step(0.3, COLOR.a) * step(COLOR.a, 0.8);
	vec3 own = pow(COLOR.rgb, vec3(2.2));
	vec3 c = own * mix(vec3(1.0), coat, paint);
	vec4 door = texture(decal, vec2((mine.x * sign(mine.z) + 0.03 * -sign(mine.z)) / 1.78 + 0.5, (0.97 - mine.y) / 0.61)) * step(0.5, abs(mine.z)) * step(0.36, mine.y) * step(mine.y, 0.97) * step(abs(mine.x - 0.03), 0.89) * (1.0 - lamp);
	c = mix(c, door.rgb, door.a);
	float side = step(0.62, abs(mine.z)) * step(0.36, mine.y), gap = 0.0;
	gap = max(side * step(min(abs(mine.x - seams.x), abs(mine.x - seams.y)), 0.007), step(0.7, mine.y) * step(abs(mine.z), 0.74) * step(min(abs(mine.x - seams.z), abs(mine.x - seams.w)), 0.007));
	c *= 1.0 - 0.85 * gap * paint_or_door(COLOR.a, mine);
	float soot = hurt * smoothstep(0.3, 0.7, fract(sin(dot(floor(mine * 9.0), vec3(12.99, 78.23, 37.7))) * 43758.5));
	c *= 1.0 - 0.8 * soot;
	vec3 r = (INV_VIEW_MATRIX * vec4(reflect(-VIEW, n), 0.0)).xyz;
	float edge = pow(1.0 - clamp(dot(n, VIEW), 0.0, 1.0), 4.0);
	// Glass has a blue tint in motors.py. Classify before decals and soot.
	float glass = (1.0 - paint) * step(1.7 * own.r, own.b) * (1.0 - step(0.1, own.b));
	float rubber = (1.0 - paint - glass) * (1.0 - step(0.03, dot(own, vec3(0.333))));
	highlight = polish * (1.0 - 0.92 * rubber) * (1.0 - soot) * (1.0 - lamp);
	float lod = 0.45 + 1.25 * paint + 2.0 * rubber;
	float mirror = polish * (0.12 + 0.88 * edge) * (1.0 - soot);
	mirror *= 1.0 + 0.45 * glass - 0.84 * rubber;
	// A broad sky reflection separates the curved roof from the side panels.
	float sky = smoothstep(-0.08, 0.14, r.y);
	vec3 reflection = street(r, lod) * (1.0 - 0.52 * glass);
	reflection += vec3(0.24, 0.43, 0.74) * sky * (glass + 0.34 * paint);
	vec3 l = normalize((VIEW_MATRIX * vec4(lamp_dir, 0.0)).xyz);
	float lit = clamp(dot(n, l) * 0.5 + 0.5, 0.0, 1.0);
	EMISSION = c * (0.10 + lamp_col * (0.18 + 0.82 * lit * lit)) * (1.0 - lamp);
	EMISSION += c * moving_light(at, (INV_VIEW_MATRIX * vec4(n, 0.0)).xyz) * (1.0 - lamp);
	EMISSION += reflection * mirror * 2.4 * (1.0 - lamp);
	EMISSION += lamp_col * pow(clamp(dot(n, normalize(l + VIEW)), 0.0, 1.0), 60.0) * highlight * 1.6;
	float red = step(COLOR.g + 0.2, COLOR.r) * step(0.6, COLOR.a), blue = step(COLOR.r + 0.2, COLOR.b) * step(0.6, COLOR.a);
	EMISSION += lamp * own * mix(lights * 1.7 + 0.15, 0.25 + dot(siren, vec2(red, blue)) * 5.0, max(red, blue));
	EMISSION += vec3(1.0, 0.72, 0.25) * want * (0.12 + edge) * (0.55 + 0.45 * sin(TIME * 3.2));
	ALBEDO = c * (1.0 - lamp);
	ROUGHNESS = 1.0;
}
void light() {
	float n = dot(NORMAL, LIGHT) * 0.5 + 0.5;
	DIFFUSE_LIGHT += n * n * ATTENUATION * LIGHT_COLOR / PI;
	SPECULAR_LIGHT += pow(clamp(dot(NORMAL, normalize(LIGHT + VIEW)), 0.0, 1.0), 60.0) * highlight * ATTENUATION * LIGHT_COLOR;
}
