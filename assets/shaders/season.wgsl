// What was green, once it has been told what time of year it is.
// params: x how much of it has turned; y how much is left in the leaf at all.
fn sprite_shader(input: SpriteShaderInput) -> vec4<f32> {
    let c = input.color.rgb;
    let green = clamp((c.g - max(c.r, c.b) * 0.92) * 9.0, 0.0, 1.0);
    let light = dot(c, vec3<f32>(0.25, 0.65, 0.1));
    let gold = vec3<f32>(light * 1.62, light * 0.92, light * 0.36);
    let cell = floor(input.world_position.xy * 8.0);
    let grain = fract(sin(dot(cell, vec2<f32>(12.9898, 78.233))) * 43758.5453);
    let turned = clamp(input.params.x * 1.6 - grain * 0.6, 0.0, 1.0);
    return vec4<f32>(mix(c, gold, green * turned), input.color.a);
}
