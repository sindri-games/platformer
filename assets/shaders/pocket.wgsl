// Where the cold got in and stayed: it lies on the ground there, blue, thin at the top, and
// hardly moves. params: x width and y height, in tiles; z how much of it is to be seen.
fn pocket_at(cell: vec2<f32>) -> f32 { return fract(sin(dot(cell, vec2<f32>(12.7, 78.3))) * 4375.5); }

fn pocket_drift(at: vec2<f32>) -> f32 {
    let cell = floor(at);
    let part = fract(at);
    let soft = part * part * (3.0 - 2.0 * part);
    let low = mix(pocket_at(cell), pocket_at(cell + vec2<f32>(1.0, 0.0)), soft.x);
    let high = mix(pocket_at(cell + vec2<f32>(0.0, 1.0)), pocket_at(cell + vec2<f32>(1.0, 1.0)), soft.x);
    return mix(low, high, soft.y);
}

fn sprite_shader(input: SpriteShaderInput) -> vec4<f32> {
    let size = input.params.xy;
    let at = floor(input.local_uv * size * 16.0) / 16.0;
    let world = floor(input.world_position.xy * 16.0) / 16.0;
    // How far up it is, and how far from the middle.
    let up = 1.0 - at.y / size.y;
    let off = abs(at.x / size.x - 0.5) * 2.0;
    let round = 1.0 - off * off * 1.02 - up * up * 0.9;
    let drift = pocket_drift(vec2<f32>(world.x * 0.55 + input.time * 0.22, world.y * 0.9 - input.time * 0.05));
    let fine = pocket_drift(vec2<f32>(world.x * 1.7 - input.time * 0.3, world.y * 2.3));
    let thick = clamp(round * 1.5 - 0.35 + (drift - 0.5) * 0.8 + (fine - 0.5) * 0.3, 0.0, 1.0);
    // In a few steps, as everything here is.
    let laid = floor(thick * 5.0 + 0.5) / 5.0;
    let glint = step(0.985, pocket_at(floor(world * 8.0) + floor(input.time * 1.5))) * laid;
    let colour = mix(vec3<f32>(0.2, 0.42, 0.85), vec3<f32>(0.62, 0.86, 1.0), clamp((1.0 - up) * 0.7 + glint, 0.0, 1.0));
    return vec4<f32>(colour, (laid * 0.42 + glint * 0.4) * input.params.z);
}
