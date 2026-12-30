// The light at the harbour, when it has stopped and looks for somebody: a cone of it, out of a
// lamp in the middle of the picture, and the dark behind each of the panes that go round it.
// params: x where it looks, from straight down; y how much, and over two all of it is lit at
// once; z where the first pane is; w how many there are. The same as in light.decay.
const LOOKS_OUT: f32 = 5.5;
const LOOKS_PANE: f32 = 0.34;
const LOOKS_CONE: f32 = 0.17;
const LOOKS_TURN: f32 = 6.2831853;

fn looks_between(a: f32, b: f32) -> f32 {
    return (fract((b - a) / LOOKS_TURN + 0.5) - 0.5) * LOOKS_TURN;
}

fn sprite_shader(input: SpriteShaderInput) -> vec4<f32> {
    let much = input.params.y;
    if much <= 0.01 { return vec4<f32>(0.0); }
    let size = 40.0;
    var at = (input.local_uv - vec2<f32>(0.5)) * size;
    at = (floor(at * 16.0) + 0.5) / 16.0;
    let far = length(at);
    let way = atan2(at.x, at.y);
    let ends = clamp((size * 0.5 - far) / 6.0, 0.0, 1.0);
    if far > LOOKS_OUT {
        for (var i = 0; i < i32(input.params.w); i++) {
            let pane = input.params.z + f32(i) * LOOKS_TURN / max(1.0, input.params.w);
            if abs(looks_between(way, pane)) < LOOKS_PANE { return vec4<f32>(0.01, 0.03, 0.09, 0.46 * min(1.0, much) * ends); }
        }
    }
    if much >= 2.0 { return vec4<f32>(0.86, 0.97, 1.0, ends * (0.35 + 0.6 * (much - 2.0))); }
    let off = abs(looks_between(way, input.params.x));
    let rim = floor(clamp((LOOKS_CONE - off) / 0.05, 0.0, 1.0) * 4.0 + 0.5) / 4.0;
    let stripes = 0.9 + 0.1 * sin(off * 90.0 + input.time * 2.0);
    return vec4<f32>(0.8, 0.95, 1.0, rim * ends * stripes * much * 0.62);
}
