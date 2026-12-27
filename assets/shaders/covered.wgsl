// Under the quilt: the inside of it, patch by patch, for as far as the hare's
// light goes, and hanging in folds that breathe. The floor is a fold of it.
// params: x and y where the hare is, z how far can be seen, w the floor's
// height twice over, and in what is left over how much of it all there is.
fn covered_dot(at: vec2<f32>) -> f32 { return fract(sin(dot(at, vec2<f32>(41.3, 289.1))) * 9437.5); }

fn sprite_shader(input: SpriteShaderInput) -> vec4<f32> {
    let half_floor = floor(input.params.w * 0.5);
    let much = clamp((input.params.w - half_floor * 2.0) / 0.99, 0.0, 1.0);
    let at = floor(input.world_position.xy * 16.0) / 16.0;
    let up = at.y - half_floor;
    let time = input.time;
    // Where the cloth hangs: a slow swell in it, and folds that fall together overhead.
    let sway = sin(at.x * 0.7 + time * 0.8) * 0.22 + sin(at.y * 0.9 - time * 0.6) * 0.16;
    let cloth = vec2<f32>(at.x + sway + sin(up * 0.5) * 0.5, at.y + sin(at.x * 0.9 + time * 0.5) * 0.3);
    let size = vec2<f32>(1.5, 1.25);
    let cell = floor(cloth / size);
    let part = fract(cloth / size);
    let pick = covered_dot(cell);
    var colour = mix(vec3<f32>(0.30, 0.20, 0.34), vec3<f32>(0.20, 0.27, 0.46), step(0.34, pick));
    colour = mix(colour, vec3<f32>(0.40, 0.36, 0.46), step(0.72, pick));
    // The back of a seam, and what it is sewn with.
    let seam = min(min(part.x, 1.0 - part.x) * size.x, min(part.y, 1.0 - part.y) * size.y);
    colour *= mix(0.55, 1.0, step(0.07, seam));
    let run = select(at.x, at.y, min(part.x, 1.0 - part.x) * size.x < min(part.y, 1.0 - part.y) * size.y);
    colour += vec3<f32>(0.2, 0.17, 0.12) * step(0.1, seam) * step(seam, 0.17) * step(0.5, fract(run * 3.0));
    let fold = sin(cloth.x * 1.7 + sin(up * 0.35) * 2.0);
    colour *= 0.86 + floor(fold * 2.0 + 0.5) * 0.09;
    // What is stood on: a thick hem, with the light along the top of it.
    let hem = sin(at.x * 1.1) * 0.04;
    if up < hem {
        let rolled = sin(hem - up + 0.6) * 0.5 + 0.5;
        colour = mix(vec3<f32>(0.70, 0.60, 0.60), colour * (0.62 - 0.4 * clamp((hem - up) * 0.4, 0.0, 1.0)) * (0.8 + rolled * 0.3), step(0.13, hem - up));
    }
    let far = distance(at, input.params.xy) / max(input.params.z, 0.001);
    let lit = pow(clamp(1.0 - far * 0.86, 0.0, 1.0), 1.5) * 1.15;
    let stepped = floor(lit * 14.0 + covered_dot(floor(input.world_position.xy * 16.0)) * 0.9) / 14.0;
    let warm = mix(vec3<f32>(0.5, 0.55, 0.9), vec3<f32>(1.35, 1.0, 0.72), stepped);
    let shown = colour * warm * (0.045 + stepped * 0.95);
    // It comes down from above, and goes up the same way.
    let edge = mix(-14.0, 15.0, 1.0 - much) + sin(at.x * 0.8) * 0.5;
    return vec4<f32>(shown, step(edge, up) * step(0.004, much));
}
