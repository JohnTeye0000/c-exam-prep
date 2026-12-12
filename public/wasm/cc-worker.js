// Compiler worker: clang + wasm-ld (WebAssembly builds by the wasm-clang project, Apache-2.0) turn C into a wasm module.
self.importScripts('shared.js');
let diag = '';
const BASE = self.location.href.replace(/[^/]*$/, '');
const api = new API({
  readBuffer: async (f) => (await fetch(BASE + f)).arrayBuffer(),
  compileStreaming: async (f) => WebAssembly.compile(await (await fetch(BASE + f)).arrayBuffer()),
  hostWrite: (s) => { diag += s; },
  clang: 'clang', lld: 'lld', memfs: 'memfs', sysroot: 'sysroot.tar',
});
self.onmessage = async (e) => {
  const { id, source } = e.data; const t0 = Date.now();
  try {
    diag = '';
    const wasm = await api.buildC(source);
    const output = diag.replace(/\x1b\[[0-9;]*m/g, '').replace(/main\.c:/g, 'main.c:').trim();
    self.postMessage({ id, ok: !!wasm, output, wasm, ms: Date.now() - t0 }, wasm ? [wasm] : []);
  } catch (err) {
    self.postMessage({ id, ok: false, output: 'Internal compiler error: ' + err.message, wasm: null, ms: Date.now() - t0 });
  }
};
self.postMessage({ id: 'boot' });
