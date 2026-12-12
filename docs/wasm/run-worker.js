// Runner worker: executes one compiled program with its stdin; the main thread kills it on timeout.
self.importScripts('shared.js');
const BASE = self.location.href.replace(/[^/]*$/, '');
self.onmessage = async (e) => {
  const { wasm, stdin } = e.data; const t0 = Date.now();
  let out = '', err = '', size = 0, over = false;
  const memfs = new API.MemFS({
    compileStreaming: async (f) => WebAssembly.compile(await (await fetch(BASE + f)).arrayBuffer()),
    hostWrite: (s, fd) => { size += s.length; if (size > 200000) { over = true; throw new Error('Output limit exceeded'); } if (fd === 2) err += s; else out += s; },
    memfsFilename: 'memfs', stdinStr: stdin || '',
  });
  await memfs.ready;
  memfs.setStdinStr(stdin || '');
  const app = new API.App(await WebAssembly.compile(wasm), memfs, 'a.out');
  await app.run();
  let status = '';
  const t = app.trap;
  if (over || (t && /Output limit/.test(t.message))) status = 'Output limit exceeded';
  else if (t instanceof RangeError) status = 'Runtime error: stack overflow (infinite recursion?)';
  else if (t) status = 'Runtime error: ' + (/divide|remainder/i.test(t.message) ? 'integer division by zero' : /unreachable/i.test(t.message) ? 'program aborted' : /out of bounds/i.test(t.message) ? 'invalid memory access' : t.message);
  else if (app.exitCode !== 0) status = 'Program exited with code ' + app.exitCode;
  self.postMessage({ stdout: out, stderr: err, code: app.exitCode, status, ms: Date.now() - t0 });
};
