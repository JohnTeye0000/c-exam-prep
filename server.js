// Local server: serves the simulator and compiles/runs real C with `zig cc` (clang-based).
// No external services. Run:  node server.js   then open http://localhost:3000
const http = require('http');
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');
const { spawn } = require('child_process');

const PORT = process.env.PORT || 3000;
const ROOT = __dirname;
const PUB = path.join(ROOT, 'public');
const TMP = path.join(ROOT, 'tmp');
const PY = process.env.PYTHON || 'python';
fs.mkdirSync(TMP, { recursive: true });

const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.svg': 'image/svg+xml' };
let coding = [];
function loadCoding() {
  try { coding = JSON.parse(fs.readFileSync(path.join(ROOT, 'data', 'coding_full.json'), 'utf8')); } catch (e) { coding = []; }
}
loadCoding();

const compileCache = new Map(); // source hash -> {ok, exe, output}

function exec(cmd, args, { input = '', timeout = 3000, maxOut = 200000 } = {}) {
  return new Promise((resolve) => {
    const t0 = Date.now();
    let out = '', err = '', timedOut = false, killed = false, settled = false;
    let p;
    try { p = spawn(cmd, args, { windowsHide: true }); } catch (e) { return resolve({ code: -1, stdout: '', stderr: String(e), timedOut: false, ms: 0, spawnError: String(e.code || e) }); }
    p.on('error', (e) => { if (!settled) { settled = true; clearTimeout(timer); resolve({ code: -1, stdout: out, stderr: err + String(e), timedOut: false, ms: Date.now() - t0, spawnError: String(e.code || e) }); } });
    var timer = setTimeout(() => { timedOut = true; try { p.kill('SIGKILL'); } catch (e) {} }, timeout);
    p.stdout.on('data', (d) => { if (out.length < maxOut) out += d.toString('utf8'); else if (!killed) { killed = true; try { p.kill('SIGKILL'); } catch (e) {} } });
    p.stderr.on('data', (d) => { if (err.length < maxOut) err += d.toString('utf8'); });
    p.stdin.on('error', () => {});
    p.on('close', (code, signal) => { if (settled) return; settled = true; clearTimeout(timer); resolve({ code, signal, stdout: out, stderr: err, timedOut, truncated: killed, ms: Date.now() - t0, spawnError: code === -1 && !out && !err && !signal ? 'EXIT-1' : undefined }); });
    try { p.stdin.write(input); p.stdin.end(); } catch (e) {}
  });
}

async function compile(source) {
  const h = crypto.createHash('sha1').update(source).digest('hex');
  if (compileCache.has(h)) {
    const c = compileCache.get(h);
    if (c.ok && fs.existsSync(c.exe)) return c;
  }
  const src = path.join(TMP, h + '.c');
  const exe = path.join(TMP, h + '.exe');
  fs.writeFileSync(src, source);
  let r;
  for (let attempt = 0; attempt < 5; attempt++) {
    r = await exec(PY, ['-m', 'ziglang', 'cc', src, '-o', exe, '-std=gnu11', '-Wall', '-Wno-main-return-type', '-fno-sanitize=undefined', '-O0', '-lm'], { timeout: 120000 });
    if (r.code === 0 || !/AccessDenied|UnableToSpawn/.test(r.stderr || '')) break;
    await new Promise((res) => setTimeout(res, 1200));
  }
  let output = (r.stderr || '') + (r.stdout || '');
  output = output.split(src).join('main.c').split(src.replace(/\\/g, '/')).join('main.c');
  const ok = r.code === 0 && fs.existsSync(exe);
  const res = { ok, exe, output: output.trim(), ms: r.ms };
  compileCache.set(h, res);
  setTimeout(() => { try { fs.unlinkSync(src); } catch (e) {} }, 1000);
  return res;
}

function describeExit(r) {
  if (r.timedOut) return 'Time limit exceeded (possible infinite loop)';
  if (r.truncated) return 'Output limit exceeded';
  const c = r.code >>> 0;
  if (c === 0xC0000005 || c === 3221225477) return 'Runtime error: segmentation fault / invalid memory access';
  if (c === 0xC00000FD) return 'Runtime error: stack overflow (infinite recursion?)';
  if (c === 0xC0000094) return 'Runtime error: integer division by zero';
  if (c === 3 ) return 'Runtime error: program aborted';
  if (r.signal) return 'Runtime error: ' + r.signal;
  return r.code === 0 ? '' : 'Program exited with code ' + r.code;
}

const norm = (s) => s.replace(/\r/g, '').split('\n').map((l) => l.replace(/[ \t]+$/g, '')).join('\n').replace(/\n+$/g, '');

