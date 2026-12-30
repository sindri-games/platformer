// The light at the harbour. The texture is where it can get to at all: everything the lamp
// sees, worked out from the ground. What moves over it is only which part of that is lit.
// params: x how far the foot of it has gone since the last one left; y and z the lamp; w the sea.
const BEAM_APART: f32 = 154.0;
const BEAM_WIDE: f32 = 11.0;

fn sprite_shader(input: SpriteShaderInput) -> vec4<f32> {
    let at = floor(input.world_position.xy * 16.0) / 16.0;
    let lamp = input.params.yz;
    if at.y >= lamp.y - 0.5 { return vec4<f32>(0.0); }
    let seen = sample_sprite(input.uv).a;
    // Where this would come down, if it went on to the sea.
    let foot = abs(at.x - lamp.x) * (lamp.y - input.params.w) / (lamp.y - at.y);
    let since = fract((input.params.x - foot) / BEAM_APART) * BEAM_APART;
    let rim = clamp(min(since, BEAM_WIDE - since) / 1.6, 0.0, 1.0);
    if rim <= 0.0 { return vec4<f32>(0.0); }
    let far = length(at - lamp);
    let stripes = 0.88 + 0.12 * sin(foot * 2.2 + input.time * 0.7);
    let laid = floor(rim * 4.0 + 0.5) / 4.0;
    let much = laid * stripes * mix(0.62, 0.4, clamp(far / 220.0, 0.0, 1.0));
    return vec4<f32>(0.78, 0.94, 1.0, much * seen);
}
