// Everything in the city: texture x baked light. The light lives in vertex colour as sqrt(light / 6).
shader_type spatial;
render_mode unshaded, cull_back;
uniform sampler2D tex : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
#include "res://world/party.gdshaderinc"
#include "res://world/pops.gdshaderinc"
#include "res://world/probes.gdshaderinc"
global uniform float dim;                          // the Lantern House with its fuse pulled
varying vec3 at;
varying vec4 noon;
void vertex() {
	noon = noon_of(CUSTOM0.xy);
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	probe_at = vec3(0.0);
}
void fragment() {
	vec3 paint = texture(tex, UV).rgb, eye = normalize(CAMERA_POSITION_WORLD - at), n = normalize(cross(dFdx(at), dFdy(at)));
	n *= sign(dot(n, eye));
	ALBEDO = paint * (COLOR.rgb * COLOR.rgb * 6.0 * lamps(at.xz, at.y) + daylight(noon)) + paint * (party_light(at) * 0.8 + moving_light(at, n)) + probe_sheen(at, n, eye);
	if (dim > 0.0 && at.x > 108.1 && at.x < 137.85 && abs(at.z) < 12.8 && at.y < 8.0) {
		ALBEDO *= mix(vec3(1.0), vec3(0.17, 0.20, 0.36), dim);
	}
	vec2 tile = floor(at.xz - vec2(12.53, -19.87));
	if (at.y > 17.47 && at.y < 17.51 && tile.x >= 0.0 && tile.x < 6.0 && tile.y >= 0.0 && tile.y < 6.0) {     // the dance floor lights up on the beat
		float beat = party[0].w;
		float lit = step(0.5, fract(sin(dot(tile + floor(beat) * vec2(3.1, 1.7), vec2(12.9898, 78.233))) * 43758.5453));
		ALBEDO *= mix(0.35, 2.4, lit * (1.0 - 0.6 * fract(beat)));
	}
}