async function execRetry(exe, input, timeout) {
  let r;
  for (let i = 0; i < 10; i++) {
    r = await exec(exe, [], { input, timeout });
    if (!r.spawnError) break;
    await new Promise((res) => setTimeout(res, 500));
  }
  return r;
}

async function runCode(code, stdin) {
  const c = await compile(code);
  if (!c.ok) return { compile: { ok: false, output: c.output, ms: c.ms } };
  const r = await execRetry(c.exe, stdin || '', 4000);
  return { compile: { ok: true, output: c.output, ms: c.ms }, run: { stdout: r.stdout, stderr: r.stderr, code: r.code, timedOut: r.timedOut, status: describeExit(r), ms: r.ms } };
}

async function judge(q, code) {
  const results = [];
  let compileInfo = null;
  for (let i = 0; i < q.tests.length; i++) {
    const t = q.tests[i];
    const src = code + (q.harness ? '\n' + (t.harness != null ? t.harness : q.harness[0] || '') : '');
    const c = await compile(src);
    if (!compileInfo) compileInfo = { ok: c.ok, output: c.output };
    if (!c.ok) { compileInfo = { ok: false, output: c.output }; break; }
    const r = await execRetry(c.exe, t.input || '', 3000);
    const status = describeExit(r);
    const pass = !r.timedOut && !r.truncated && norm(r.stdout) === norm(t.expected) && (r.code === 0 || (r.code !== 0 && !status.startsWith('Runtime') && !status.startsWith('Time') && r.code === 0));
    const passed = !r.timedOut && !r.truncated && norm(r.stdout) === norm(t.expected) && r.code === 0;
    results.push({ pass: passed, hidden: !!t.hidden, input: t.hidden ? null : t.input, expected: t.hidden ? null : t.expected, actual: t.hidden ? null : r.stdout.slice(0, 3000), status, weight: t.weight || 1, ms: r.ms });
  }
  return { compile: compileInfo, results };
}

function readBody(req) {
  return new Promise((resolve, reject) => {
    let b = '';
    req.on('data', (d) => { b += d; if (b.length > 2e6) { reject(new Error('too large')); req.destroy(); } });
    req.on('end', () => { try { resolve(JSON.parse(b || '{}')); } catch (e) { reject(e); } });
  });
}
const send = (res, code, obj) => { res.writeHead(code, { 'Content-Type': 'application/json' }); res.end(JSON.stringify(obj)); };

const server = http.createServer(async (req, res) => {
  try {
    const url = new URL(req.url, 'http://localhost');
    if (req.method === 'POST' && url.pathname === '/api/run') {
      const { code, stdin } = await readBody(req);
      return send(res, 200, await runCode(String(code || ''), String(stdin || '')));
    }
    if (req.method === 'POST' && url.pathname === '/api/judge') {
      const { qid, code } = await readBody(req);
      const q = coding.find((x) => x.id === qid);
      if (!q) return send(res, 404, { error: 'unknown question' });
      return send(res, 200, await judge(q, String(code || '')));
    }
    if (req.method === 'POST' && url.pathname === '/api/runq') { // run with public harness (for "Run" on function questions)
      const { qid, code, stdin } = await readBody(req);
      const q = coding.find((x) => x.id === qid);
      const src = String(code || '') + (q && q.harness ? '\n' + q.harness[0] : '');
      return send(res, 200, await runCode(src, String(stdin || '')));
    }
    if (url.pathname === '/api/coding') {
      return send(res, 200, coding.map(({ tests, solution, alt, explain, steps, mistakes, ...rest }) => ({ ...rest, samples: tests.filter((t) => !t.hidden).map(({ input, expected }) => ({ input, expected })), nTests: tests.length, nHidden: tests.filter((t) => t.hidden).length })));
    }
    if (url.pathname.startsWith('/api/solution/')) {
      const q = coding.find((x) => x.id === decodeURIComponent(url.pathname.split('/').pop()));
      return q ? send(res, 200, { solution: q.solution, alt: q.alt || null, explain: q.explain, steps: q.steps, concepts: q.concepts, mistakes: q.mistakes }) : send(res, 404, {});
    }
    if (url.pathname === '/api/health') return send(res, 200, { ok: true });
    let f = url.pathname === '/' ? '/index.html' : decodeURIComponent(url.pathname);
    const fp = path.normalize(path.join(PUB, f));
    if (!fp.startsWith(PUB) || !fs.existsSync(fp) || fs.statSync(fp).isDirectory()) { res.writeHead(404); return res.end('Not found'); }
    res.writeHead(200, { 'Content-Type': MIME[path.extname(fp)] || 'application/octet-stream', 'Cache-Control': 'no-cache' });
    fs.createReadStream(fp).pipe(res);
  } catch (e) { send(res, 500, { error: String(e.message || e) }); }
});
server.listen(PORT, '127.0.0.1', () => console.log('C exam simulator on http://localhost:' + PORT));
