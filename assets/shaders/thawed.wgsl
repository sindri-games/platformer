// The cold has hold of somebody, and it is letting go: where it has, what is
// under it is warm. It goes in from the edges of what is drawn, a pixel at a time.
// params: x how much of it is off, 0 to 1.
fn thawed_grain(cell: vec2<f32>) -> f32 {
    return fract(sin(dot(cell, vec2<f32>(12.9898, 78.233))) * 43758.5453);
}

fn sprite_shader(input: SpriteShaderInput) -> vec4<f32> {
    let warm = input.params.x;
    if warm <= 0.001 {
        return input.color;
    }
    // Its own pixels, so that what is off stays off wherever it goes.
    let size = vec2<f32>(textureDimensions(sprite_texture));
    let cell = floor(input.uv * size - input.uv_rect.xy * size);
    let grain = thawed_grain(cell) * 0.2 + thawed_grain(floor(cell / 4.0) + vec2<f32>(3.0, 1.0)) * 0.8;
    if grain > warm {
        return input.color;
    }
    let bright = dot(input.color.rgb, vec3<f32>(0.3, 0.5, 0.2));
    let low = vec3<f32>(0.10, 0.03, 0.03);
    let middle = vec3<f32>(0.62, 0.20, 0.05);
    let high = vec3<f32>(1.0, 0.72, 0.38);
    var paint = mix(low, middle, smoothstep(0.02, 0.3, bright));
    paint = mix(paint, high, smoothstep(0.3, 0.85, bright));
    // Where it is only just off, it still glows.
    let edge = 1.0 - clamp((warm - grain) * 5.0, 0.0, 1.0);
    paint += vec3<f32>(0.9, 0.34, 0.06) * edge * (0.35 + 0.15 * sin(input.time * 9.0 + cell.x));
    return vec4<f32>(paint, input.color.a);
}
