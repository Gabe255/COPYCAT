// The roof party's four moving lights. Each column: where one points (x, z), how strong it is, and the beat.
global uniform mat4 party;
const vec3 PARTY_COLOUR[4] = { vec3(0.46, 0.14, 1.0), vec3(1.0, 0.12, 0.46), vec3(0.06, 0.86, 0.80), vec3(1.0, 0.50, 0.12) };
vec3 party_light(vec3 p) {
	vec3 sum = vec3(0.0);
	if (p.y > 17.2 && p.y < 22.0 && p.x > 7.9 && p.x < 26.1 && p.z < -8.9 && p.z > -25.1) {
		for (int i = 0; i < 4; i++) {
			sum += PARTY_COLOUR[i] * party[i].z * smoothstep(1.9, 0.6, distance(p.xz, party[i].xy));
		}
	}
	return sum;
}
