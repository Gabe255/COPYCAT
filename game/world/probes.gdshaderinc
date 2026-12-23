// Light measured at the places people can be: six pictures side by side (from +x -x +y -y +z -z), the street above, the roofs below.
global uniform sampler2D probes : filter_linear, repeat_disable;
global uniform sampler2D probes_day : filter_linear, repeat_disable;       // the same places at noon; how much of it is sun in the alpha
#include "res://world/day.gdshaderinc"
global uniform vec4 probe_box;                 // the part of the city it covers: x, z, width, depth. No width: nowhere in particular, a plain studio
varying vec3 probe_at;
vec3 probe_spot(vec3 feet, vec3 p) {
	if (probe_box.z < 1.0) {
		return vec3(0.0);
	}
	vec2 half_step = vec2(1.0) / probe_box.zw;
	vec2 uv = clamp((p.xz - probe_box.xy) / probe_box.zw, half_step, 1.0 - half_step);
	vec2 mid = clamp((feet.xz - probe_box.xy) / probe_box.zw, half_step, 1.0 - half_step);
	float low = textureLod(probes, vec2(mid.x / 6.0, mid.y * 0.5), 0.0).a * 60.0 - 10.0, high = textureLod(probes, vec2(mid.x / 6.0, mid.y * 0.5 + 0.5), 0.0).a * 60.0 - 10.0;
	return vec3(uv, step(0.6, (feet.y - low) / max(high - low, 1.5)) * 0.5);
}
vec3 probe_look(vec2 uv) {
	vec3 c = textureLod(probes, uv, 0.0).rgb;
	if (day.a > 0.99) {
		return c * c * 6.0;
	}
	return c * c * 6.0 * lamps(probe_box.xy + fract(uv * vec2(6.0, 2.0)) * probe_box.zw, uv.y < 0.5 ? 0.0 : 9.0) + daylight(textureLod(probes_day, uv, 0.0));
}
vec3 probe_side(float side) {
	return probe_look(vec2((probe_at.x + side) / 6.0, probe_at.y * 0.5 + probe_at.z));
}
vec3 probe_light(vec3 n) {
	if (probe_box.z < 1.0) {
		return mix(vec3(0.62, 0.54, 0.60), vec3(1.65, 1.56, 1.52), n.y * 0.5 + 0.5);
	}
	vec3 k = n * n;
	return k.x * probe_side(n.x < 0.0 ? 1.0 : 0.0) + k.y * probe_side(n.y < 0.0 ? 3.0 : 2.0) + k.z * probe_side(n.z < 0.0 ? 5.0 : 4.0);
}
// What even black paint gives back of the light around it. For walls and things: p is the spot, n the way it faces, to the eye.
vec3 probe_sheen(vec3 p, vec3 n, vec3 from) {
	if (probe_box.z < 1.0) {
		return vec3(0.0);
	}
	vec3 r = reflect(-from, n), k = abs(r);
	float side = k.x > k.y && k.x > k.z ? (r.x < 0.0 ? 1.0 : 0.0) : k.y > k.z ? (r.y < 0.0 ? 3.0 : 2.0) : (r.z < 0.0 ? 5.0 : 4.0);
	vec2 uv = clamp((p.xz + n.xz * 0.6 - probe_box.xy) / probe_box.zw, vec2(1.0) / probe_box.zw, 1.0 - vec2(1.0) / probe_box.zw);
	vec3 seen;
	if (day.a > 0.99) {
		seen = probe_look(vec2((uv.x + side) / 6.0, uv.y * 0.5));
	} else {                                   // by day the sides differ so much that where one turns into the next has to be soft
		vec3 w = k * k;
		w *= w;
		w /= w.x + w.y + w.z;
		seen = w.x * probe_look(vec2((uv.x + (r.x < 0.0 ? 1.0 : 0.0)) / 6.0, uv.y * 0.5)) + w.y * probe_look(vec2((uv.x + (r.y < 0.0 ? 3.0 : 2.0)) / 6.0, uv.y * 0.5)) + w.z * probe_look(vec2((uv.x + (r.z < 0.0 ? 5.0 : 4.0)) / 6.0, uv.y * 0.5));
	}
	return seen * (0.040 + 0.20 * pow(1.0 - clamp(dot(n, from), 0.0, 1.0), 4.0));
}
