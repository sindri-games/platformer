// Plays the start of the game in a real browser, from the keyboard: PLAY, awake
// in the cold hearth, and to the right through the kitchen, each of which the
// game writes down in its save.
//
//   node tools/browser/play.mjs EXPORT PICTURE [webgl2]
//
// EXPORT is what `sindri-export --base /platformer/` wrote, with the player in
// its `pkg`. `webgl2` withholds WebGPU, as many phones do. SINDRI_BROWSER is the
// engine's scripts/browser, with its packages installed.
import { createServer } from 'node:http';
import { readFile } from 'node:fs/promises';
import { createRequire } from 'node:module';
import { extname, join, normalize, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const [root, picture, mode] = process.argv.slice(2);
const webgl2 = mode === 'webgl2';
const engine = resolve(process.env.SINDRI_BROWSER ?? '../sindri-engine/scripts/browser');
const { chromium } = createRequire(join(engine, 'here.js'))('playwright');
const { imageStatistics } = await import(pathToFileURL(join(engine, 'png.mjs')).href);
// Without a graphics card WebGPU takes seconds over a frame of the full size,
// and a picture of the page waits for several. What it costs is its pixels.
const [WIDTH, HEIGHT] = webgl2 ? [960, 540] : [480, 270];
const BASE = '/platformer/';
const SAVE = 'sindri.title.save';
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.wasm': 'application/wasm' };

const server = createServer(async (request, response) => {
  let path = normalize(decodeURIComponent(new URL(request.url, 'http://game').pathname));
  if (path.endsWith('/')) path += 'index.html';
  try {
    if (!path.startsWith(BASE)) throw new Error('outside the game');
    const body = await readFile(join(root, path.slice(BASE.length)));
    const type = TYPES[extname(path)] ?? 'application/octet-stream';
    response.writeHead(200, { 'content-type': type }).end(body);
  } catch {
    response.writeHead(404).end();
  }
});
await new Promise((done) => server.listen(0, '127.0.0.1', done));

const browser = await chromium.launch({
  args: [
    '--enable-unsafe-webgpu',
    '--enable-features=Vulkan',
    '--use-angle=vulkan',
    '--use-vulkan=swiftshader',
    '--enable-gpu',
    '--ignore-gpu-blocklist',
    '--no-sandbox',
  ],
});
const problems = [];
try {
  const page = await browser.newPage({ viewport: { width: WIDTH, height: HEIGHT } });
  page.on('pageerror', (error) => problems.push(error.message));
  page.on('console', (line) => line.type() === 'error' && problems.push(line.text()));
  page.on('response', (r) => r.status() >= 400 && problems.push(`${r.status()} ${r.url()}`));
  if (webgl2) {
    await page.addInitScript(() => {
      if (window.GPU) GPU.prototype.requestAdapter = () => Promise.resolve(null);
    });
  }
  await page.goto(`http://127.0.0.1:${server.address().port}${BASE}`);
  const ready = () => !document.querySelector('#sindri-loading');
  await page.waitForFunction(ready, null, { timeout: 90_000 });
  const saved = () =>
    page.evaluate((key) => JSON.parse(localStorage.getItem(key) ?? '{}').values ?? {}, SAVE);
  // Until something is saved, doing something over and over. Drawn without a GPU,
  // a busy machine plays it at a fraction of its pace: it is given time to.
  const until = async (what, key, act) => {
    for (const end = Date.now() + 240_000; Date.now() < end; ) {
      await act();
      if ((await saved())[key] === true) return console.log(what);
    }
    throw new Error(`never ${what}: ${JSON.stringify(await saved())}`);
  };
  // A key that comes and goes within one frame is never seen, and a frame can
  // take longer than any press: it is held for some of them as well as a time.
  const frames = (count) =>
    page.evaluate(
      (left) =>
        new Promise((done) => {
          const next = () => (left-- > 0 ? requestAnimationFrame(next) : done());
          next();
        }),
      count,
    );
  const hold = async (key, time) => {
    await page.keyboard.down(key);
    await Promise.all([page.waitForTimeout(time), frames(3)]);
    await page.keyboard.up(key);
    await Promise.all([page.waitForTimeout(250), frames(3)]);
  };
  // The grate the hare wakes by, looked at; then a few steps at a time, looking
  // at whatever there is on the way, as far as the plates in the dresser. Space
  // puts away what is being read.
  const look = async () => {
    await hold('ArrowUp', 150);
    await Promise.all([page.waitForTimeout(500), frames(3)]);
    await hold('Space', 150);
  };
  await until('awake in the cold hearth', 'look_8_0', async () => {
    await hold('Enter', 150);
    await look();
  });
  // A step can be a long one, and go past them: then it is back the other way.
  let steps = 0;
  await until('through the kitchen', 'look_8_3', async () => {
    await hold(Math.floor(steps++ / 24) % 2 ? 'ArrowLeft' : 'ArrowRight', 150);
    await look();
  });
  await page.waitForTimeout(1500);
  const drawn = imageStatistics(await page.screenshot({ path: picture }));
  if (drawn.colors < 50) problems.push(`next to nothing was drawn: ${drawn.colors} colours`);
  if (problems.length) throw new Error(problems.join('\n'));
} finally {
  await browser.close();
  server.close();
}
