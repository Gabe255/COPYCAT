// The harbour at night: slow swell, the city lying broken on top of it.
shader_type spatial;
render_mode unshaded, cull_back, depth_draw_always;
#include "res://world/mirror.gdshaderinc"
uniform vec3 body : source_color = vec3(0.10, 0.14, 0.21);
varying vec3 at;
void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}
float swell(vec2 p) {
	return hills(p * vec2(0.55, 0.9) + vec2(TIME * 0.22, TIME * 0.12)) + 0.5 * hills(p * vec2(1.7, 2.4) - vec2(TIME * 0.3, TIME * 0.42)) + 0.22 * hills(p * 5.5 + TIME * 0.9);
}
void fragment() {
	float far = -VERTEX.z;
	vec2 e = vec2(0.12, 0.0);
	float h = swell(at.xz);
	vec2 slope = vec2(swell(at.xz + e.xy) - h, swell(at.xz + e.yx) - h) / e.x * 0.11 / (1.0 + far * 0.03);
	vec3 n = normalize((VIEW_MATRIX * vec4(-slope.x, 1.0, -slope.y, 0.0)).xyz);
	vec3 eye = normalize(VERTEX);
	float glance = pow(1.0 - clamp(dot(n, -eye), 0.0, 1.0), 4.0);
	vec3 r = mirror(VERTEX, reflect(eye, n), PROJECTION_MATRIX, INV_PROJECTION_MATRIX, INV_VIEW_MATRIX, FRAGCOORD.xy, 0.01);
	ALBEDO = body * day.a + vec3(0.10, 0.24, 0.30) * (day.rgb + sunny.rgb * 0.6) + r * mix(0.12, 1.0, glance);
}
