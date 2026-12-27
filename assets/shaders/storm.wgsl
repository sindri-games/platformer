// So much snow in the air that there is nothing else, but for what the hare's
// own light reaches. It goes by from the right, hard.
// params: x and y where the hare is, z how far can be seen, w how much of it.
fn storm_dot(at: vec2<f32>) -> f32 {
    return fract(sin(dot(at, vec2<f32>(127.1, 311.7))) * 43758.5453);
}

fn sprite_shader(input: SpriteShaderInput) -> vec4<f32> {
    let at = floor(input.world_position.xy * 16.0) / 16.0;
    let far = distance(at, input.params.xy) / max(input.params.z, 0.001);
    // Long gusts, in bands that slant, one over the other.
    let slant = at.y - at.x * 0.16;
    let slow = sin(slant * 0.55 + sin(at.x * 0.13 + input.time * 1.9) * 1.4 + input.time * 0.7);
    let fast = sin(slant * 1.3 - sin(at.x * 0.21 + input.time * 3.1) * 1.1);
    let gust = floor((slow * 0.6 + fast * 0.4) * 3.0 + 0.5) / 3.0;
    let lane = floor(slant * 4.0);
    let along = at.x * 0.28 + input.time * (7.0 + storm_dot(vec2<f32>(lane, 2.0)) * 5.0) + storm_dot(vec2<f32>(lane, 5.0)) * 31.0;
    let there = step(0.8, storm_dot(vec2<f32>(lane, floor(along))));
    let streak = there * step(0.3, fract(along)) * 0.3;
    let thick = clamp((far - 0.45) * 1.05, 0.0, 0.93);
    let stepped = floor(thick * 12.0 + storm_dot(floor(input.world_position.xy * 16.0)) * 0.9) / 12.0;
    let alpha = clamp(stepped + gust * 0.05 * step(0.05, thick) + streak * (0.35 + thick), 0.0, 0.96) * clamp(input.params.w, 0.0, 1.0);
    let colour = mix(vec3<f32>(0.34, 0.38, 0.62), vec3<f32>(0.72, 0.78, 0.94), clamp(0.45 + gust * 0.25 + streak, 0.0, 1.0));
    return vec4<f32>(colour, alpha);
}
