// The fog in the valley, where something has moved it. It has a surface, which
// goes up where it is pushed, and is made of billows that turn over as they go;
// where nothing pushes it there is none of this, only the painted fog.
// params: x how long since the mountain went under; y and z where the middle of
// it all is, and how high the fog lies there; w which it is of these: 0 where
// it goes in, 1 what comes along beneath, 2 where it comes up, 3 what runs off it.
fn fog_dot(at: vec2<f32>) -> f32 {
    let p = fract(at * vec2<f32>(0.1031, 0.1030) + 0.31);
    let q = p + dot(p, p.yx + 33.33);
    return fract((q.x + q.y) * q.x * 1.7 + q.y * 0.7);
}

// Every other dot, and every other of those.
fn fog_weave(at: vec2<f32>) -> f32 {
    let p = floor(at);
    let odd = p.y - 2.0 * floor(p.y * 0.5);
    return fract(p.x * 0.5 + odd * 0.75);
}

fn fog_noise(at: vec2<f32>) -> f32 {
    let cell = floor(at);
    let part = fract(at);
    let soft = part * part * (3.0 - 2.0 * part);
    return mix(mix(fog_dot(cell), fog_dot(cell + vec2<f32>(1.0, 0.0)), soft.x),
               mix(fog_dot(cell + vec2<f32>(0.0, 1.0)), fog_dot(cell + vec2<f32>(1.0, 1.0)), soft.x), soft.y);
}

// Round backs with creases between them, and smaller ones on those.
fn fog_billows(at: vec2<f32>, time: f32) -> f32 {
    let bent = at + vec2<f32>(fog_noise(at * 0.55 + vec2<f32>(0.0, -time * 0.5)), fog_noise(at * 0.55 + vec2<f32>(17.0, time * 0.4))) * 1.5;
    let big = 1.0 - abs(fog_noise(bent * 0.62) * 2.0 - 1.0);
    let small = 1.0 - abs(fog_noise(bent * 1.45 + vec2<f32>(5.0, -time * 0.7)) * 2.0 - 1.0);
    let least = fog_noise(bent * 3.1 + vec2<f32>(0.0, -time));
    return big * 0.6 + small * 0.29 + least * 0.11;
}

fn fog_hump(off: f32, wide: f32) -> f32 { return exp(-off * off / (wide * wide)); }

// How high it stands here, over where it lies; and how wild it is.
fn fog_height(x: f32, params: vec4<f32>) -> vec2<f32> {
    let t = params.x;
    let off = x - params.y;
    if params.w < 0.5 {
        // Pressed out all round, and running off; and then it meets in the middle.
        let u = max(t - 0.6, 0.0);
        let ring = mix(12.0, 33.0, 1.0 - exp(-u * 0.55));
        let lives = smoothstep(0.0, 0.7, u) * (1.0 - smoothstep(1.3, 3.9, u));
        let j = clamp((t - 1.5) / 1.9, 0.0, 1.0);
        let jet = sin(j * 3.1416) * (1.0 - j * 0.35);
        let slosh = sin(off * 0.55 - t * 3.0) * 0.7 * lives;
        return vec2<f32>((fog_hump(abs(off) - ring, 5.5) * 6.2 + 2.2 * fog_hump(off, ring + 4.0)) * lives + fog_hump(off - 1.0, 5.2) * 8.5 * jet + slosh, max(lives, jet));
    }
    if params.w < 1.5 {
        let s = clamp((t - 2.7) / 3.2, 0.0, 1.0);
        let here = smoothstep(0.0, 0.15, s) * (1.0 - smoothstep(0.93, 1.0, s));
        // Steep before it, and long behind.
        let wide = mix(4.0, 9.0, s) * select(0.75, 2.3, off < 0.0);
        return vec2<f32>(fog_hump(off, wide) * mix(1.8, 6.5, s * s) * here, here * 0.8);
    }
    let b = max(t - 5.4, 0.0);
    let thrown = sin(clamp(b / 2.1, 0.0, 1.0) * 3.1416);
    let walls = fog_hump(abs(off) - mix(5.0, 21.0, 1.0 - exp(-b * 0.9)), 5.0 + b);
    let lies = 5.6 * smoothstep(0.0, 1.0, b) * fog_hump(off, 24.0) + sin(off * 0.4 + input_slow(t)) * 0.5;
    return vec2<f32>(walls * thrown * 12.5 + lies, clamp(b * 3.0, 0.0, 1.0));
}

