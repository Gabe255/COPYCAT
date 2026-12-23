// Light that moves: sirens, gunfire, a change of face, and the headlights of the car he is driving.
global uniform mat4 pops;                    // each column: where, how far it reaches
global uniform mat4 pops_tone;
global uniform mat4 beams;                   // where the headlights are and how bright, then which way they point
vec3 moving_light(vec3 p, vec3 n) {
	vec3 sum = vec3(0.0);
	for (int i = 0; i < 4; i++) {
		if (pops[i].w > 0.0) {
			vec3 to = pops[i].xyz - p;
			float d = length(to);
			float k = clamp(1.0 - d / pops[i].w, 0.0, 1.0);
			sum += pops_tone[i].rgb * k * k * (0.30 + 0.70 * abs(dot(n, to / max(d, 0.01))));
		}
	}
	if (beams[0].w > 0.0) {
		vec3 to = p - beams[0].xyz;
		float d = length(to);
		float c = dot(to / max(d, 0.01), beams[1].xyz);
		sum += vec3(1.0, 0.88, 0.66) * beams[0].w * smoothstep(0.80, 0.985, c) * smoothstep(0.3, 2.5, d) / (1.0 + d * d * 0.012);
	}
	return sum;
}
