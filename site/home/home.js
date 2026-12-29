// The road at the top of the page, the scenes that light as they come by, and
// the game over all of it when it is asked for.
const still = matchMedia('(prefers-reduced-motion: reduce)').matches;

// ---- The road. The hare goes to where the pointer is, or the last tap; a lamp
// it comes to is lit, and whoever used to stand there is seen. ----
const road = document.querySelector('#road');
const canvas = road.querySelector('canvas');
const g = canvas.getContext('2d');
const PEOPLE = ['walk-hand', 'lamplighter', 'child-wave', 'couple', 'watcher'];
const FLOOR = 26;   // of snow, under everything
const PACE = 92;    // pixels of the drawing a second
const pictures = {};
const load = (name) => {
  const image = new Image();
  image.src = `art/${name}.png`;
  pictures[name] = image;
  return image.decode();
};

let w = 0, h = 0, scale = 3, x = -20, to = null, facing = 1, flared = -9, seen = true, before = 0;
let lamps = [];
const flakes = Array.from({ length: 90 }, (_, i) => ({ x: (i * 0.6180339) % 1, y: (i * 0.7548776) % 1, speed: 9 + (i % 6) * 4, sway: i }));

function measure() {
  const wide = road.clientWidth, tall = road.clientHeight;
  scale = Math.max(2, Math.min(5, Math.round(Math.min(wide / 400, tall / 285))));
  w = Math.ceil(wide / scale);
  h = Math.ceil(tall / scale);
  canvas.width = w;
  canvas.height = h;
  canvas.style.width = `${w * scale}px`;
  canvas.style.height = `${h * scale}px`;
  const many = Math.min(5, Math.max(2, Math.floor(w / 88)));
  const were = lamps;
  lamps = Array.from({ length: many }, (_, i) => ({ x: Math.round((w * (i + 0.5)) / many), lit: were[i]?.lit ?? 0, on: were[i]?.on ?? still, who: PEOPLE[i] }));
}

// Somebody remembered, in the colour of lamplight.
const warm = {};
function person(name) {
  if (warm[name]) return warm[name];
  const image = pictures[`shade-${name}`], c = document.createElement('canvas');
  c.width = image.width; c.height = image.height;
  const p = c.getContext('2d');
  p.drawImage(image, 0, 0);
  p.globalCompositeOperation = 'multiply';
  p.fillStyle = '#ffcf86';
  p.fillRect(0, 0, c.width, c.height);
  p.globalCompositeOperation = 'destination-in';
  p.drawImage(image, 0, 0);
  return (warm[name] = c);
}

function strip(name, y, off) {
  const image = pictures[name];
  for (let at = -(((off % 1280) + 1280) % 1280); at < w; at += 1280) g.drawImage(image, Math.round(at), Math.round(y));
}

function draw(now) {
  const t = now / 1000, dt = Math.min(0.05, t - before);
  before = t;
  const ground = h - FLOOR, deep = scrollY / scale;
  g.imageSmoothingEnabled = false;
  const sky = pictures['snowfield-sky'], k = Math.max(1, w / 640, (h - 40) / 400);
  g.fillStyle = '#040528';
  g.fillRect(0, 0, w, h);
  // The moon is to the right of the name, and under it on a tall screen.
  const side = Math.min(0, Math.max(w - 640 * k, Math.min(w * 0.88, w - 36 * k) - 400 * k));
  g.drawImage(sky, Math.round(side), Math.round(-62 * k + Math.max(0, h - 300) * 0.75 + deep * 0.5), Math.round(640 * k), Math.round(400 * k));
  strip('snowfield-far', ground - 356 + deep * 0.35, 210 + x * 0.02);
  strip('snowfield-mid', ground - 338 + deep * 0.22, 90 + x * 0.05);
  strip('snowfield-near', ground - 318 + deep * 0.1, 400 + x * 0.1);
  // The snow, and the dark under it that the rest of the page is.
  for (const [at, colour] of [[0, '#eef3ff'], [3, '#b9c6f4'], [7, '#8b9ad8'], [10, '#5c69b4'], [13, '#3a4388'], [16, '#23285c'], [19, '#141739'], [22, '#0b0c1f'], [24, '#07070f']]) {
    g.fillStyle = colour;
    g.fillRect(0, ground + at, w, h);
  }

  // Where it is going, and how it looks about it.
  let frame = Math.floor(t * 3) % 4;
  const off = to === null ? 0 : to - x;
  if (!still && Math.abs(off) > 3) {
    facing = Math.sign(off);
    x += Math.sign(off) * Math.min(Math.abs(off), PACE * dt);
    frame = 4 + (Math.floor(t * 14) % 8);
  }
  if (t - flared < 0.28) frame = 22;

  for (const lamp of lamps) {
    if (!lamp.on && Math.abs(lamp.x - x) < 7) { lamp.on = true; flared = t; }
    lamp.lit += ((lamp.on ? 1 : 0) - lamp.lit) * (still ? 1 : Math.min(1, dt * 2.4));
    const left = lamp.x - 56, top = ground - 107;
    if (lamp.lit > 0.02) {
      g.globalAlpha = lamp.lit * (0.86 + (still ? 0 : 0.06 * Math.sin(t * 2 + lamp.x)));
      g.drawImage(person(lamp.who), lamp.x + 12, ground - 64);
      g.globalAlpha = 1;
    }
    g.drawImage(pictures.lamp, lamp.lit > 0.4 ? 112 : 0, 0, 112, 110, left, top, 112, 110);
    if (lamp.lit > 0.02) {
      g.globalCompositeOperation = 'lighter';
      const glow = g.createRadialGradient(lamp.x, ground - 66, 0, lamp.x, ground - 66, 84);
      glow.addColorStop(0, `rgba(255, 150, 60, ${0.34 * lamp.lit})`);
      glow.addColorStop(1, 'rgba(255, 130, 50, 0)');
      g.fillStyle = glow;
      g.fillRect(lamp.x - 84, ground - 150, 168, 168);
      g.globalCompositeOperation = 'source-over';
    }
  }

  g.save();
  g.translate(Math.round(x), 0);
  g.scale(facing, 1);
  g.drawImage(pictures.hare, frame * 32, 0, 32, 32, -16, ground - 31, 32, 32);
  g.restore();
  if (!still) {
    g.fillStyle = 'rgba(240, 244, 255, .8)';
    for (const flake of flakes) {
      g.fillRect(Math.round((flake.x * w + Math.sin(t * 0.6 + flake.sway) * 9 - t * 5 * (1 + (flake.sway % 3)) % w + 2 * w) % w), Math.round((flake.y * h + t * flake.speed) % h), 1, 1);
    }
  }
  if (!still && seen) requestAnimationFrame(draw);
  else before = 0;
}

