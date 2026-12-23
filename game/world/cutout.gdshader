// Leaves and chain-link: baked light with holes.
shader_type spatial;
render_mode unshaded, cull_disabled;
uniform sampler2D tex : source_color, repeat_enable, filter_linear_mipmap;
#include "res://world/day.gdshaderinc"
varying vec4 noon;
void vertex() {
	noon = noon_of(CUSTOM0.xy);
}
void fragment() {
	vec4 t = texture(tex, UV);
	ALBEDO = t.rgb * (COLOR.rgb * COLOR.rgb * 6.0 * day.a + daylight(noon));
	ALPHA = t.a;
	ALPHA_SCISSOR_THRESHOLD = 0.4;
}
