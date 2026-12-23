// Street art: paint on a shutter, in the light the wall gets. The metal's ribs show through.
shader_type spatial;
render_mode unshaded, cull_back, depth_draw_never;
uniform sampler2D tex : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D ribs : source_color, filter_linear_mipmap, repeat_enable;
varying vec3 at;
varying vec3 way;
#include "res://world/probes.gdshaderinc"
#include "res://world/pops.gdshaderinc"
void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	way = mat3(MODEL_MATRIX) * NORMAL;
	probe_at = probe_spot(at + way * 0.6 - vec3(0.0, 1.2, 0.0), at);
}
void fragment() {
	vec4 t = texture(tex, UV);
	vec3 n = normalize(way);
	ALBEDO = t.rgb * (0.35 + 0.95 * texture(ribs, UV2).g) * (probe_light(n) + moving_light(at, n));
	ALPHA = t.a * 0.96;
}
