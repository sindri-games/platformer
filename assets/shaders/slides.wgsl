// The snow that lay on the mountain, going off it: whole slabs of it, the lowest
// first and the one on the peak last, each faster and faster. What is under it
// stays where it is.
// params: x how long it has been going, under nought for not at all; y whether it
// is seen from the other side, and is the other way round; z and w how much red and
// green the night leaves it.
fn slides_grain(at: f32) -> f32 { return fract(sin(at * 91.7 + 3.1) * 4371.23); }

// How far down this strip of it has gone, by the pixel.
fn slides_down(column: f32, since: f32) -> f32 {
    let loose = slides_grain(column) * 0.5 + (1.0 - abs(column * 16.0 / 736.0 - 0.356) * 1.7) * 1.3;
    let going = max(0.0, since - max(0.0, loose));
    return floor(going * going * 210.0);
}

fn sprite_shader(input: SpriteShaderInput) -> vec4<f32> {
    let size = vec2<f32>(736.0, 432.0);
    var at = floor(input.local_uv * size);
    if input.params.y > 0.5 { at.x = size.x - 1.0 - at.x; }
    // They do not part along straight lines.
    let ragged = floor((slides_grain(floor(at.y / 5.0)) - 0.5) * 9.0);
    let slab = floor((at.x + ragged) / 16.0);
    if input.params.x > 0.0 { at.y -= slides_down(slab, input.params.x); }
    let picture = sample_sprite(input.uv_rect.xy + (at + 0.5) / size * input.uv_rect.zw);
    if at.y < 0.0 { return vec4<f32>(0.0); }
    return vec4<f32>(picture.rgb * vec3<f32>(input.params.zw, 1.0), picture.a);
}