fn input_slow(t: f32) -> f32 { return t * 0.8; }

// How thick it is at a place: over nought is in it.
fn fog_thick(at: vec2<f32>, params: vec4<f32>, billow: f32) -> f32 {
    if params.w > 2.5 {
        // Off the top of the head, and down over the face of it, in rags.
        let b = max(params.x - 5.5, 0.0);
        let off = at.x - params.y;
        let head = params.z - off * off * 0.075;
        let under = head - at.y;
        let top = b * b * 1.7 - 2.4 + b;
        let foot = 2.0 + b * 9.0;
        let rag = fog_noise(vec2<f32>(off * 0.75, at.y * 0.16 + b * 1.4)) * 7.0 * min(b, 1.0);
        return min(under + 2.6 - top - rag * 0.5, (foot - rag - under) * 0.6) * 0.5 + (billow - 0.62) * 5.0 - max(abs(off) - 11.5, 0.0) - b * 0.55;
    }
    let high = fog_height(at.x, params);
    return params.z + high.x - at.y + (billow - 0.55) * (1.6 + high.y * 3.4);
}

fn sprite_shader(input: SpriteShaderInput) -> vec4<f32> {
    let params = input.params;
    let at = floor(input.world_position.xy * 16.0) / 16.0;
    // Nothing at all of it this far up, and no need to go and look.
    if params.w < 2.5 && at.y > params.z + fog_height(at.x, params).x + 2.8 { return vec4<f32>(0.0); }
    // It goes along with what moves it, and turns over upwards.
    let aside = (at.x - params.y) * 0.14;
    let run = vec2<f32>(aside / (1.0 + abs(aside)) * params.x * 1.3, params.x * 0.8);
    var drift = at - run;
    if params.w > 2.5 { drift = vec2<f32>(at.x, at.y + params.x * 5.0); }
    let scale = 0.62;
    let billow = fog_billows(drift * scale, params.x);
    let thick = fog_thick(at, params, billow);
    let spot = floor(input.world_position.xy * 16.0);
    let dither = fog_weave(spot * 0.5) * 0.25 + fog_weave(spot);
    if thick < 0.12 + dither * 0.35 { return vec4<f32>(0.0); }
    // The moon is up on the left. What there is less of on that side is lit.
    let light = vec2<f32>(-0.42, 0.62);
    let toward = fog_billows((drift + light) * scale, params.x);
    let edge = clamp(1.0 - thick * 0.42, 0.0, 1.0);
    let lit = (billow - toward) * 5.2 + edge * edge * 1.5 + clamp(1.0 - thick * 0.11, 0.0, 1.0) * 1.35 + billow * 0.5 - 0.1;
    let near = clamp(params.w, 0.0, 2.0) * 0.22;
    // Further down it is the same fog as everywhere.
    var solid = 1.0;
    if params.w < 1.5 {
        let high = fog_height(at.x, params).x;
        let deep = 1.0 + high * 1.5;
        solid = (1.0 - smoothstep(deep * 0.35, deep, params.z + high - at.y)) * smoothstep(0.1, 1.6, high);
    }
    let tone = floor(clamp(lit + near - (1.0 - solid) * 2.6 + dither * 0.95, 0.0, 5.0));
    var colour = vec3<f32>(0.200, 0.235, 0.415);
    if tone > 0.5 { colour = vec3<f32>(0.255, 0.300, 0.500); }
    if tone > 1.5 { colour = vec3<f32>(0.320, 0.370, 0.585); }
    if tone > 2.5 { colour = vec3<f32>(0.410, 0.465, 0.690); }
    if tone > 3.5 { colour = vec3<f32>(0.545, 0.610, 0.815); }
    if tone > 4.5 { colour = vec3<f32>(0.735, 0.795, 0.940); }
    return vec4<f32>(colour, step(dither * 0.94 + 0.03, solid));
}
