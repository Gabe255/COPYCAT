// A shop window with a shop behind it: the picture slides as you walk past, the way a real room would, and the street stands in the glass.
shader_type spatial;
render_mode unshaded, cull_back;
uniform sampler2D tex : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D env : source_color, filter_linear_mipmap, repeat_enable;
#include "res://world/day.gdshaderinc"
const vec2 ROOM = vec2(6.4, 3.2);       // how much of it the photograph shows, from
const float BACK = 8.5;                 // this far in front
varying vec3 at;
void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}
void fragment() {
	vec3 n = normalize(cross(dFdx(at), dFdy(at)));
	vec3 eye = normalize(at - CAMERA_POSITION_WORLD);
	n *= -sign(dot(n, eye));
	float which = floor(UV.y), into = max(-dot(eye, n), 0.18), deep = 2.6;
	vec2 look = vec2(dot(eye, cross(vec3(0.0, 1.0, 0.0), n)), -eye.y) / into;
	vec2 uv = 0.5 + ((vec2(UV.x, UV.y - which) - 0.5) * ROOM + look * deep) * (BACK / (BACK + deep)) / ROOM;
	uv.x = 1.0 - abs(mod(uv.x, 2.0) - 1.0);                                             // wide shops are two of them, back to back
	uv = clamp(uv, vec2(0.006, 0.01), vec2(0.994, 0.99));
	vec3 room = texture(tex, (uv + vec2(mod(which, 2.0), floor(which * 0.5))) * vec2(0.5, 0.25)).rgb;
	vec3 r = reflect(eye, n);
	vec3 seen = seen_at(env, vec2(atan(r.x, -r.z) / TAU + 0.5, 0.5 - asin(clamp(r.y, -1.0, 1.0)) / PI), 1.0);
	// Keep the shop visible head-on and pick up more skyline at grazing angles.
	seen *= mix(vec3(0.72, 0.78, 0.92), vec3(1.06, 1.12, 1.18), smoothstep(-0.12, 0.24, r.y));
	float glance = pow(1.0 - clamp(-dot(eye, n), 0.0, 1.0), 3.0);
	ALBEDO = room * mix(0.62, 1.12, day.a) * (1.0 - glance * 0.7) + seen * mix(0.14, 0.92, glance);
}
