// The lights are out. The hare has its own, and that is as far as anything goes.
// params: x and y where the hare is, z how far it can see, w how dark it is.
fn school_dot(at: vec2<f32>) -> f32 { return fract(sin(dot(at, vec2<f32>(37.1, 211.7))) * 9437.5); }

fn sprite_shader(input: SpriteShaderInput) -> vec4<f32> {
    let at = floor(input.world_position.xy * 16.0) / 16.0;
    let far = distance(at, input.params.xy) / max(input.params.z, 0.001);
    let lit = smoothstep(1.0, 0.45, far + sin(input.time * 6.0) * 0.012);
    let stepped = floor(lit * 9.0 + school_dot(floor(input.world_position.xy * 16.0)) * 0.9) / 9.0;
    return vec4<f32>(vec3<f32>(0.004, 0.004, 0.018), input.params.w * (1.0 - clamp(stepped, 0.0, 1.0)));
}
