// A shaft of coloured light in the haze: bright at the lamp, soft at the sides, gone before the floor.
shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled;
uniform vec3 colour = vec3(1.0);
uniform float power = 1.0;
uniform float rising = 0.0;                // lit from the bottom instead
uniform float near = 3.0;                  // fades out when the camera walks into it
uniform float outside = 0.0;                // a street lamp, which goes off in the morning
#include "res://world/day.gdshaderinc"
void fragment() {
	float side = pow(abs(dot(normalize(NORMAL), VIEW)), 2.0);
	ALBEDO = colour * COLOR.rgb * power * side * pow(mix(1.0 - UV.y, UV.y, rising), 1.4) * 0.34 * smoothstep(near * 0.15, near, -VERTEX.z);
	ALPHA = mix(1.0, day.a, outside);                 // the haze goes with it
}
