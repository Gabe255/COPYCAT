// Window panes: the room behind, and the street standing in the glass.
shader_type spatial;
render_mode unshaded, cull_back;
uniform sampler2D tex : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D env : source_color, filter_linear_mipmap, repeat_enable;
#include "res://world/day.gdshaderinc"
varying vec3 at;
varying vec4 noon;
void vertex() {
	noon = noon_of(CUSTOM0.xy);
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}
void fragment() {
	vec3 n = normalize(cross(dFdx(at), dFdy(at)));
	vec3 eye = normalize(at - CAMERA_POSITION_WORLD);
	n *= -sign(dot(n, eye));
	n = normalize(n + (fract(sin(floor(at.x * 0.7) * 12.9 + floor(at.y * 0.6) * 78.2 + floor(at.z * 0.7) * 37.7) * 4375.5) - 0.5) * vec3(0.018, 0.025, 0.018));      // no two panes hang quite straight
	vec3 r = reflect(eye, n);
	vec3 seen = seen_at(env, vec2(atan(r.x, -r.z) / TAU + 0.5, 0.5 - asin(clamp(r.y, -1.0, 1.0)) / PI), 1.0);
	// Keep the shop visible head-on and pick up more skyline at grazing angles.
	seen *= mix(vec3(0.72, 0.78, 0.92), vec3(1.06, 1.12, 1.18), smoothstep(-0.12, 0.24, r.y));
	float glance = pow(1.0 - clamp(dot(n, -eye), 0.0, 1.0), 3.0);
	ALBEDO = texture(tex, UV).rgb * (COLOR.rgb * COLOR.rgb * 6.0 * day.a + daylight(noon)) * (1.0 - glance * 0.7) + seen * mix(0.21, 0.96, glance);
}
