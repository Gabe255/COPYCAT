// Everything in the city: texture x baked light. The light lives in vertex colour as sqrt(light / 6).
shader_type spatial;
render_mode unshaded, cull_back;
uniform sampler2D tex : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
void fragment() {
	ALBEDO = texture(tex, UV).rgb * COLOR.rgb * COLOR.rgb * 6.0;
}
