// City night: violet haze at the horizon, a few stars, soft clouds lit from below.
shader_type sky;
float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float noise(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}
void sky() {
	float h = clamp(EYEDIR.y, 0.0, 1.0);
	vec3 c = mix(vec3(0.115, 0.050, 0.150), vec3(0.012, 0.012, 0.042), pow(h, 0.42));
	c += vec3(0.16, 0.055, 0.035) * exp(-h * 9.0);
	vec2 q = EYEDIR.xz / (h + 0.18);
	float cl = noise(q * 1.3) * 0.6 + noise(q * 2.9 + 4.0) * 0.3 + noise(q * 6.1) * 0.1;
	c = mix(c, vec3(0.105, 0.050, 0.125), smoothstep(0.48, 0.85, cl) * 0.55 * smoothstep(0.02, 0.3, h));
	vec2 g = EYEDIR.xz / (1.0 + h) * 150.0;
	float s = hash(floor(g));
	c += vec3(0.8, 0.85, 1.0) * step(0.996, s) * smoothstep(0.35, 0.0, length(fract(g) - 0.5)) * smoothstep(0.2, 0.6, h) * 0.7;
	COLOR = c;
}
