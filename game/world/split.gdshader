// The world pulls apart into violet and cyan for a moment as he changes.
shader_type canvas_item;
uniform sampler2D screen : hint_screen_texture, filter_linear;
uniform float pull = 0.0;
void fragment() {
	vec2 off = (SCREEN_UV - 0.5) * 0.045 * pull;
	vec3 c = vec3(texture(screen, SCREEN_UV + off).r, texture(screen, SCREEN_UV).g, texture(screen, SCREEN_UV - off).b);
	float ring = smoothstep(0.25, 0.8, length(SCREEN_UV - 0.5));
	COLOR = vec4(c + mix(vec3(0.35, 0.05, 0.6), vec3(0.0, 0.4, 0.5), SCREEN_UV.x) * ring * pull * 0.8, 1.0);
}
