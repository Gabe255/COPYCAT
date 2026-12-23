// Ground after rain: baked light like everything else, plus puddles that hold the neon.
shader_type spatial;
render_mode unshaded, cull_back, depth_draw_always;
uniform sampler2D tex : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform float wet = 1.0;
#include "res://world/mirror.gdshaderinc"
#include "res://world/pops.gdshaderinc"
varying vec3 at;
varying vec4 noon;
void vertex() {
	noon = noon_of(CUSTOM0.xy);
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}
void fragment() {
	vec3 paint = texture(tex, UV).rgb;
	vec3 base = paint * (COLOR.rgb * COLOR.rgb * 6.0 * day.a + daylight(noon) + moving_light(at, vec3(0.0, 1.0, 0.0)) * 1.3);
	float far = -VERTEX.z;
	vec3 flat_n = normalize(cross(dFdx(VERTEX), dFdy(VERTEX)));      // the map carries no normals
	flat_n *= -sign(dot(flat_n, VERTEX));
	float up = (INV_VIEW_MATRIX * vec4(flat_n, 0.0)).y;
	float pool = smoothstep(0.40, 0.63, hills(at.xz * 0.33) * 0.7 + hills(at.xz * 1.1 + 7.0) * 0.3);
	float damp = mix(0.31, 1.0, pool) * wet * sunny.a * smoothstep(0.7, 0.95, up);
	vec2 grit = (vec2(hills(at.xz * 9.0), hills(at.xz * 9.0 + 31.0)) - 0.5) * mix(0.058, 0.007, pool) / (1.0 + far * 0.05);
	vec3 n = normalize(flat_n + (VIEW_MATRIX * vec4(grit.x, 0.0, grit.y, 0.0)).xyz);
	vec3 eye = normalize(VERTEX);
	float glance = pow(1.0 - clamp(dot(n, -eye), 0.0, 1.0), 3.0);
	vec3 r = mirror(VERTEX, reflect(eye, n), PROJECTION_MATRIX, INV_PROJECTION_MATRIX, INV_VIEW_MATRIX, FRAGCOORD.xy, mix(0.009, 0.0015, pool));
	// Let bright signs carry through the rough asphalt between clear puddles.
	float neon = smoothstep(0.45, 1.35, max(r.r, max(r.g, r.b)));
	float reflectance = mix(0.09 + 0.12 * pool, 0.94, glance);
	ALBEDO = base * (1.0 - 0.52 * damp) + r * damp * (reflectance + 0.18 * neon);
}
