// The room with the quilt sewn over its wall, out from the middle, a patch at
// a time. params: x how much of it.
fn lining_dot(at: vec2<f32>) -> f32 { return fract(sin(dot(at, vec2<f32>(41.3, 289.1))) * 9437.5); }

fn sprite_shader(input: SpriteShaderInput) -> vec4<f32> {
    let at = floor(input.world_position.xy * 16.0) / 16.0;
    let size = vec2<f32>(2.0, 1.75);
    let cloth = at + vec2<f32>(0.0, sin(at.x * 0.45 + input.time * 0.5) * 0.12);
    let cell = floor(cloth / size);
    let part = fract(cloth / size);
    let pick = lining_dot(cell);
    let middle = abs(input.local_uv - vec2<f32>(0.5, 0.5));
    let turn = middle.x * 1.5 + middle.y * 0.3 + pick * 0.15;
    let there = step(turn, input.params.x * 1.06);
    var colour = mix(vec3<f32>(0.17, 0.22, 0.42), vec3<f32>(0.25, 0.32, 0.53), step(0.4, pick));
    colour = mix(colour, vec3<f32>(0.30, 0.20, 0.36), step(0.7, pick));
    colour = mix(colour, vec3<f32>(0.38, 0.40, 0.56), step(0.88, pick));
    let seam = min(min(part.x, 1.0 - part.x) * size.x, min(part.y, 1.0 - part.y) * size.y);
    colour *= mix(0.5, 1.0, step(0.07, seam));
    let run = select(at.x, at.y, min(part.x, 1.0 - part.x) * size.x < min(part.y, 1.0 - part.y) * size.y);
    colour += vec3<f32>(0.10, 0.12, 0.16) * step(0.12, seam) * step(seam, 0.19) * step(0.5, fract(run * 2.6));
    colour *= 0.85 + 0.15 * floor(sin(cloth.x * 0.9 + sin(cloth.y * 0.6)) * 1.5 + 0.5);
    // Just sewn on, it shows.
    let fresh = clamp(1.0 - (input.params.x * 1.06 - turn) * 9.0, 0.0, 1.0) * there;
    return vec4<f32>(colour * 0.95 + vec3<f32>(0.25, 0.32, 0.4) * fresh * step(input.params.x, 0.999), there);
}
