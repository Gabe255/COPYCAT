// Leaves and chain-link: baked light with holes.
shader_type spatial;
render_mode unshaded, cull_disabled;
uniform sampler2D tex : source_color, repeat_enable, filter_linear_mipmap;
void fragment() {
	vec4 t = texture(tex, UV);
	ALBEDO = t.rgb * COLOR.rgb * COLOR.rgb * 6.0;
	ALPHA = t.a;
	ALPHA_SCISSOR_THRESHOLD = 0.4;
}
