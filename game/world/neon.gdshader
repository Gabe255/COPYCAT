// Neon tubes: the black behind the letters disappears.
shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, fog_disabled;
uniform sampler2D tex : source_color, filter_linear_mipmap;
#include "res://world/day.gdshaderinc"
void fragment() {
	ALBEDO = texture(tex, UV).rgb * COLOR.rgb * COLOR.rgb * 6.0 * mix(0.30, 1.0, day.a);
}
