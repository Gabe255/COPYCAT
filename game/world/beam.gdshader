// A shaft of coloured light in the haze: bright at the lamp, soft at the sides, gone before the floor.
shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled;
uniform vec3 colour = vec3(1.0);
uniform float power = 1.0;
void fragment() {
	float side = pow(abs(dot(normalize(NORMAL), VIEW)), 2.0);
	ALBEDO = colour * COLOR.rgb * power * side * pow(1.0 - UV.y, 1.4) * 0.34 * smoothstep(0.4, 3.0, -VERTEX.z);
}
