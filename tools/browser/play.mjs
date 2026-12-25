// Plays the start of the game in a real browser, from the keyboard: PLAY, then
// to the right and hopping until the next square of the map has been seen,
// which the game writes down in its save. Then the start of the story.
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
  // Until something is saved, doing something over and over.
  const until = async (what, key, act) => {
    for (const end = Date.now() + 90_000; Date.now() < end; ) {
      await act();
      if ((await saved())[key] === true) return console.log(what);
    }
    throw new Error(`never ${what}: ${JSON.stringify(await saved())}`);
  };
  const hold = async (key, time) => {
    await page.keyboard.down(key);
    await page.waitForTimeout(time);
    await page.keyboard.up(key);
    await page.waitForTimeout(250);
  };
  await until('in the frostwood', 'been_1', () => hold('Enter', 150));
  await page.keyboard.down('ArrowRight');
  await until('in the next square of the map', 'seen_1_1_1', () => hold('Space', 350));
  await page.keyboard.up('ArrowRight');
  const drawn = imageStatistics(await page.screenshot({ path: picture }));
  if (drawn.colors < 50) problems.push(`next to nothing was drawn: ${drawn.colors} colours`);
  // And the story: from the title, by its button, to the first thing said.
  await page.reload();
  await page.waitForFunction(ready, null, { timeout: 90_000 });
  await page.waitForTimeout(500);
  await page.mouse.click(WIDTH * 0.5, HEIGHT * 0.585);
  await until('awake in the cold hearth', 'story_line_8_0', () => hold('Enter', 150));
  await page.keyboard.down('ArrowRight');
  await until('through the kitchen', 'story_line_8_1', () => page.waitForTimeout(250));
  await page.keyboard.up('ArrowRight');
  await page.waitForTimeout(1500);
  const told = imageStatistics(await page.screenshot({ path: picture.replace(/(\.\w+)?$/, '-story$1') }));
  if (told.colors < 50) problems.push(`next to nothing of the story was drawn: ${told.colors} colours`);
  if (problems.length) throw new Error(problems.join('\n'));
} finally {
  await browser.close();
  server.close();
}
