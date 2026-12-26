// Air too cold to be in: frost driven sideways on a hard wind, thick in the
// middle and torn along the edges. params: x width and y height, in tiles.
fn bitter_at(cell: vec2<f32>) -> f32 { return fract(sin(dot(cell, vec2<f32>(12.7, 78.3))) * 4375.5); }

fn bitter_drift(at: vec2<f32>) -> f32 {
    let cell = floor(at);
    let part = fract(at);
    let soft = part * part * (3.0 - 2.0 * part);
    let low = mix(bitter_at(cell), bitter_at(cell + vec2<f32>(1.0, 0.0)), soft.x);
    let high = mix(bitter_at(cell + vec2<f32>(0.0, 1.0)), bitter_at(cell + vec2<f32>(1.0, 1.0)), soft.x);
    return mix(low, high, soft.y);
}

// How much of a streak is here: thin lines, long along the wind.
fn bitter_streak(world: vec2<f32>, row: f32, speed: f32, long: f32, time: f32) -> f32 {
    let line = floor(world.y * row);
    let along = (world.x + time * speed * (0.8 + bitter_at(vec2<f32>(line, 3.0)) * 0.5)) / long + bitter_at(vec2<f32>(line, 9.0)) * 17.0;
    let here = step(0.72, bitter_at(vec2<f32>(line, floor(along))));
    let part = fract(along);
    return here * smoothstep(0.0, 0.25, part) * (1.0 - part);
}

fn sprite_shader(input: SpriteShaderInput) -> vec4<f32> {
    let size = input.params.xy;
    let at = floor(input.local_uv * size * 16.0) / 16.0;
    let world = floor(input.world_position.xy * 16.0) / 16.0;
    let time = input.time;
    let torn = bitter_drift(vec2<f32>((world.x + time * 5.0) * 0.28, world.y * 0.9));
    let fine = bitter_drift(vec2<f32>((world.x + time * 8.0) * 0.6, world.y * 2.6));
    let edge = min(min(at.x, size.x - at.x) * 0.5, min(at.y, size.y - at.y));
    let thick = clamp(edge * 0.8 - torn * 0.9, 0.0, 1.0);
    if thick <= 0.02 { return vec4<f32>(0.0, 0.0, 0.0, 0.0); }
    let streaks = max(bitter_streak(world, 16.0, 19.0, 5.0, time), 0.7 * bitter_streak(world + vec2<f32>(0.0, 40.0), 8.0, 12.0, 8.0, time));
    let haze = 0.16 + 0.2 * torn + 0.16 * fine;
    let colour = mix(vec3<f32>(0.46, 0.68, 0.92), vec3<f32>(0.93, 0.98, 1.0), clamp(streaks + fine * 0.3, 0.0, 1.0));
    return vec4<f32>(colour, thick * clamp(haze + streaks * 0.75, 0.0, 0.9));
}
