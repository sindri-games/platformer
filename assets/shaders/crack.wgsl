// A way through the ground, as a flame sees it: warm air going up it, in
// tongues, with the dark still behind. To a hare it is only a crack.
// params: x how much of that there is, y how many tiles high it is.
fn crack_grain(cell: vec2<f32>) -> f32 {
    return fract(sin(dot(cell, vec2<f32>(12.9898, 78.233))) * 43758.5453);
}

fn sprite_shader(input: SpriteShaderInput) -> vec4<f32> {
    let cell = floor(input.world_position.xy * 16.0);
    let much = input.params.x;
    // Only the dark of it is lit, and hardly its edges.
    let bright = max(input.color.r, max(input.color.g, input.color.b));
    let dark = 1.0 - smoothstep(0.06, 0.2, bright);
    let up = cell.y - input.time * 13.0;
    let wave = sin(up * 0.21 + sin(cell.x * 0.6) * 1.3) * 0.5 + sin(up * 0.083 + cell.x * 0.35) * 0.5;
    let grain = crack_grain(vec2<f32>(cell.x, floor(up))) * 0.4;
    let heat = clamp(wave * 0.5 + 0.42 + grain - 0.2, 0.0, 1.0) * much;
    // In steps, as everything here is.
    let step_ = floor(heat * 5.0 + 0.5) / 5.0;
    let warm = mix(vec3<f32>(0.36, 0.07, 0.05), vec3<f32>(1.0, 0.56, 0.2), step_);
    let paint = mix(input.color.rgb, warm, dark * step_ * 0.85) + vec3<f32>(0.1, 0.035, 0.01) * much * (1.0 - dark);
    return vec4<f32>(paint, input.color.a);
}
