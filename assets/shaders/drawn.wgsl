// Something as it is remembered: a wash of ink, with snow on it, and a line round it that was
// drawn by hand. It goes the way ink goes in the wet, from the edges and in patches.
// params: x width and y height, in tiles; z how much of it is there; w which one it is.
fn drawn_at(cell: vec2<f32>) -> f32 { return fract(sin(dot(cell, vec2<f32>(17.3, 91.7))) * 5381.3); }

fn drawn_cloud(at: vec2<f32>) -> f32 {
    let cell = floor(at);
    let part = fract(at);
    let soft = part * part * (3.0 - 2.0 * part);
    let low = mix(drawn_at(cell), drawn_at(cell + vec2<f32>(1.0, 0.0)), soft.x);
    let high = mix(drawn_at(cell + vec2<f32>(0.0, 1.0)), drawn_at(cell + vec2<f32>(1.0, 1.0)), soft.x);
    return mix(low, high, soft.y);
}

fn sprite_shader(input: SpriteShaderInput) -> vec4<f32> {
    // The picture is a quarter of a tile bigger than the thing on every side.
    let size = input.params.xy;
    let whole = size + vec2<f32>(0.5, 0.5);
    let pixel = floor(input.local_uv * whole * 16.0);
    let at = pixel / 16.0 - vec2<f32>(0.25, 0.25);
    let own = input.params.w * 7.0;
    // The hand was not quite steady.
    let shaky = (drawn_cloud(vec2<f32>(at.x * 1.3 + own, at.y * 1.3)) - 0.5) * 0.16;
    let edge = min(min(at.x, size.x - at.x), min(at.y, size.y - at.y)) + shaky;
    let much = input.params.z;
    if edge < -0.02 || much <= 0.0 { return vec4<f32>(0.0); }
    let blot = drawn_cloud(at * 2.1 + own) * 0.65 + drawn_cloud(at * 5.3 + own) * 0.35;
    let keeps = blot * 0.75 + clamp(edge, 0.0, 0.5) * 0.3;
    let gone = (1.0 - much) * 1.0;
    if keeps < gone { return vec4<f32>(0.0); }
    var colour = mix(vec3<f32>(0.035, 0.05, 0.115), vec3<f32>(0.06, 0.085, 0.18), blot);
    // Strokes across it, all the one way.
    let stroke = fract((at.x + at.y * 0.8 + drawn_cloud(at * 0.9 + own) * 0.5) * 1.6);
    if stroke < 0.16 && blot > 0.42 { colour = vec3<f32>(0.12, 0.165, 0.31); }
    let snow = 0.2 + drawn_cloud(vec2<f32>(at.x * 1.7 + own, 3.0)) * 0.16;
    if at.y < snow { colour = vec3<f32>(0.82, 0.88, 1.0); }
    if edge < 0.07 && at.y > 0.05 { colour = vec3<f32>(0.008, 0.012, 0.04); }
    // It runs, where it is going.
    if keeps < gone + 0.07 && much < 1.0 { colour = vec3<f32>(0.45, 0.55, 0.78); }
    return vec4<f32>(colour, 1.0);
}
