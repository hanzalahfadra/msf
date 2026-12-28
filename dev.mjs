// npm run dev    builds source/ and serves it here, rebuilding and refreshing the browser on every save
// npm run build  builds source/ and updates the live/ and preview/ folders
import { spawnSync } from 'node:child_process';
import fs from 'node:fs';
import http from 'node:http';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.dirname(fileURLToPath(import.meta.url));
const source = path.join(root, 'source');
const live = path.join(root, 'live');
const TYPES = { html: 'text/html; charset=utf-8', css: 'text/css; charset=utf-8', js: 'text/javascript; charset=utf-8', svg: 'image/svg+xml', webp: 'image/webp', jpg: 'image/jpeg', png: 'image/png', woff2: 'font/woff2', txt: 'text/plain; charset=utf-8', xml: 'application/xml' };

const read = dir => new Map(fs.readdirSync(dir).filter(f => !f.startsWith('.')).map(f => [f, fs.readFileSync(path.join(dir, f))]));

// Builds in a temporary copy, so a mistake in source/ never damages the last good version.
function build() {
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'msf-site-'));
  try {
    fs.cpSync(source, tmp, { recursive: true });
    const run = spawnSync('python3', ['build.py'], { cwd: tmp, encoding: 'utf8' });
    if (run.error) throw new Error(`Could not run python3: ${run.error.message}`);
    if (run.status !== 0) throw new Error(run.stderr.trim() || 'build.py failed');
    return { live: read(path.join(tmp, 'out/live')), preview: read(path.join(tmp, 'out/preview')) };
  } finally {
    fs.rmSync(tmp, { recursive: true, force: true });
  }
}

if (process.argv[2] === 'build') {
  try {
    for (const [name, files] of Object.entries(build())) {
      fs.mkdirSync(path.join(root, name), { recursive: true });
      for (const [file, data] of files) fs.writeFileSync(path.join(root, name, file), data);
    }
    console.log('Updated the live and preview folders.');
  } catch (e) {
    console.error(`Build failed, nothing was changed.\n${e.message}`);
    process.exitCode = 1;
  }
} else dev();

function dev() {
  let files;
  try {
    files = build().live;
  } catch (e) {
    console.error(`${e.message}\n\nCouldn't build source/, so this is the finished copy in live/ until that's fixed.\n`);
    files = read(live);
  }

  const browsers = new Set();
  const reload = '<script>new EventSource("/__reload").onmessage=()=>location.reload()</script>';

  const server = http.createServer((req, res) => {
    let name;
    try { name = decodeURIComponent(req.url.split('?')[0]).slice(1) || 'index.html'; } catch { name = ''; }
    if (name === '__reload') {
      res.writeHead(200, { 'Content-Type': 'text/event-stream', 'Cache-Control': 'no-store' });
      res.write(':\n\n');
      browsers.add(res);
      req.on('close', () => browsers.delete(res));
      return;
    }
    // /about is served from about.html, as it will be on the domain
    let status = 200;
    if (!files.has(name)) name += '.html';
    if (!files.has(name)) { status = 404; name = '404.html'; }
    let body = files.get(name) ?? 'Not found';
    if (name.endsWith('.html')) body = body.toString().replace('</body>', () => `${reload}</body>`);
    res.writeHead(status, { 'Content-Type': TYPES[name.split('.').pop()] ?? 'application/octet-stream', 'Cache-Control': 'no-store' });
    res.end(body);
  });

  let port = Number(process.env.PORT) || 4400;
  let tries = 0;
  server.on('error', e => {
    if (e.code !== 'EADDRINUSE' || ++tries > 20) throw e;
    server.listen(++port, '127.0.0.1');
  });
  server.on('listening', () => console.log(`\n  MSF Private Hire website: http://localhost:${port}\n\n  Edit files in source/ and the page refreshes when you save.\n  Press Control+C to stop.\n`));
  server.listen(port, '127.0.0.1');

  let timer;
  fs.watch(source, (_, file) => {
    if (file && (file.startsWith('.') || file === 'out')) return;
    clearTimeout(timer);
    timer = setTimeout(() => {
      try {
        files = build().live;
        console.log(`Rebuilt ${new Date().toLocaleTimeString()}`);
        for (const b of browsers) b.write('data: 1\n\n');
      } catch (e) {
        console.error(`Not updated, still showing the last good version.\n${e.message}`);
      }
    }, 150);
  });
}
