// Guns: baked paint, wear and grain, lit by the same measured light as the people holding them. Vertex colour: roughness, metal, glow.
shader_type spatial;
render_mode unshaded, cull_back;
uniform sampler2D tex : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D env : source_color, filter_linear_mipmap, repeat_enable;
uniform vec3 lamp_dir = vec3(0.3, 0.8, 0.5);
uniform vec3 lamp_col = vec3(1.0);
uniform float want = 0.0;
varying vec3 at;
varying vec3 way;
#include "res://world/probes.gdshaderinc"
#include "res://world/pops.gdshaderinc"
void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	way = mat3(MODEL_MATRIX) * NORMAL;
	probe_at = probe_spot(MODEL_MATRIX[3].xyz - vec3(0.0, 1.2, 0.0), at);
}
void fragment() {
	vec3 n = normalize(way), eye = normalize(CAMERA_POSITION_WORLD - at), paint = texture(tex, UV).rgb;
	float rough = COLOR.r, metal = COLOR.g, glow = COLOR.b;
	vec3 r = reflect(-eye, n), l = normalize(lamp_dir), h = normalize(l + eye);
	vec3 f0 = mix(vec3(0.035), paint * 0.9 + 0.012, metal);
	float rim = pow(1.0 - clamp(dot(n, eye), 0.0, 1.0), 5.0);
	vec3 shine = f0 + (max(vec3(1.0 - rough), f0) - f0) * rim;
	vec3 all = probe_light(n), mirror = probe_light(r);
	vec3 street = textureLod(env, vec2(atan(r.x, -r.z) / TAU + 0.5, 0.5 - asin(clamp(r.y, -1.0, 1.0)) / PI), rough * 5.0).rgb;
	float tight = exp2(9.0 - 8.0 * rough);
	vec3 c = paint * (1.0 - metal * 0.75) * (all + lamp_col * max(dot(n, l), 0.0) * 0.55 + moving_light(at, n));
	float sky = mix(0.12, 1.0, smoothstep(-0.25, 0.75, r.y));                       // the ground gives back little, what is overhead a lot
	c += shine * (mirror * sky + street * (1.5 - rough) * dot(mirror, vec3(0.33)));
	c += shine * lamp_col * pow(max(dot(n, h), 0.0), tight) * (1.2 + 1.6 * metal) * (1.0 - rough * 0.6);
	ALBEDO = mix(c, paint * 2.4, glow) + vec3(1.0, 0.72, 0.25) * want * (0.12 + rim) * (0.55 + 0.45 * sin(TIME * 3.2));
}
