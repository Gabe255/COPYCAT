// Characters: soft two-step cartoon light with a cool rim, on top of the painted texture.
shader_type spatial;
render_mode cull_back;
uniform sampler2D tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float gloss = 0.0;
uniform vec3 tint : source_color = vec3(1.0);
uniform vec3 lamp_dir = vec3(0.0, 1.0, 0.0);      // light borrowed from the nearest street lamps, for everyone but Miles
uniform vec3 lamp_col = vec3(0.0);
uniform float shift = 0.0;                        // 0 himself, 1 torn between two shapes
uniform vec3 loose = vec3(0.0);                   // how far the jaw hangs, or the hair is flung
uniform float eye = 0.0;                          // this is an eyeball: what follows is only for those
uniform sampler2D skin : source_color, filter_linear;
uniform float lid = 0.0;                          // 1 shut
uniform vec2 gaze = vec2(0.0);
uniform float want = 0.0;                         // worth stealing: a slow gold shimmer
global uniform vec4 key;                          // a film light in close-ups: towards it, and how strong
varying float band;
varying vec3 at;
#include "res://world/party.gdshaderinc"
#include "res://world/pops.gdshaderinc"
void vertex() {
	VERTEX += loose * (1.0 - COLOR.a);
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	band = fract(sin(floor(VERTEX.y * 22.0) * 12.9898 + floor(TIME * 24.0) * 4.1) * 43758.5453);
	VERTEX.x += (band - 0.5) * 0.34 * shift;
	VERTEX.z += (fract(band * 7.0) - 0.5) * 0.20 * shift;
}
float steps(float n) {
	return 0.22 + 0.46 * smoothstep(0.36, 0.56, n) + 0.32 * smoothstep(0.66, 0.92, n);
}
void fragment() {
	if (eye > 0.5) {
		float edge_at = mix(-0.35, 1.0, lid) - UV.y;
		ALBEDO = mix(texture(tex, UV + gaze).rgb, texture(skin, COLOR.rg).rgb * smoothstep(0.02, 0.10, edge_at), step(0.0, edge_at)) * tint;
	} else {
		ALBEDO = (UV.x > 1.5 ? vec3(1.0) : texture(tex, UV).rgb) * COLOR.rgb * tint;       // the mouth is plain colour
	}
	float edge = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.5);
	EMISSION = ALBEDO * 0.10 + vec3(0.30, 0.22, 0.52) * edge * 0.28;
	EMISSION += ALBEDO * lamp_col * steps(dot(NORMAL, normalize((VIEW_MATRIX * vec4(lamp_dir, 0.0)).xyz)) * 0.5 + 0.5);
	EMISSION += ALBEDO * vec3(1.0, 0.87, 0.74) * key.w * steps(dot(NORMAL, normalize((VIEW_MATRIX * vec4(key.xyz, 0.0)).xyz)) * 0.5 + 0.5);
	EMISSION += ALBEDO * (party_light(at) * 0.9 + moving_light(at, (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz) * 0.8);
	EMISSION += vec3(1.0, 0.72, 0.25) * want * (0.10 + edge) * (0.55 + 0.45 * sin(TIME * 3.2));
	vec3 torn = band > 0.5 ? vec3(0.55, 0.16, 1.0) : vec3(0.10, 0.85, 1.0);
	EMISSION = mix(EMISSION, torn * 1.5, shift * 0.8 * step(0.25, fract(band * 3.0)));
	ALBEDO = mix(ALBEDO, vec3(0.05), shift * 0.7);
	ROUGHNESS = 1.0;
}
void light() {
	float n = dot(NORMAL, LIGHT) * 0.5 + 0.5;
	DIFFUSE_LIGHT += steps(n) * ATTENUATION * LIGHT_COLOR / PI;
	if (gloss > 0.0) {
		SPECULAR_LIGHT += pow(clamp(dot(NORMAL, normalize(LIGHT + VIEW)), 0.0, 1.0), 28.0) * gloss * ATTENUATION * LIGHT_COLOR;
	}
}
