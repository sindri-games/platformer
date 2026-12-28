// The fire is out. What the hare gives off, and what is left in the coals, is
// all there is to see by. It is laid over everything, with the coals in the
// middle of it, and its tint says how dark it is.
// params: x and y where the hare is, z how far its own light goes, w how far
// that of the coals does.
fn snuffed_dot(at: vec2<f32>) -> f32 { return fract(sin(dot(at, vec2<f32>(27.1, 113.7))) * 5731.9); }

fn sprite_shader(input: SpriteShaderInput) -> vec4<f32> {
    let at = floor(input.world_position.xy * 16.0) / 16.0;
    // The coals: half a tile over the floor, in the middle of this.
    let size = vec2<f32>(100.0, 64.0);
    let off = (input.local_uv - vec2<f32>(0.5, 0.5)) * size * vec2<f32>(1.0, -1.0);
    let coals = floor((off - vec2<f32>(0.0, 0.5)) * 16.0) / 16.0;
    let sway = 1.0 + 0.04 * sin(input.time * 6.1) + 0.03 * sin(input.time * 13.7);
    let of_hare = 1.0 - distance(at, input.params.xy) / max(input.params.z * sway, 0.01);
    let of_coals = 1.0 - length(coals * vec2<f32>(0.8, 1.0)) / max(input.params.w * (2.0 - sway), 0.01);
    let lit = 1.0 - (1.0 - clamp(of_hare * 1.7, 0.0, 1.0)) * (1.0 - clamp(of_coals * 1.7, 0.0, 1.0));
    // It goes in steps, as everything drawn here does, and is grainy where they meet.
    let grain = snuffed_dot(floor(input.world_position.xy * 16.0) + floor(input.time * 6.0));
    let stepped = clamp(floor(lit * 9.0 + grain * 0.8) / 9.0, 0.0, 1.0);
    let ember = vec3<f32>(0.035, 0.010, 0.003) * clamp(of_coals * 1.6, 0.0, 1.0);
    return vec4<f32>(vec3<f32>(0.0012, 0.0016, 0.0055) + ember, input.color.a * (1.0 - stepped));
}
