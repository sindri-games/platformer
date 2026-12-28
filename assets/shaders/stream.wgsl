// The breath that was held under the ice, going home: long warm lines that
// waver, one over another, with sparks in them, and the heat of it behind.
// params: x how wide and y how high, in tiles; z which way; w how much of it.
fn stream_dot(at: vec2<f32>) -> f32 {
    return fract(sin(dot(at, vec2<f32>(127.1, 311.7))) * 43758.5453);
}

fn sprite_shader(input: SpriteShaderInput) -> vec4<f32> {
    let size = input.params.xy;
    var x = input.local_uv.x * size.x;
    if input.params.z < 0.0 { x = size.x - x; }
    // From the mouth of it, in the pixels of everything else.
    let at = floor(vec2<f32>(x, (1.0 - input.local_uv.y) * size.y) * 16.0) / 16.0 + vec2<f32>(0.03, 0.03);
    let ends = clamp(at.x * 0.5, 0.0, 1.0) * clamp((size.x - at.x) / 9.0, 0.0, 1.0);
    let edge = clamp(min(at.y, size.y - at.y) / 1.6, 0.0, 1.0);
    let waver = sin(at.x * 0.33 - input.time * 2.6) * 0.34 + sin(at.x * 0.11 + input.time * 1.1) * 0.5;
    let lane = floor((at.y + waver) * 5.0);
    let quick = 17.0 + stream_dot(vec2<f32>(lane, 3.0)) * 9.0;
    let along = (at.x - input.time * quick) / 9.0 + stream_dot(vec2<f32>(lane, 9.0)) * 13.0;
    let there = step(0.72, stream_dot(vec2<f32>(lane, floor(along))));
    let part = fract(along);
    let line = there * smoothstep(0.0, 0.7, part) * (1.0 - smoothstep(0.94, 1.0, part));
    let thin = step(0.45, fract((at.y + waver) * 5.0));
    let grain = vec2<f32>(floor((at.x - input.time * 21.0) * 4.0), floor((at.y + waver) * 6.0));
    let spark = step(0.992, stream_dot(grain));
    let middle = 1.0 - abs(at.y / size.y - 0.5) * 2.0;
    let glow = floor(middle * 5.0 + 0.5) / 5.0 * 0.05;
    let colour = mix(vec3<f32>(1.0, 0.42, 0.14), vec3<f32>(1.0, 0.76, 0.4), max(spark, line * 0.6));
    return vec4<f32>(colour, max(glow, max(line * thin * 0.42, spark * 0.95)) * edge * ends * input.params.w);
}
