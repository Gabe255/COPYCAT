// Where somebody is looking: brightest at the edge of it, with a slow pulse running out from their feet.
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, blend_mix, shadows_disabled;
void fragment() {
	float d = UV.x, side = min(UV.y, 1.0 - UV.y);
	float rim = smoothstep(0.965, 0.99, d) * 0.8 + (1.0 - smoothstep(0.0, 0.012, side)) * 0.5;
	float pulse = smoothstep(0.90, 1.0, fract(d * 3.0 - TIME * 0.55)) * 0.35;
	ALBEDO = COLOR.rgb;
	ALPHA = d < -0.5 ? COLOR.a : COLOR.a * (0.16 + 0.46 * (1.0 - d) + pulse + rim) * smoothstep(0.02, 0.07, d);
}
