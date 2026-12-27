// The floor, once it is the quilt: it lies there, and two swells go through
// it. params: x and y where they are, z how high, w how much of the floor.
fn rolling_dot(at: vec2<f32>) -> f32 { return fract(sin(dot(at, vec2<f32>(41.3, 289.1))) * 9437.5); }

fn sprite_shader(input: SpriteShaderInput) -> vec4<f32> {
    let at = floor(input.world_position.xy * 16.0) / 16.0;
    // The sprite is three tiles tall, half a tile of it in the ground.
    let up = (1.0 - input.local_uv.y) * 3.0 - 0.5;
    let first = exp(-pow((at.x - input.params.x) / 1.35, 2.0));
    let second = exp(-pow((at.x - input.params.y) / 1.35, 2.0));
    let top = 0.16 + sin(at.x * 1.3 + input.time * 1.4) * 0.05 + (first + second) * 1.7 * input.params.z;
    let grown = step(abs(input.local_uv.x - 0.5) * 2.0, input.params.w * 1.05) * step(0.004, input.params.w);
    let high = floor(top * 16.0) / 16.0;
    if up > high || grown < 0.5 { return vec4<f32>(0.0); }
    let size = vec2<f32>(1.1, 0.8);
    let cloth = vec2<f32>(at.x, high - up);
    let cell = floor(cloth / size);
    let part = fract(cloth / size);
    let pick = rolling_dot(cell);
    var colour = mix(vec3<f32>(0.42, 0.56, 0.80), vec3<f32>(0.60, 0.72, 0.90), step(0.4, pick));
    colour = mix(colour, vec3<f32>(0.44, 0.34, 0.54), step(0.72, pick));
    let seam = min(min(part.x, 1.0 - part.x) * size.x, min(part.y, 1.0 - part.y) * size.y);
    colour *= mix(0.62, 1.0, step(0.06, seam));
    colour = mix(vec3<f32>(0.93, 0.97, 1.0), colour, step(0.1, high - up));
    colour *= 0.95 - 0.5 * clamp((high - up) * 1.3, 0.0, 1.0) + (first + second) * 0.2 * input.params.z;
    return vec4<f32>(colour, 1.0);
}
