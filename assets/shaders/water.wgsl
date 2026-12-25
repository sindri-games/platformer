// Freezing water: a bright broken surface, bands that drift below it, all on
// the same grid the rest of the picture is drawn on.
// params: x width and y height, in tiles.
fn sprite_shader(input: SpriteShaderInput) -> vec4<f32> {
    let size = input.params.xy;
    let world = floor(input.world_position.xy * 16.0) / 16.0;
    let wave = floor((sin(world.x * 1.7 + input.time * 1.6) + sin(world.x * 3.1 - input.time * 1.1)) * 1.1) / 16.0;
    let depth = floor(input.local_uv.y * size.y * 16.0) / 16.0 - 0.32 + wave;
    if depth < 0.0 { return vec4<f32>(0.0); }
    if depth < 0.0625 { return vec4<f32>(0.93, 0.99, 1.0, 1.0); }
    if depth < 0.1875 { return vec4<f32>(0.55, 0.83, 0.94, 0.95); }
    let band = sin(world.x * 1.3 + world.y * 5.0 + sin(world.y * 3.0 + input.time) + input.time * 0.6);
    var colour = vec3<f32>(0.13, 0.33, 0.58);
    if band > 0.75 { colour = vec3<f32>(0.21, 0.47, 0.70); }
    colour = mix(colour, vec3<f32>(0.05, 0.12, 0.30), clamp(depth / max(size.y, 1.0), 0.0, 0.8));
    return vec4<f32>(colour, 0.9);
}
