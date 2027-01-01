// Somebody has got into it. They have run down over it from above, and what it is
// shows through underneath; each time it is hit there is less of them. The eyes are
// not its own for as long as there is any.
// params: x how much of it is theirs, 0 to 1.
fn worn_dot(at: vec2<f32>) -> f32 { return fract(sin(dot(at, vec2<f32>(63.1, 17.9))) * 9127.7); }

fn sprite_shader(input: SpriteShaderInput) -> vec4<f32> {
    let theirs = input.params.x;
    if theirs <= 0.001 || input.color.a < 0.5 { return input.color; }
    let size = vec2<f32>(textureDimensions(sprite_texture));
    let cell = floor(input.uv * size - input.uv_rect.xy * size);
    let up = input.uv_rect.w * size.y - cell.y;
    if input.color.r > 0.9 && input.color.b < 0.4 { return vec4<f32>(1.0, 1.0, 1.0, 1.0); }
    // So far down in each place, and it has not stopped running.
    let run = worn_dot(vec2<f32>(floor(cell.x / 7.0), 2.0));
    let slow = 0.5 + 0.5 * sin(input.time * (0.8 + run) + run * 40.0);
    let hem = sin(cell.x * 0.31) * 2.2 + sin(cell.x * 0.13 + 1.0) * 2.6;
    // And in some places a long thin one, to a point.
    let off = abs(cell.x - (floor(cell.x / 7.0) + 0.5) * 7.0 + 0.5);
    let drop = max(0.0, 1.0 - off / 2.2) * (4.0 + run * 9.0 + slow * 3.0);
    let line = mix(42.0, 12.0, theirs) + hem - drop;
    if up < line { return input.color; }
    let bright = dot(input.color.rgb, vec3<f32>(0.3, 0.5, 0.2));
    // What was black already is theirs all through.
    if bright < 0.06 { return input.color; }
    // Smooth, and wet: what light there is on it goes along with whoever is under it.
    var paint = mix(vec3<f32>(0.014, 0.016, 0.036), vec3<f32>(0.05, 0.06, 0.12), smoothstep(0.25, 0.8, bright));
    // What was pale on it still is, as far as that goes: horns and a neck, against a dark wall.
    paint = mix(paint, vec3<f32>(0.20, 0.25, 0.42), smoothstep(0.24, 0.48, bright));
    let wet = step(0.975, worn_dot(cell + vec2<f32>(floor(input.time * 1.5), 0.0))) * step(0.6, bright);
    let sheen = step(0.9, bright) * step(0.45, worn_dot(floor(cell / 2.0)));
    paint = mix(paint, vec3<f32>(0.42, 0.50, 0.68), max(wet, sheen * 0.6));
    return vec4<f32>(paint, input.color.a);
}
