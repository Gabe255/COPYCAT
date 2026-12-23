// The time of day. Every corner of the city carries two colours: the night's own light, and paint in daylight (art/westbrook/daylight.py).
global uniform vec4 day;                          // the sky's light; and how many of the city's own lights are on
global uniform vec4 sunny;                        // the sun's light; and how wet everything is
global uniform sampler2D env_day : source_color, filter_linear_mipmap, repeat_enable;       // the street at noon, for whatever is shiny
vec4 noon_of(vec2 two) {                          // as daylight.py packed it
	return vec4(floor(two.x / 256.0), mod(two.x, 256.0), floor(two.y / 256.0), mod(two.y, 256.0)) / 255.0;
}
vec3 daylight(vec4 c) {
	return c.rgb * c.rgb * 6.0 * mix(day.rgb, sunny.rgb, c.a);
}
// How many of the lamps are on at a spot: Dre never turns his off (the garage in Westbrook, the only city that has a daytime).
float lamps(vec2 p, float y) {
	return max(day.a, 0.55 * smoothstep(9.1, 12.0, p.y) * step(p.y, 25.1) * step(7.9, p.x) * step(p.x, 28.1) * smoothstep(6.6, 5.2, y));      // half as bright, to eyes used to daylight
}
// A picture of the street all round: the night's, turning into the day's.
vec3 seen_at(sampler2D night, vec2 uv, float lod) {
	vec3 c = textureLod(night, uv, lod).rgb * day.a;
	return day.a > 0.99 ? c : c + textureLod(env_day, uv, lod).rgb * (day.rgb + sunny.rgb) * 0.5;
}
