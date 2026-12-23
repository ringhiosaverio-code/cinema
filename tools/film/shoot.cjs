#!/usr/bin/env node
/**
 * GIRA – films a directed episode frame by frame (24 fps) through the same Reel used by the site.
 *   node tools/film/shoot.cjs --url http://localhost:5199/tools/film/scene.html --out DIR --scenes a,b,c [--from s] [--to s] [--jobs 4] [--scale 1.5] [--set 1]
 * Every scene is cut into short pieces filmed in parallel and stored as DIR/<scene>_<n>.mkv, then joined in DIR/<scene>.mkv.
 * Pieces already on disk are kept, so an interrupted shoot goes on from where it stopped.
 */
const { chromium } = require('playwright'), fs = require('fs'), path = require('path'), cp = require('child_process');
const A = {}; process.argv.slice(2).forEach((x, i, a) => { if (x.startsWith('--')) A[x.slice(2)] = a[i + 1] && !a[i + 1].startsWith('--') ? a[i + 1] : true; });
const FPS = 24, LEN = 72, out = A.out, scenes = A.scenes.split(','), jobs = +(A.jobs ?? 4), scale = +(A.scale ?? 1.5), W = 1280, H = 720; fs.mkdirSync(out, { recursive: true });
const load = async (b, s) => { const c = await b.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: scale }), p = await c.newPage(); p.on('pageerror', e => console.log('ERRORE', s, e.message)); await p.goto(`${A.url}#s=${s}&dpr=${scale}&set=${A.set ?? 1}`); await p.waitForFunction(() => window.ready, null, { timeout: 180000 }); return p; };
(async () => {
  const t0 = Date.now(), todo = {}, dur = {}; const b0 = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p0 = await (await b0.newContext()).newPage(); for (const s of scenes) { await p0.goto('about:blank'); await p0.goto(`${A.url}#s=${s}&plan=1`); await p0.waitForFunction(() => window.tl); dur[s] = await p0.evaluate(() => window.tl().duration); } await b0.close();
  let total = 0, done = 0, held = 0; for (const s of scenes) { const n = Math.round(dur[s] * FPS), a = Math.round((A.from ?? 0) * FPS), z = Math.min(n, A.to ? Math.round(A.to * FPS) : n); todo[s] = []; for (let f = a; f < z; f += LEN) { const e = Math.min(z, f + LEN), file = path.join(out, `${s}_${String(f).padStart(5, '0')}.mkv`); if (fs.existsSync(file)) continue; todo[s].push({ s, f, e, file }); total += e - f; } }
  console.log('fotogrammi da girare', total, JSON.stringify(dur)); const next = cur => { if (cur && todo[cur].length) return todo[cur].shift(); const s = scenes.filter(x => todo[x].length).sort((x, y) => (todo[y].length / (1 + (busy[y] ?? 0))) - (todo[x].length / (1 + (busy[x] ?? 0))))[0]; return s ? todo[s].shift() : null; }, busy = {};
  const tick = setInterval(() => { const m = (Date.now() - t0) / 60000; console.log(`${done}/${total} fotogrammi, ${m.toFixed(1)} min, ancora circa ${done ? (m / done * (total - done)).toFixed(0) : '?'} min`); }, 60000);
  await Promise.all(Array.from({ length: jobs }, async (_, w) => {
    await new Promise(r => setTimeout(r, w * 1500)); const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }); let cur = null, p = null;
    for (let j; (j = next(cur));) { if (j.s !== cur) { if (cur) busy[cur]--; busy[j.s] = (busy[j.s] ?? 0) + 1; if (p) await p.context().close(); p = await load(b, j.s); cur = j.s; }
      const tmp = j.file.replace('.mkv', '.part.mkv'), ff = cp.spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-preset', 'ultrafast', '-crf', '10', '-pix_fmt', 'yuv420p', '-threads', '1', tmp], { stdio: ['pipe', 'inherit', 'inherit'] }); let last = null;
      for (let f = j.f; f < j.e; f++) { if (last && last.hold === f) { held++; } else { const h = await p.evaluate(t => { window.show(t); return window.reel.held(t); }, f / FPS); last = { buf: await p.screenshot({ type: 'jpeg', quality: 95 }), hold: h && f % 2 === 0 ? f + 1 : -1 }; } if (!ff.stdin.write(last.buf)) await new Promise(r => ff.stdin.once('drain', r)); done++; }
      ff.stdin.end(); await new Promise((r, x) => ff.on('close', c => c ? x(new Error('ffmpeg ' + c)) : r())); fs.renameSync(tmp, j.file); }
    await b.close(); })); clearInterval(tick);
  if (!A.from && !A.to) for (const s of scenes) { const L = fs.readdirSync(out).filter(f => f.startsWith(s + '_') && f.endsWith('.mkv') && !f.includes('.part')).sort(); fs.writeFileSync(path.join(out, s + '.txt'), L.map(f => `file '${f}'`).join('\n')); cp.execFileSync('ffmpeg', ['-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', path.join(out, s + '.txt'), '-c', 'copy', path.join(out, s + '.mkv')]); }
  const m = (Date.now() - t0) / 1000; console.log(`finito: ${done} fotogrammi (${held} tenuti a due) in ${m.toFixed(0)} s, ${(m / Math.max(1, done)).toFixed(3)} s per fotogramma`);
})().catch(e => { console.error(e); process.exit(1); });
