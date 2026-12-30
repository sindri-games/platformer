// Somebody nobody remembers: a drawing of a person, washed out, and the face left blank.
// params: x how much of it is here.
fn nobody_grain(cell: vec2<f32>) -> f32 {
    return fract(sin(dot(cell, vec2<f32>(12.9898, 78.233))) * 43758.5453);
}

fn sprite_shader(input: SpriteShaderInput) -> vec4<f32> {
    let cell = floor(input.world_position.xy * 16.0);
    let grain = nobody_grain(cell) * 0.45 + nobody_grain(floor(cell / 3.0)) * 0.5;
    let here = step(grain + 0.02, input.params.x);
    let bright = max(input.color.r, max(input.color.g, input.color.b));
    let paint = mix(vec3<f32>(0.07, 0.095, 0.2), vec3<f32>(0.72, 0.79, 0.92), smoothstep(0.1, 0.75, bright));
    return vec4<f32>(paint, input.color.a * here * 0.92);
}
