// The distance of one place going over into that of the next.
// params: x where the middle of it is, across the world; y half as wide as it
// is; z how much of it there is; and w which side of it this picture is on,
// under nought for the left: 1 for what is here, 2 for what is beyond.
fn sprite_shader(input: SpriteShaderInput) -> vec4<f32> {
    let along = (input.world_position.x - input.params.x) / max(input.params.y, 0.01) * sign(input.params.w);
    let share = smoothstep(-1.0, 1.0, along);
    var much = input.params.z * share;
    if abs(input.params.w) < 1.5 { much = 1.0 - input.params.z * (1.0 - share); }
    return vec4<f32>(input.color.rgb, input.color.a * much);
}
