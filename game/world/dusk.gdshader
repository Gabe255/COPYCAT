// Miami just after the sun has gone: fire along the bay, pink over the hotels, blue coming up out of the sea.
shader_type sky;
uniform vec3 SUN = vec3(-0.965, 0.035, 0.225);
uniform vec3 low_far = vec3(0.36, 0.17, 0.42);
uniform vec3 low_sun = vec3(1.05, 0.34, 0.16);
uniform vec3 mid_far = vec3(0.24, 0.16, 0.46);
uniform vec3 mid_sun = vec3(0.72, 0.20, 0.36);
uniform vec3 high = vec3(0.075, 0.085, 0.300);
uniform vec3 shade = vec3(0.30, 0.15, 0.36);
uniform vec3 lit_far = vec3(0.95, 0.40, 0.42);
uniform vec3 lit_sun = vec3(1.25, 0.52, 0.24);
uniform float stars = 1.0;
float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float noise(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}
float puffs(vec2 q) {
	return noise(q) * 0.52 + noise(q * 2.1 + 4.0) * 0.27 + noise(q * 4.3 + 9.0) * 0.14 + noise(q * 8.9) * 0.07;
}
void sky() {
	float h = clamp(EYEDIR.y, 0.0, 1.0), near = max(dot(EYEDIR, normalize(SUN)), 0.0), west = 0.5 + 0.5 * dot(normalize(EYEDIR.xz + 1e-4), normalize(SUN.xz));
	vec3 low = mix(low_far, low_sun, pow(west, 2.2)), mid = mix(mid_far, mid_sun, west);
	vec3 c = mix(low, mid, smoothstep(0.0, 0.20, h));
	c = mix(c, high, smoothstep(0.10, 0.75, h));
	c += vec3(1.0, 0.45, 0.14) * (pow(near, 9.0) * 0.45 + pow(near, 90.0) * 0.9) + vec3(1.6, 1.0, 0.5) * smoothstep(0.99925, 0.99945, near);
	vec2 g = EYEDIR.xz / (1.0 + h) * 150.0;
	c += vec3(0.8, 0.85, 1.0) * step(0.997, hash(floor(g))) * smoothstep(0.35, 0.0, length(fract(g) - 0.5)) * smoothstep(0.35, 0.8, h) * 0.6 * stars;
	if (!AT_CUBEMAP_PASS) {
		vec2 q = EYEDIR.xz / (h + 0.16) * vec2(0.55, 0.9) + vec2(TIME * 0.003, 0.0);
		float body = puffs(q), thick = smoothstep(0.47, 0.70, body) * smoothstep(0.01, 0.12, h);
		float rim = clamp((body - puffs(q + SUN.xz * 0.20)) * 3.6 + 0.40, 0.0, 1.0);                 // lit from below, from the west
		vec3 cloud = mix(shade, mix(lit_far, lit_sun, west), rim);
		c = mix(c, mix(cloud, high * 1.6 + vec3(0.16, 0.06, 0.12) * rim, smoothstep(0.25, 0.85, h)), thick * 0.86);
	}
	COLOR = c;
}
