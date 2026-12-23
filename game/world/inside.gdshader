// A room and what is in it: paint in vertex colour, light in a map of its own (or already in the paint), and the room standing in whatever is shiny.
shader_type spatial;
render_mode unshaded, cull_back;
uniform sampler2D light : filter_linear, repeat_disable;
uniform sampler2D env : source_color, filter_linear_mipmap, repeat_enable;
uniform float clear = 0.0;                        // it is glass
uniform float want = 0.0;                         // worth stealing: a slow gold shimmer
global uniform float dim;                         // lights out
global uniform float alarm;
varying vec3 at;
varying vec3 way;
#include "res://world/party.gdshaderinc"
#include "res://world/pops.gdshaderinc"
void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	way = (MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz;
}
void fragment() {
	vec3 n = normalize(way), eye = normalize(at - CAMERA_POSITION_WORLD), l = texture(light, UV).rgb;
	vec3 paint = COLOR.rgb * COLOR.rgb * 6.0;
	vec3 r = reflect(eye, n);
	float gloss = 1.0 - COLOR.a, glance = pow(1.0 - clamp(-dot(eye, n), 0.0, 1.0), 4.0);
	vec3 seen = textureLod(env, vec2(atan(r.x, -r.z) / TAU + 0.5, 0.5 - asin(clamp(r.y, -1.0, 1.0)) / PI), (1.0 - gloss) * 4.0).rgb;
	vec3 lit = paint * l * l * 4.0 + paint * moving_light(at, n) + seen * gloss * mix(0.10, 0.75, glance);
	lit *= mix(vec3(1.0), vec3(0.15, 0.18, 0.34), dim);
	lit *= mix(vec3(1.0), vec3(1.55, 0.36, 0.34), alarm * (0.5 + 0.5 * sin(TIME * 7.0)));
	lit += vec3(1.0, 0.72, 0.25) * want * (0.10 + pow(1.0 - clamp(-dot(eye, n), 0.0, 1.0), 2.5)) * (0.55 + 0.45 * sin(TIME * 3.2));
	ALBEDO = lit;
	ALPHA = clear > 0.0 ? 0.10 + 0.55 * glance : 1.0;
}
