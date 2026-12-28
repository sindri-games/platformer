// Somebody who used to be here, and for once is: not a light any more but a
// person in front of a fire, lit from the side it is on.
// params: x where the fire is, y how far off it lights them, z how much is
// left of its light, w how much of them is here.
fn woken_grain(cell: vec2<f32>) -> f32 {
    return fract(sin(dot(cell, vec2<f32>(12.9898, 78.233))) * 43758.5453);
}

fn sprite_shader(input: SpriteShaderInput) -> vec4<f32> {
    let cell = floor(input.world_position.xy * 16.0);
    let climb = floor(input.time * 5.0);
    let grain = woken_grain(cell - vec2<f32>(0.0, climb)) * 0.55 + woken_grain(floor(cell / 2.0)) * 0.42;
    let amount = input.params.w;
    let here = step(grain + 0.02, amount);
    let edge = (1.0 - clamp((amount - grain) * 4.0, 0.0, 1.0)) * step(amount, 0.98);
    let bright = max(input.color.r, max(input.color.g, input.color.b));
    let away = abs(cell.x / 16.0 - input.params.x);
    let lit = clamp(1.4 - away / max(input.params.y, 0.1), 0.12, 1.1) * (0.95 + 0.05 * sin(input.time * 8.3 + away));
    // Dark cloth, warm cloth, and what the fire is right on.
    let low = vec3<f32>(0.035, 0.026, 0.055);
    let middle = vec3<f32>(0.42, 0.19, 0.10);
    let high = vec3<f32>(1.0, 0.66, 0.36);
    var paint = mix(low, middle, smoothstep(0.12, 0.55, bright));
    paint = mix(paint, high, smoothstep(0.42, 0.86, bright));
    paint = mix(vec3<f32>(0.03, 0.035, 0.07) * (0.4 + bright), paint, clamp(lit * input.params.z, 0.0, 1.0)) * (0.75 + 0.35 * lit * input.params.z);
    return vec4<f32>(mix(paint, vec3<f32>(1.0, 0.42, 0.12), edge * 0.7), input.color.a * here);
}
