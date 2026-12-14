'use strict';
// Static-hosting mode. If the Node server is not there (e.g. GitHub Pages), U.api is replaced by an
// in-browser implementation: C is compiled by clang built for WebAssembly (see wasm/ and README).
const Engine = (() => {
  let coding = null, ccw = null, ready = null, chain = Promise.resolve(), seq = 0;
  const pending = new Map(), cache = new Map();
  const norm = (s) => s.replace(/\r/g, '').split('\n').map((l) => l.replace(/[ \t]+$/g, '')).join('\n').replace(/\n+$/g, '');

  function startCompiler() {
    if (ready) return ready;
    ccw = new Worker('wasm/cc-worker.js');
    ready = new Promise((res) => {
      ccw.onmessage = (e) => {
        if (e.data.id === 'boot') return res();
        const p = pending.get(e.data.id); if (p) { pending.delete(e.data.id); p(e.data); }
      };
    });
    return ready;
  }
  function compile(source) {
    if (cache.has(source)) return Promise.resolve(cache.get(source));
    const job = chain.then(async () => {
      await startCompiler();
      const id = ++seq;
      const r = await new Promise((res) => { pending.set(id, res); ccw.postMessage({ id, source }); });
      if (cache.size > 40) cache.clear();
      cache.set(source, r);
      return r;
    });
    chain = job.catch(() => {});
    return job;
  }
  function execute(wasm, stdin, timeout) {
    return new Promise((resolve) => {
      const w = new Worker('wasm/run-worker.js');
      const t = setTimeout(() => { w.terminate(); resolve({ stdout: '', stderr: '', code: -1, timedOut: true, status: 'Time limit exceeded (possible infinite loop)', ms: timeout }); }, timeout);
      w.onmessage = (e) => { clearTimeout(t); w.terminate(); resolve(e.data); };
      w.onerror = (e) => { clearTimeout(t); w.terminate(); resolve({ stdout: '', stderr: '', code: -1, status: 'Runtime error: ' + (e.message || 'failed to start'), ms: 0 }); };
      w.postMessage({ wasm: wasm.slice(0), stdin: stdin || '' });
    });
  }
  async function runCode(code, stdin) {
    const c = await compile(code);
    if (!c.ok) return { compile: { ok: false, output: c.output, ms: c.ms } };
    const r = await execute(c.wasm, stdin, 4000);
    return { compile: { ok: true, output: c.output, ms: c.ms }, run: r };
  }
  async function judge(q, code) {
    const results = []; let info = null;
    const runs = [];
    for (const t of q.tests) {
      const src = code + (q.harness ? '\n' + (t.harness != null ? t.harness : q.harness[0] || '') : '');
      const c = await compile(src);
      if (!info) info = { ok: c.ok, output: c.output };
      if (!c.ok) { info = { ok: false, output: c.output }; break; }
      // all tests of one question run at the same time, each in its own worker
      runs.push(execute(c.wasm, t.input || '', 3000).then((r) => {
        const pass = !r.timedOut && norm(r.stdout) === norm(t.expected) && r.code === 0;
        return { pass, hidden: !!t.hidden, input: t.hidden ? null : t.input, expected: t.hidden ? null : t.expected, actual: t.hidden ? null : r.stdout.slice(0, 3000), status: r.status, weight: t.weight || 1, ms: r.ms };
      }));
    }
    results.push(...(await Promise.all(runs)));
    return { compile: info, results };
  }
  const byId = (id) => coding.find((x) => x.id === id);

  async function api(path, body) {
    if (path === '/api/coding') return coding.map(({ tests, solution, alt, explain, steps, mistakes, ...rest }) => ({ ...rest, samples: tests.filter((t) => !t.hidden).map(({ input, expected }) => ({ input, expected })), nTests: tests.length, nHidden: tests.filter((t) => t.hidden).length }));
    if (path.startsWith('/api/solution/')) { const q = byId(decodeURIComponent(path.split('/').pop())); return q ? { solution: q.solution, alt: q.alt || null, explain: q.explain, steps: q.steps, concepts: q.concepts, mistakes: q.mistakes } : {}; }
    if (path === '/api/run') return runCode(String(body.code || ''), String(body.stdin || ''));
    if (path === '/api/runq') { const q = byId(body.qid); return runCode(String(body.code || '') + (q && q.harness ? '\n' + q.harness[0] : ''), String(body.stdin || '')); }
    if (path === '/api/judge') { const q = byId(body.qid); return q ? judge(q, String(body.code || '')) : { error: 'unknown question' }; }
    return { error: 'not found' };
  }

  async function install() {
    try { const r = await fetch('api/health'); if (r.ok && (await r.json()).ok) return 'server'; } catch (e) { /* no server */ }
    coding = await (await fetch('data/coding_pages.json')).json();
    U.api = api;
    startCompiler(); // preload in the background while the student reads the question
    return 'browser';
  }
  return { install };
})();
