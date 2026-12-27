// The great flare: a ring of fire going out from the hare, and what is left
// burning in it, in the pixels the game is drawn in.
// params: x how far through it is, 0 to 1; y how far it goes; z and w its middle.
fn great_dot(at: vec2<f32>) -> f32 {
    let p = fract(at * vec2<f32>(0.1031, 0.1030) + 0.17);
    let q = p + dot(p, p.yx + 33.33);
    return fract((q.x + q.y) * q.x * 1.7 + q.y * 0.7);
}

fn great_noise(at: vec2<f32>) -> f32 {
    let cell = floor(at);
    let part = fract(at);
    let soft = part * part * (3.0 - 2.0 * part);
    return mix(mix(great_dot(cell), great_dot(cell + vec2<f32>(1.0, 0.0)), soft.x),
               mix(great_dot(cell + vec2<f32>(0.0, 1.0)), great_dot(cell + vec2<f32>(1.0, 1.0)), soft.x), soft.y);
}

fn sprite_shader(input: SpriteShaderInput) -> vec4<f32> {
    let t = input.params.x;
    if t >= 1.0 { return vec4<f32>(0.0); }
    let at = floor((input.world_position.xy - input.params.zw) * 16.0) / 16.0;
    let far = length(at);
    let way = at / max(far, 0.05);
    // Out fast, and then it only thins.
    let out = 1.0 - pow(1.0 - min(t * 2.4, 1.0), 3.0);
    let front = out * input.params.y;
    // Tongues, that go out with it and then up.
    let lick = vec2<f32>(0.0, -t * 7.0);
    let ragged = great_noise(way * 3.4 + lick * 0.3 + vec2<f32>(9.0, 4.0)) * 0.9 + great_noise(at * 1.9 + lick) * 0.8 + great_noise(at * 4.3 + lick * 1.6) * 0.35 - 1.0;
    let edge = front + ragged * (0.35 + out * 0.75) - far;
    // As thick as it is new: at first all of it, and at the end a rim.
    let thick = mix(2.6, 0.12, smoothstep(0.08, 0.95, t));
    let heat = min(edge * 2.2, 1.0) * (1.0 - smoothstep(thick * 0.35, thick, edge)) * (1.0 - smoothstep(0.55, 1.0, t) * 0.75);
    if heat < 0.1 { return vec4<f32>(0.0); }
    var colour = vec3<f32>(0.62, 0.16, 0.15);
    if heat > 0.26 { colour = vec3<f32>(0.90, 0.33, 0.13); }
    if heat > 0.46 { colour = vec3<f32>(1.00, 0.60, 0.19); }
    if heat > 0.66 { colour = vec3<f32>(1.00, 0.86, 0.42); }
    if heat > 0.84 { colour = vec3<f32>(1.00, 0.98, 0.86); }
    return vec4<f32>(colour, input.color.a);
}
