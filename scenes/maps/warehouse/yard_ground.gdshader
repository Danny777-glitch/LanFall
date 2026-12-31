shader_type spatial;
render_mode specular_disabled;

// One opaque surface for the yard. Positions and paint widths are in metres.
uniform sampler2D grass : source_color, repeat_enable, filter_linear_mipmap;
uniform sampler2D paving : source_color, repeat_enable, filter_linear_mipmap;
uniform sampler2D earth : source_color, repeat_enable, filter_linear_mipmap;
uniform sampler2D weather : repeat_enable, filter_linear_mipmap;
varying vec2 yard;

void vertex() {
	yard = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xz;
}

float stripe(float distance_to_center, float radius, float aa) {
	return 1.0 - smoothstep(radius - aa, radius + aa, abs(distance_to_center));
}

void fragment() {
	vec2 p = abs(yard);
	float aa = max(0.005, length(fwidth(yard)) * 0.55);
	float patch = texture(weather, yard * 0.032).r;
	float grit = texture(weather, yard * 0.47).r;
	float edge = min(p.x - 5.0, p.y - 4.0) + (patch - 0.5) * 0.75 + (grit - 0.5) * 0.25;
	float road = 1.0 - smoothstep(-0.13, 0.16, edge);
	float verge = smoothstep(0.05, 0.85, edge + patch - 0.5);

	vec3 blades = texture(grass, yard * 0.34).rgb * vec3(0.63, 1.10, 0.42);
	vec3 soil = texture(earth, yard * 0.26).rgb * vec3(0.96, 0.76, 0.52);
	vec3 turf = mix(soil, blades, verge) * (0.72 + patch * 0.6);
	vec3 slab = texture(paving, yard * 0.13).rgb;
	slab = mix(slab, vec3(0.21, 0.20, 0.18), 0.52) * (0.88 + patch * 0.2);
	float tire = stripe(p.x - 1.08, 0.16, 0.12 + aa);
	slab *= 1.0 - tire * 0.14 * step(14.0, p.y);

	// Broken shoulder paint and paired chevrons pointing toward Warehouse 07.
	float shoulder = stripe(p.x - 4.48, 0.065, aa) * step(14.0, p.y);
	float dash = stripe(mod(p.y, 3.0) - 1.5, 0.95, aa);
	float arrow = stripe(abs(p.y - p.x * 0.68 - 24.0) - 0.55, 0.135, aa);
	arrow *= 1.0 - smoothstep(1.0 - aa, 1.0 + aa, p.x);
	float paint = max(shoulder * dash, arrow) * smoothstep(0.20, 0.50, grit);
	slab = mix(slab, vec3(0.94, 0.55, 0.052), paint * 0.88);
	ALBEDO = mix(turf, slab, road);
	ROUGHNESS = 0.93;
}
