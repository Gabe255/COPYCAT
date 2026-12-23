// What is showing at the drive-in: four shots from two old pictures, scratches and all. Or, once, something else.
shader_type spatial;
render_mode unshaded, fog_disabled;
uniform sampler2D tex : source_color, repeat_disable, filter_linear_mipmap;
uniform sampler2D found : source_color, repeat_disable, filter_linear_mipmap;      // what was on the tin
uniform float tonight = 0.0;
uniform float wide = 0.0;               // a whole picture, not a face
float hash(float n) { return fract(sin(n * 127.1) * 43758.5453); }
void fragment() {
	float f = floor(TIME * 12.0), shot = floor(TIME / 6.5), in_ = fract(TIME / 6.5);
	vec2 uv = (UV - 0.5) * (0.97 - 0.05 * in_) + 0.5 + vec2(hash(f) - 0.5, hash(f + 7.0) - 0.5) * vec2(0.0012, 0.0024);
	float n = mod(shot * 3.0 + floor(shot / 4.0), 4.0);
	vec3 c = texture(tex, (clamp(uv, 0.002, 0.998) + vec2(mod(n, 2.0), floor(n / 2.0))) * 0.5).rgb * vec3(1.0, 0.95, 0.84);
	vec3 him = texture(found, clamp((uv - 0.5) * vec2(2.08, 1.0) * 0.86 + 0.5, 0.0, 1.0)).rgb * step(abs(uv.x - 0.5), 0.27);
	him = mix(him, mix(texture(found, uv).rgb, vec3(dot(texture(found, uv).rgb, vec3(0.33))), 0.55) * 1.25, wide);
	c = mix(c, him * vec3(1.05, 1.0, 0.92) + 0.02, tonight);
	c *= 0.90 + 0.10 * hash(f + 3.0);
	c += step(0.985, hash(floor(uv.x * 420.0) + f * 3.0)) * step(0.7, hash(f + 11.0)) * 0.16;                 // scratches
	c *= smoothstep(0.0, 0.03, in_) * smoothstep(1.0, 0.985, in_) * (1.0 - tonight) + tonight;
	c *= 1.0 - 0.35 * dot(UV - 0.5, UV - 0.5) * 2.0;
	ALBEDO = c * 1.18;
}
