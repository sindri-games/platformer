// Warm air going up: thin streaks that climb and thin out at the top.
// params: x width and y height, in tiles; z how cold it is, and w how much of
// it is not blowing.
fn draught_noise(at: f32) -> f32 { return fract(sin(at * 91.7) * 4373.13); }

fn sprite_shader(input: SpriteShaderInput) -> vec4<f32> {
    let size = input.params.xy;
    let x = floor(input.local_uv.x * size.x * 16.0);
    let y = floor((1.0 - input.local_uv.y) * size.y * 16.0) / 16.0;
    let column = floor(x / 2.0);
    let speed = 5.0 + draught_noise(column) * 5.0;
    let along = fract((y - input.time * speed) / 5.0 + draught_noise(column + 7.0));
    let streak = step(draught_noise(column + 3.0), 0.42) * step(0.62, along);
    let edge = min(input.local_uv.x, 1.0 - input.local_uv.x) * 6.0;
    let fade = clamp(edge, 0.0, 1.0) * clamp(input.local_uv.y * 2.4, 0.0, 1.0);
    let warm = mix(vec3<f32>(1.0, 0.62, 0.32), vec3<f32>(1.0, 0.9, 0.7), along);
    let cold = mix(vec3<f32>(0.45, 0.72, 1.0), vec3<f32>(0.95, 1.0, 1.0), along);
    let thick = 0.10 + input.params.z * 0.14;
    let colour = mix(warm, cold, clamp(input.params.z, 0.0, 1.0));
    return vec4<f32>(colour, (streak * (0.55 + input.params.z * 0.3) * along + thick) * fade * (1.0 - clamp(input.params.w, 0.0, 1.0)));
}
