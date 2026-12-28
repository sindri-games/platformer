// Somebody nobody remembers: not there so much as missing. It comes and goes
// like snow on the wind, and its edge is what can be seen of it.
// params: x how much of it is here, y how much it means it, from nought to one.
fn forgotten_dot(at: vec2<f32>) -> f32 { return fract(sin(dot(at, vec2<f32>(91.7, 37.3))) * 8123.1); }

fn sprite_shader(input: SpriteShaderInput) -> vec4<f32> {
    let cell = floor(input.world_position.xy * 16.0);
    // Blown off sideways, a row at a time.
    let row = forgotten_dot(vec2<f32>(3.0, cell.y));
    let drift = floor(input.time * (7.0 + row * 9.0));
    let grain = forgotten_dot(vec2<f32>(cell.x + drift, cell.y)) * 0.6 + forgotten_dot(floor(vec2<f32>(cell.x + drift, cell.y) / 3.0)) * 0.38;
    let here = step(grain + 0.01, input.params.x);
    let pale = step(0.3, input.color.r);
    let flicker = 0.85 + 0.15 * sin(input.time * 23.0 + cell.y * 0.7);
    let edge = input.color.rgb * mix(0.42, 1.12, input.params.y) * flicker;
    // And now and then there is snow in it, where there ought to be somebody.
    let fleck = step(0.994 - input.params.y * 0.012, forgotten_dot(cell + vec2<f32>(drift, floor(input.time * 9.0))));
    let body = mix(input.color.rgb * 0.7, vec3<f32>(0.55, 0.62, 0.75), fleck);
    return vec4<f32>(mix(body, edge, pale), input.color.a * here);
}
