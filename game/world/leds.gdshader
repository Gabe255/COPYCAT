// A wall made of screens. Idle, it breathes. Then it has your face on it.
shader_type spatial;
render_mode unshaded, fog_disabled, cull_disabled;
uniform sampler2D tex : source_color;
uniform sampler2D face : source_color, repeat_disable, filter_linear_mipmap;
uniform float seen = 0.0;             // 0 nobody, 1 him, on every one of them
uniform float broken = 0.0;
varying vec3 at;
float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
void vertex() { at = VERTEX; }
void fragment() {
	vec2 cell = vec2(1.0, 3.0), uv = vec2(UV.x, UV.y) * cell, id = floor(uv) + floor(at.xz * 0.7) * 3.0;
	vec2 q = fract(uv);
	float wait = hash(id), on = smoothstep(wait, wait + 0.12, seen * 1.15);
	float wave = 0.5 + 0.5 * sin(TIME * 0.7 + at.x * 0.5 + at.z * 0.35 + at.y * 0.9);
	vec3 idle = mix(vec3(0.02, 0.05, 0.10), vec3(0.10, 0.28, 0.48), wave * wave) + vec3(0.3, 0.6, 0.9) * smoothstep(0.985, 1.0, sin(TIME * 0.9 + at.y * 1.4 + wait * 6.0)) * 0.4;
	float tear = step(0.93, hash(vec2(floor(q.y * 14.0), floor(TIME * 9.0) + wait * 40.0))) * 0.10;
	vec4 f = texture(face, clamp((q - 0.5) * vec2(1.0, 0.94) * 0.92 + 0.5 + vec2(tear, 0.0), 0.0, 1.0));
	vec3 him = mix(vec3(0.05, 0.09, 0.16), f.rgb, f.a) * vec3(0.86, 0.96, 1.12);
	vec3 c = mix(idle, him, on);
	c *= 0.84 + 0.16 * sin(UV.y * 900.0);
	c *= smoothstep(0.0, 0.012, q.x) * smoothstep(1.0, 0.988, q.x) * smoothstep(0.0, 0.02, q.y) * smoothstep(1.0, 0.98, q.y);
	c = mix(c, vec3(hash(q * 90.0 + TIME)) * 0.5, step(wait, broken));
	ALBEDO = c * 1.25;
}
