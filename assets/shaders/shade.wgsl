// What was, by the light of what is left: someone who used to be here, or a
// thing as it used to be. Seen only as far as the hare's glow reaches, and
// coming apart into embers at the edge of it.
// params: x and y where the hare is, z how far it glows, w how plainly this
// is seen whatever the light.
fn shade_grain(cell: vec2<f32>) -> f32 {
    return fract(sin(dot(cell, vec2<f32>(12.9898, 78.233))) * 43758.5453);
}

fn sprite_shader(input: SpriteShaderInput) -> vec4<f32> {
    // Whole pixels, so that it comes apart as a picture does.
    let cell = floor(input.world_position.xy * 16.0);
    let at = (cell + vec2<f32>(0.5, 0.5)) / 16.0;
    let far = distance(at, input.params.xy);
    let reach = max(input.params.z, 0.001);
    let lit = clamp((reach - far) / (reach * 0.55), 0.0, 1.0) * step(0.01, input.params.z);
    let amount = max(lit, input.params.w);
    // The grain climbs, slowly, like heat.
    let climb = floor(input.time * 5.0);
    let grain = shade_grain(cell - vec2<f32>(0.0, climb)) * 0.55 + shade_grain(floor(cell / 2.0)) * 0.42;
    let here = step(grain + 0.02, amount);
    let edge = 1.0 - clamp((amount - grain) * 3.2, 0.0, 1.0);
    // Light, not cloth: the dark of it is hardly there at all.
    let bright = max(input.color.r, max(input.color.g, input.color.b));
    let body = mix(vec3<f32>(0.62, 0.24, 0.1), vec3<f32>(1.0, 0.86, 0.5), bright);
    let ember = vec3<f32>(1.0, 0.5, 0.16);
    let paint = mix(body, ember, edge * 0.8);
    let flicker = 0.94 + 0.06 * sin(input.time * 9.0 + at.x);
    return vec4<f32>(paint, input.color.a * here * (0.3 + 0.62 * bright) * flicker);
}
