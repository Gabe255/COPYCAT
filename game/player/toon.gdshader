// Characters: soft two-step cartoon light with colour picked up from the city.
shader_type spatial;
render_mode cull_back;
uniform sampler2D tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec4 street_tone = vec4(0.0);
uniform vec3 sky_dir = vec3(0.0, 1.0, 0.0);
uniform bool is_eye = false;
uniform bool is_hair = false;
uniform float gloss = 0.0;
uniform vec3 tint : source_color = vec3(1.0);
uniform vec3 lamp_dir = vec3(0.0, 1.0, 0.0);      // light borrowed from the nearest street lamps, for everyone but Miles
uniform vec3 lamp_col = vec3(0.0);
uniform float shift = 0.0;                        // 0 himself, 1 torn between two shapes
uniform float want = 0.0;                         // worth stealing: a slow gold shimmer
global uniform vec4 key;                          // a film light in close-ups: towards it, and how strong
varying float band;
varying vec3 at;
#include "res://world/party.gdshaderinc"
#include "res://world/pops.gdshaderinc"
void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	band = fract(sin(floor(VERTEX.y * 22.0) * 12.9898 + floor(TIME * 24.0) * 4.1) * 43758.5453);
	VERTEX.x += (band - 0.5) * 0.34 * shift;
	VERTEX.z += (fract(band * 7.0) - 0.5) * 0.20 * shift;
}
float steps(float n) {
	return 0.18 + 0.51 * smoothstep(0.27, 0.59, n) + 0.31 * smoothstep(0.68, 0.90, n);
}
void fragment() {
	ALBEDO = texture(tex, UV).rgb * COLOR.rgb * tint;
	float grazing = 1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	float edge = pow(grazing, 3.5);
	// Match the broad sky and reflected street colours without sampling a second texture.
	vec3 world_normal = mat3(INV_VIEW_MATRIX) * NORMAL;
	float sky = smoothstep(-0.48, 0.65, world_normal.y);
	vec3 fill = mix(vec3(0.105, 0.068, 0.085), vec3(0.22, 0.18, 0.18), sky);
	if (street_tone.a > 0.0) {
		vec3 warm = street_tone.rgb;
		float turn = dot(world_normal, sky_dir);
		float lit = smoothstep(-0.18, 0.58, turn);
		// Keep the soft shadow side cool. Wrap the city colour over rounded forms.
		vec3 bounce = mix(vec3(0.42, 0.47, 0.72), warm, lit);
		ALBEDO *= mix(vec3(0.82, 0.85, 0.92), vec3(1.0), lit);
		float roll = grazing * grazing;
		EMISSION = ALBEDO * (fill + bounce * (0.12 + 0.34 * lit) * street_tone.a);
		EMISSION += bounce * (0.05 + 0.16 * sky) * roll + warm * edge * lit * 0.52;
		if (is_eye) {
			float glint = dot(NORMAL, vec3(-0.18, 0.24, 0.954));
			EMISSION += vec3(1.0, 0.95, 0.85) * smoothstep(0.990, 0.999, glint);
		} else if (is_hair) {
			float sheen = smoothstep(0.18, 0.87, turn) * (1.0 - edge);
			EMISSION += bounce * (0.032 + 0.125 * sheen);
		} else if (gloss > 0.0) {
			// The metal surface stores silver or gold in linear vertex colour.
			ALBEDO = sqrt(COLOR.rgb) * tint;
			float strip = smoothstep(0.68, 0.93, dot(NORMAL, vec3(-0.32, 0.54, 0.78)));
			EMISSION = ALBEDO * (0.21 + 0.32 * sky + warm * strip);
		}
	} else {
		// Non-character props also use this shader.
		vec3 rim = mix(vec3(0.23, 0.22, 0.54), vec3(1.0, 0.58, 0.32), NORMAL.x * 0.5 + 0.5);
		EMISSION = ALBEDO * fill + rim * edge * (0.14 + 0.40 * sky);
	}
	EMISSION += ALBEDO * lamp_col * steps(dot(NORMAL, normalize((VIEW_MATRIX * vec4(lamp_dir, 0.0)).xyz)) * 0.5 + 0.5);
	EMISSION += ALBEDO * vec3(1.0, 0.87, 0.74) * key.w * steps(dot(NORMAL, normalize((VIEW_MATRIX * vec4(key.xyz, 0.0)).xyz)) * 0.5 + 0.5);
	EMISSION += ALBEDO * (party_light(at) * 0.9 + moving_light(at, world_normal) * 0.8);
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
