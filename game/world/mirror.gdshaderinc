// What a wet or shiny flat thing shows: the picture already on screen where the ray lands on it, the street panorama where it does not.
global uniform float shine;                          // 0 panorama only (weak phones), 1 full reflections
uniform sampler2D env : source_color, filter_linear_mipmap, repeat_enable;
#include "res://world/day.gdshaderinc"
uniform sampler2D seen : hint_screen_texture, filter_linear, repeat_disable;
uniform sampler2D deep : hint_depth_texture, filter_nearest, repeat_disable;

float hash21(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}
float hills(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash21(i), hash21(i + vec2(1, 0)), f.x), mix(hash21(i + vec2(0, 1)), hash21(i + vec2(1, 1)), f.x), f.y);
}
float depth_at(vec2 uv, mat4 inv) {
	vec4 v = inv * vec4(vec3(uv, textureLod(deep, uv, 0.0).r) * 2.0 - 1.0, 1.0);
	return -v.z / v.w;
}
vec3 mirror(vec3 at, vec3 ray, mat4 proj, mat4 inv, mat4 inv_view, vec2 pixel, float smear) {
	vec3 w = (inv_view * vec4(ray, 0.0)).xyz;
	vec3 sky = seen_at(env, vec2(atan(w.x, -w.z) / TAU + 0.5, 0.5 - asin(clamp(w.y, -1.0, 1.0)) / PI), 1.0) * 0.8;
	if (shine < 0.5) {
		return sky;
	}
	float t = 0.35 * (0.7 + 0.6 * hash21(pixel)), last = 0.0;
	for (int i = 0; i < 17; i++) {
		vec3 q = at + ray * t;
		vec4 c = proj * vec4(q, 1.0);
		vec2 uv = c.xy / c.w * 0.5 + 0.5;
		if (c.w <= 0.0 || uv.x < 0.0 || uv.x > 1.0 || uv.y < 0.0 || uv.y > 1.0) {
			break;
		}
		float gap = -q.z - depth_at(uv, inv);
		if (gap > 0.0 && gap < 0.5 + (t - last) * 1.6) {
			float a = last, b = t;
			for (int k = 0; k < 4; k++) {                    // walk back to where it really touched
				float m = (a + b) * 0.5;
				vec3 qm = at + ray * m;
				vec4 cm = proj * vec4(qm, 1.0);
				uv = cm.xy / cm.w * 0.5 + 0.5;
				if (-qm.z > depth_at(uv, inv)) { b = m; } else { a = m; }
			}
			vec2 e = smoothstep(vec2(0.0), vec2(0.10), uv) * smoothstep(vec2(0.0), vec2(0.10), 1.0 - uv);
			vec3 hit = vec3(0.0);
			for (int k = -1; k <= 1; k++) {                  // wet ground smears a reflection up and down
				hit += (k == 0 ? 0.5 : 0.25) * min(textureLod(seen, uv + vec2(0.0, float(k) * smear), 0.0).rgb, vec3(2.0));
			}
			return mix(sky, hit, e.x * e.y);
		}
		last = t;
		t *= 1.42;
	}
	return sky;
}
