// Air too cold to be in: slow pale bands, thick in the middle, ragged at the
// edges. params: x width and y height, in tiles.
fn sprite_shader(input: SpriteShaderInput) -> vec4<f32> {
    let size = input.params.xy;
    let at = floor(input.local_uv * size * 16.0) / 16.0;
    let world = floor(input.world_position.xy * 16.0) / 16.0;
    let band = sin(world.y * 2.6 + sin(world.x * 0.7 + input.time * 0.9) * 1.6 - input.time * 0.6);
    let ripple = sin(world.x * 1.9 - input.time * 1.3 + sin(world.y * 1.4) * 2.0);
    let edge = min(min(at.x, size.x - at.x), min(at.y, size.y - at.y));
    let thick = clamp(edge * 0.9 + band * 0.22 - 0.1, 0.0, 1.0);
    if thick <= 0.02 { return vec4<f32>(0.0, 0.0, 0.0, 0.0); }
    let grain = fract(sin(dot(world, vec2<f32>(12.7, 78.3)) + floor(input.time * 5.0)) * 4375.5);
    var colour = vec3<f32>(0.52, 0.76, 0.95);
    if band + ripple * 0.5 > 0.7 { colour = vec3<f32>(0.86, 0.96, 1.0); }
    if grain > 0.985 { return vec4<f32>(1.0, 1.0, 1.0, thick); }
    return vec4<f32>(colour, thick * (0.42 + 0.16 * band));
}
