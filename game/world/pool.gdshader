// A lit pool: light bending on the tiles, the evening on top.
shader_type spatial;
render_mode unshaded, cull_back, depth_draw_always;
#include "res://world/mirror.gdshaderinc"
varying vec3 at;
void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}
void fragment() {
	vec2 p = at.xz * 1.3;
	float a = hills(p + TIME * 0.35), b = hills(p * 1.7 - TIME * 0.28 + a), web = pow(1.0 - abs(a - b), 9.0);
	vec2 slope = vec2(a - 0.5, b - 0.5) * 0.10;
	vec2 tile = abs(fract(at.xz * 2.0 + slope * 1.5) - 0.5);
	vec3 n = normalize((VIEW_MATRIX * vec4(-slope.x, 1.0, -slope.y, 0.0)).xyz), eye = normalize(VERTEX);
	float glance = pow(1.0 - clamp(dot(n, -eye), 0.0, 1.0), 4.0);
	vec3 c = mix(vec3(0.02, 0.42, 0.56), vec3(0.06, 0.62, 0.70), web) * (1.0 - 0.22 * step(0.46, max(tile.x, tile.y))) + vec3(0.35, 0.75, 0.70) * web * 0.35;
	ALBEDO = c * (1.0 - 0.6 * glance) + mirror(VERTEX, reflect(eye, n), PROJECTION_MATRIX, INV_PROJECTION_MATRIX, INV_VIEW_MATRIX, FRAGCOORD.xy, 0.008) * mix(0.10, 1.0, glance);
}
