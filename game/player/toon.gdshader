// Characters: soft two-step cartoon light with a cool rim, on top of the painted texture.
shader_type spatial;
render_mode cull_back;
uniform sampler2D tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float gloss = 0.0;
varying vec3 rim_tint;
void fragment() {
	ALBEDO = texture(tex, UV).rgb * COLOR.rgb;
	float edge = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.5);
	EMISSION = ALBEDO * 0.10 + vec3(0.30, 0.22, 0.52) * edge * 0.28;
	ROUGHNESS = 1.0;
}
void light() {
	float n = dot(NORMAL, LIGHT) * 0.5 + 0.5;
	float k = 0.22 + 0.46 * smoothstep(0.36, 0.56, n) + 0.32 * smoothstep(0.66, 0.92, n);
	DIFFUSE_LIGHT += k * ATTENUATION * LIGHT_COLOR / PI;
	if (gloss > 0.0) {
		SPECULAR_LIGHT += pow(clamp(dot(NORMAL, normalize(LIGHT + VIEW)), 0.0, 1.0), 28.0) * gloss * ATTENUATION * LIGHT_COLOR;
	}
}
