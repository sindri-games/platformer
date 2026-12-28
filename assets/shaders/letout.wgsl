// What was kept in the cold, coming out of it. First it shows through whatever
// it was kept in, in cracks that run out from the middle, and the light stands
// out of them in beams; then it is let go, and goes over everything there is.
// params: x how far through it is, 0 to 1 while it holds and 1 to 2 as it goes;
// y and z half as wide and as tall as what it is in; w how far the light goes.
fn letout_dot(at: f32) -> f32 { return fract(sin(at * 91.7 + 3.1) * 4375.85); }

fn letout_way(at: f32) -> f32 {
    let i = floor(at);
    return mix(letout_dot(i), letout_dot(i + 1.0), at - i) - 0.5;
}

// How near the closest of `count` cracks is, in tiles.
fn letout_crack(far: f32, turn: f32, count: f32, seed: f32) -> f32 {
    let wound = turn / 6.2831853 * count;
    let mine = floor(wound + 0.5) - select(0.0, count, floor(wound + 0.5) >= count);
    let bend = letout_way(far * 2.3 + mine * 17.0 + seed) * 0.62 + letout_way(far * 0.9 + mine * 5.0 + seed) * 0.3;
    return abs(fract(wound + 0.5 + bend) - 0.5) * 6.2831853 / count * far;
}

// In few steps, with grain where they meet, as everything drawn here is.
fn letout_step(much: f32, off: vec2<f32>) -> f32 {
    let cell = vec2<i32>(floor(off * 16.0));
    let four = ((cell.x ^ cell.y) & 1) * 2 + (cell.y & 1);
    let grain = (f32(four) + 0.5) / 4.0;
    return clamp(floor(much * 7.0 + grain) / 7.0, 0.0, 1.0);
}

fn letout_fire(heat: f32) -> vec3<f32> {
    if heat > 0.8 { return vec3<f32>(1.00, 0.98, 0.86); }
    if heat > 0.55 { return vec3<f32>(1.00, 0.86, 0.42); }
    if heat > 0.3 { return vec3<f32>(1.00, 0.60, 0.19); }
    return vec3<f32>(0.90, 0.33, 0.13);
}

fn sprite_shader(input: SpriteShaderInput) -> vec4<f32> {
    let t = input.params.x;
    if t <= 0.0 || t >= 2.0 { return vec4<f32>(0.0); }
    // In the middle of it, in the pixels the game is drawn in.
    let off = (floor((input.local_uv - vec2<f32>(0.5, 0.5)) * vec2<f32>(72.0, 48.0) * 16.0) + 0.5) / 16.0 * vec2<f32>(1.0, -1.0);
    let far = length(off);
    let turn = atan2(off.y, off.x) + 3.1415927;
    if t < 1.0 {
        let grown = 1.0 - pow(1.0 - t, 2.0);
        let within = length(off / max(input.params.yz, vec2<f32>(0.1, 0.1)));
        let beat = 0.86 + 0.14 * sin(input.time * 31.0) * sin(input.time * 13.0);
        // Out from the middle, and then finer ones between them.
        let great = letout_crack(far, turn, 7.0, 1.0);
        let fine = letout_crack(far, turn, 15.0, 40.0);
        var heat = 0.0;
        if within < grown {
            let wide = (0.05 + 0.13 * t * t) * (1.25 - within * 0.8);
            heat = max(heat, 1.0 - great / max(wide * 2.0, 0.02));
            if t > 0.3 && within > 0.28 { heat = max(heat, 0.8 - fine / max(wide * 1.3, 0.02)); }
        }
        // It cannot be looked at, in the middle.
        heat = max(heat, (t * t * 1.5 - within * 1.4) * beat);
        if heat > 0.12 { return vec4<f32>(letout_fire(heat), 1.0); }
        // Beams, each with its own time to come, that thin out into nothing.
        let sweep = turn / 6.2831853 * 11.0 + input.time * 0.22 + letout_way(turn * 2.0) * 0.5;
        let beam = floor(sweep);
        let its = letout_dot(beam - floor(beam / 11.0) * 11.0 + 7.0);
        let lit = clamp((t - its * 0.6 - 0.15) * 4.0, 0.0, 1.0) * beat;
        let across = 1.0 - abs(fract(sweep) - 0.5) * 2.0;
        let narrow = 0.72 - 0.42 * its;
        let reach = 1.0 - far / (1.5 + input.params.y + 11.0 * t * (0.5 + 0.5 * its));
        let shine = lit * clamp((across - narrow) / 0.22, 0.0, 1.0) * max(reach, 0.0) * 1.15;
        return vec4<f32>(1.0, 0.84, 0.52, letout_step(shine, off) * 0.8);
    }
    // And it goes: over everything, once, and what it went over is warm a while.
    let q = t - 1.0;
    if q < 0.028 { return vec4<f32>(1.0, 0.97, 0.86, 0.9); }
    let front = (1.0 - pow(1.0 - q, 2.8)) * input.params.w;
    // Its edge is fire, in tongues that are left behind as it goes.
    let round = vec2<f32>(cos(turn), sin(turn));
    let tongue = letout_way(turn * 9.0 + 3.0) * 1.8 + letout_way(turn * 26.0 - q * 40.0) * 1.3 + letout_way(turn * 61.0 + q * 70.0) * 0.7 + round.y * 0.4;
    let behind = front + tongue * (0.5 + q) - far;
    if behind <= 0.0 { return vec4<f32>(0.0); }
    let left = pow(1.0 - q, 1.4);
    let deep = 1.6 + 3.4 * q;
    let edge = 1.0 - behind / deep;
    if edge > 0.0 {
        let heat = letout_step(edge * left * 1.25, off);
        if heat > 0.2 { return vec4<f32>(letout_fire(heat), min(1.0, 0.35 + heat * 0.65)); }
    }
    // What it has gone over is warm a while, and where it came from longest.
    let warm = 0.17 * left + max(0.0, 0.55 - far / 11.0) * left;
    return vec4<f32>(1.0, 0.70, 0.36, floor(warm * 48.0 + 0.5) / 48.0);
}
