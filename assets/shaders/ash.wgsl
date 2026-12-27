// The world without the hare in it: what the flame's own light reaches is as it
// was, and the rest is far off and blue.
// params: x and y where the flame is, z how far it reaches, w how much of this.
fn sprite_shader(input: SpriteShaderInput) -> vec4<f32> {
    let off = input.world_position.xy - input.params.xy;
    let far = length(off) / max(input.params.z, 0.001);
    // The edge of it wavers, as what is seen by a flame does.
    let turn = atan2(off.y, off.x);
    let waver = sin(turn * 3.0 + input.time * 1.7) * 0.03 + sin(turn * 5.0 - input.time * 2.3) * 0.02;
    let dark = smoothstep(0.35, 1.15, far + waver);
    let colour = mix(vec3<f32>(0.004, 0.005, 0.02), vec3<f32>(0.002, 0.004, 0.018), dark);
    return vec4<f32>(colour, dark * 0.8 * clamp(input.params.w, 0.0, 1.0));
}
