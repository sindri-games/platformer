// Air going up out of the floor. Cold, it is a hard breath: puffs of white one
// after another, close at the mouth, that swell and thin as they climb. Warm, it
// is hardly there but for a glow, a few lines that waver, and the sparks in it.
// params: x width and y height, in tiles; z how cold it is, or less than nought
// for air being drawn down instead; and w how much of it is not blowing.
fn draught_dot(at: vec2<f32>) -> f32 {
    return fract(sin(dot(at, vec2<f32>(127.1, 311.7))) * 43758.5453);
}

// One string of puffs: how far into the nearest one this is, 0 to 1, and in y
// how far up that puff.
fn draught_puffs(at: vec2<f32>, size: vec2<f32>, string: f32, climbed: f32) -> vec2<f32> {
    let apart = 1.15;
    let along = (at.y - climbed) / apart;
    var best = vec2<f32>(0.0, 0.0);
    for (var k: i32 = -1; k <= 1; k = k + 1) {
        let one = floor(along) + f32(k);
        let luck = draught_dot(vec2<f32>(one, string));
        let more = draught_dot(vec2<f32>(one + 0.5, string + 7.0));
        let round = 0.42 + more * 0.38 + clamp(at.y * 0.05, 0.0, 0.3);
        let middle = vec2<f32>(mix(round, size.x - round, luck), (one + 0.5) * apart + climbed);
        let off = (at - middle) / round;
        let into = 1.0 - length(off);
        if into > best.x { best = vec2<f32>(into, off.y - off.x * 0.6); }
    }
    return best;
}

fn sprite_shader(input: SpriteShaderInput) -> vec4<f32> {
    let size = input.params.xy;
    let cold = clamp(input.params.z, 0.0, 1.0);
    let blowing = 1.0 - clamp(input.params.w, 0.0, 1.0);
    // In the pixels of everything else, in tiles from the mouth of it.
    let at = floor(vec2<f32>(input.local_uv.x, 1.0 - input.local_uv.y) * size * 16.0) / 16.0 + vec2<f32>(0.03, 0.03);
    let fade = clamp((size.y - at.y) / (size.y * 0.35), 0.0, 1.0);
    let side = clamp(min(at.x, size.x - at.x) * 2.5, 0.0, 1.0);

    if cold > 0.5 {
        var puff = vec2<f32>(0.0, 0.0);
        var behind = 0.0;
        for (var s: i32 = 0; s < 4; s = s + 1) {
            let string = f32(s);
            let here = draught_puffs(at, size, string * 13.0 + 1.0, input.time * (8.5 + string * 1.3) + string * 0.37);
            behind = behind + step(0.01, here.x);
            if here.x > puff.x { puff = here; }
        }
        // Lit from above, in three tones, and thinner where only one is.
        let body = step(0.01, puff.x);
        let tone = step(0.12, puff.x) * 0.4 + step(0.05, puff.x) * step(-0.05, puff.y) * 0.6;
        let colour = mix(vec3<f32>(0.24, 0.42, 0.66), vec3<f32>(0.80, 0.90, 0.98), tone);
        let mouth = 1.0 - smoothstep(0.0, 5.0, at.y);
        let alpha = max(0.07 * side, body * (0.26 + 0.12 * min(behind, 3.0) + 0.2 * mouth));
        return vec4<f32>(colour, alpha * fade * blowing);
    }

    if input.params.z < -0.5 {
        // Drawn in: pale, and thin, and all of it going down.
        let fallen = input.time * 5.5;
        let lean = sin(at.y * 0.9 + input.time * 1.7) * 0.12;
        let strand = floor((at.x + lean) * 8.0);
        let run = (at.y + fallen * (0.8 + draught_dot(vec2<f32>(strand, 3.0)) * 0.5)) / 2.2 + draught_dot(vec2<f32>(strand, 9.0)) * 11.0;
        let seen = step(0.8, draught_dot(vec2<f32>(strand, floor(run))));
        let bit = fract(run);
        let thread = seen * smoothstep(0.0, 0.4, bit) * (1.0 - smoothstep(0.8, 1.0, bit));
        return vec4<f32>(vec3<f32>(0.56, 0.68, 0.95), max(thread * 0.42, 0.03) * side * fade * blowing);
    }

    let climbed = input.time * 5.0;
    let waver = sin(at.y * 1.7 - input.time * 3.0) * 0.13 + sin(at.y * 0.6 + input.time * 1.3) * 0.16;
    let lane = floor((at.x + waver) * 8.0);
    let long = 2.6;
    let along = (at.y - climbed * (0.8 + draught_dot(vec2<f32>(lane, 3.0)) * 0.5)) / long + draught_dot(vec2<f32>(lane, 9.0)) * 11.0;
    let there = step(0.84, draught_dot(vec2<f32>(lane, floor(along))));
    let part = fract(along);
    let line = there * smoothstep(0.0, 0.5, part) * (1.0 - smoothstep(0.7, 1.0, part));
    let grain = vec2<f32>(floor((at.x + waver) * 8.0), floor((at.y - climbed * 1.2) * 8.0));
    let spark = step(0.988, draught_dot(grain));
    let colour = mix(vec3<f32>(1.0, 0.30, 0.06), vec3<f32>(1.0, 0.62, 0.20), spark);
    let middle = 1.0 - abs(at.x / size.x - 0.5) * 2.0;
    let glow = floor(middle * 4.0 + 0.5) / 4.0 * 0.022;
    let alpha = max(glow, max(line * 0.26, spark * 0.9));
    return vec4<f32>(colour, alpha * side * fade * blowing);
}
