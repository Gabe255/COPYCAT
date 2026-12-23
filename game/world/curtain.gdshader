// A curtain blowing out of an open window.
shader_type spatial;
render_mode unshaded, cull_disabled;
varying float fold;
void vertex() {
	float down = 0.5 - VERTEX.y / 1.05;                     // 0 at the rail, 1 at the hem
	float gust = 0.55 + 0.45 * sin(TIME * 0.9) * sin(TIME * 0.37 + 1.0);
	fold = sin(VERTEX.x * 17.0 + down * 2.0 + TIME * 2.6 * down);
	VERTEX.z += down * down * gust * 0.62 + fold * 0.045 * (0.3 + down) + 0.05 * down * sin(TIME * 4.0 + VERTEX.x * 5.0);
	VERTEX.y += down * down * gust * 0.30;
	VERTEX.x *= 1.0 + 0.12 * down * sin(TIME * 1.3);
}
void fragment() {
	ALBEDO = mix(vec3(0.30, 0.20, 0.32), vec3(0.86, 0.66, 0.72), 0.55 + 0.45 * fold) * 0.72;
}
