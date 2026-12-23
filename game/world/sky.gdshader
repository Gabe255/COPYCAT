// City night: a warm glow the streets throw up, big clouds lit from below, a moon and a few stars.
shader_type sky;
global uniform vec4 day;
global uniform vec4 sunny;
const vec3 SUN = vec3(0.38, 0.70, 0.60);
const vec3 MOON = vec3(-0.52, 0.46, -0.72);
float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float noise(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}
float puffs(vec2 q) {
	return noise(q) * 0.52 + noise(q * 2.1 + 4.0) * 0.27 + noise(q * 4.3 + 9.0) * 0.14 + noise(q * 8.9) * 0.07;
}
void sky() {
	float h = clamp(EYEDIR.y, 0.0, 1.0);
	vec3 c = mix(vec3(0.150, 0.062, 0.190), vec3(0.014, 0.026, 0.092), pow(h, 0.45));
	c += vec3(0.47, 0.155, 0.06) * exp(-h * 8.0);
	float near = max(dot(EYEDIR, normalize(MOON)), 0.0);
	vec2 g = EYEDIR.xz / (1.0 + h) * 150.0;
	c += vec3(0.8, 0.85, 1.0) * step(0.9955, hash(floor(g))) * smoothstep(0.35, 0.0, length(fract(g) - 0.5)) * smoothstep(0.15, 0.5, h) * 0.8;
	c += vec3(0.95, 0.92, 1.05) * smoothstep(0.99905, 0.99925, near) * (0.75 + 0.35 * noise(EYEDIR.xy * 90.0));
	c += vec3(0.16, 0.17, 0.30) * pow(near, 60.0) + vec3(0.05, 0.05, 0.10) * pow(near, 8.0);
	if (!AT_CUBEMAP_PASS) {
		vec2 q = EYEDIR.xz / (h + 0.22) * 0.95 + vec2(TIME * 0.0035, 0.0);
		float body = puffs(q);
		float thick = smoothstep(0.46, 0.72, body) * smoothstep(0.0, 0.16, h);
		float rim = clamp((body - puffs(q + MOON.xz * 0.16)) * 3.2 + 0.35, 0.0, 1.0);            // the side the moon catches
		vec3 under = mix(vec3(0.200, 0.080, 0.165), vec3(0.055, 0.040, 0.120), smoothstep(0.0, 0.7, h));
		c = mix(c, under + vec3(0.075, 0.085, 0.165) * rim * (0.6 + 1.8 * pow(near, 6.0)), thick * 0.88);
	}
	if (day.a < 0.99) {
		float up = pow(h, 0.55), sun = max(dot(EYEDIR, normalize(SUN)), 0.0), wet = 1.0 - smoothstep(0.0, 0.25, sunny.r / max(day.b, 0.05));
		vec3 noon = mix(vec3(0.62, 0.78, 0.94), vec3(0.12, 0.34, 0.80), up) * day.rgb + sunny.rgb * (vec3(0.30, 0.24, 0.18) * exp(-h * 6.0) + pow(sun, 24.0) * 0.35 + smoothstep(0.9988, 0.9994, sun) * 3.0);
		noon = mix(noon, vec3(0.56, 0.60, 0.66) * day.rgb, wet * 0.85);
		vec2 q = EYEDIR.xz / (h + 0.22) * 0.95 + vec2(TIME * 0.0035, 0.0);
		float body = puffs(q), thick = smoothstep(mix(0.52, 0.30, wet), mix(0.70, 0.55, wet), body) * smoothstep(0.0, 0.16, h);
		float rim = clamp((body - puffs(q + SUN.xz * 0.16)) * 3.2 + 0.55, 0.0, 1.0);
		noon = mix(noon, mix(vec3(0.66, 0.70, 0.78) * day.rgb, vec3(0.75) * day.rgb + sunny.rgb * 0.65, rim), thick * 0.9);
		c = c * day.a + noon;
	}
	COLOR = c;
}
