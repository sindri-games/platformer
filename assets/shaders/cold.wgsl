// The rising cold: a ragged edge of frost, and nothing to be seen under it.
// params: x width and y height, in tiles.
fn cold_hash(at: f32) -> f32 { return fract(sin(at * 47.3) * 2371.77); }

fn sprite_shader(input: SpriteShaderInput) -> vec4<f32> {
    let size = input.params.xy;
    let x = floor(input.world_position.x * 16.0);
    let depth = floor(input.local_uv.y * size.y * 16.0) / 16.0;
    let cell = floor(x / 5.0);
    let tooth = 1.0 - abs(fract(x / 5.0) * 2.0 - 1.0);
    let reach = 0.35 + cold_hash(cell) * 0.75 + sin(input.time * 2.0 + cell) * 0.16;
    let edge = 1.35 - tooth * reach;
    if depth < edge {
        let mist = clamp((depth - 0.2) * 0.35, 0.0, 0.3);
        return vec4<f32>(0.75, 0.9, 1.0, mist);
    }
    let below = depth - edge;
    if below < 0.13 { return vec4<f32>(0.97, 1.0, 1.0, 1.0); }
    if below < 0.45 { return vec4<f32>(0.70, 0.90, 0.98, 1.0); }
    let swirl = sin(x * 0.11 + depth * 2.4 + sin(depth * 1.7 - input.time) * 1.5 + input.time * 0.8);
    var colour = vec3<f32>(0.36, 0.60, 0.84);
    if swirl > 0.55 { colour = vec3<f32>(0.52, 0.77, 0.93); }
    return vec4<f32>(mix(colour, vec3<f32>(0.12, 0.16, 0.42), clamp(below / 7.0, 0.0, 0.9)), 1.0);
}