const send = (event) => { to = Math.max(8, Math.min(w - 8, event.clientX / scale)); };
road.addEventListener('pointermove', (event) => { if (event.pointerType === 'mouse') send(event); });
road.addEventListener('pointerdown', send);

measure();
Promise.all(['hare', 'lamp', 'snowfield-sky', 'snowfield-far', 'snowfield-mid', 'snowfield-near', ...PEOPLE.map((who) => `shade-${who}`)].map(load)).then(() => {
  // It comes in from the left, and as far as the first lamp by itself.
  if (still) x = lamps[0].x - 14;
  else if (to === null) to = lamps[0].x + 1;
  requestAnimationFrame(draw);
  new ResizeObserver(() => { measure(); if (still) requestAnimationFrame(draw); }).observe(road);
  new IntersectionObserver(([entry]) => {
    const was = seen;
    seen = entry.isIntersecting;
    if (seen && !was) requestAnimationFrame(draw);
  }).observe(road);
}, () => {});

// ---- The scenes. ----
const passing = new IntersectionObserver((entries) => {
  for (const { target, isIntersecting } of entries) {
    if (isIntersecting) target.classList.add('lit');
    const video = target.querySelector('video');
    if (!video || still) continue;
    if (isIntersecting) video.play().catch(() => {});
    else video.pause();
  }
}, { threshold: 0.35 });
for (const place of document.querySelectorAll('.scene, .place')) passing.observe(place);

// ---- The game: this page is one folder down from it. ----
const game = document.querySelector('#game');
const leave = game.querySelector('.leave');
const thumbs = matchMedia('(pointer: coarse)');
let frame = null, from = null;

function play() {
  if (frame) return;
  from = document.activeElement;
  for (const video of document.querySelectorAll('video')) video.pause();
  frame = document.createElement('iframe');
  frame.title = 'Tinderfoot';
  frame.allow = 'fullscreen; gamepad; autoplay; screen-wake-lock';
  frame.addEventListener('load', () => frame?.focus());
  frame.src = '../';
  game.append(frame);
  game.hidden = false;
  document.body.classList.add('playing');
  // A phone's way back leaves the game, not the page.
  history.pushState({ playing: true }, '');
  // An iPhone has no such thing, and does without.
  if (thumbs.matches) (game.requestFullscreen ?? game.webkitRequestFullscreen)?.call(game, { navigationUI: 'hide' })?.catch?.(() => {});
}
function stop(back = false) {
  if (!frame) return;
  frame.remove();
  frame = null;
  game.hidden = true;
  leave.classList.remove('open');
  document.body.classList.remove('playing');
  if (document.fullscreenElement) document.exitFullscreen().catch(() => {});
  if (!back && history.state?.playing) history.back();
  from?.focus({ preventScroll: true });
}
for (const button of document.querySelectorAll('[data-play]')) button.addEventListener('click', play);
// With a thumb there is nothing to hover, so the first tap says what it does.
let asked = 0;
leave.addEventListener('pointerup', (event) => { if (event.pointerType !== 'mouse' && !leave.classList.contains('open')) { asked = event.timeStamp; leave.classList.add('open'); setTimeout(() => leave.classList.remove('open'), 4000); } });
leave.addEventListener('click', (event) => {
  if (event.timeStamp - asked < 350) return;
  stop();
});
addEventListener('popstate', () => { if (!history.state?.playing) stop(true); });
if (location.hash === '#play') play();
