// Compiler worker: clang + wasm-ld (WebAssembly builds by the wasm-clang project, Apache-2.0) turn C into a wasm module.
self.importScripts('shared.js', 'loader.js');
let diag = '';
const BASE = self.location.href.replace(/[^/]*$/, '');
const api = new API({
  readBuffer: (f) => loadBuffer(BASE + f),
  compileStreaming: (f) => loadModule(BASE + f),
  hostWrite: (s) => { diag += s; },
  clang: 'clang.wasm', lld: 'lld.wasm', memfs: 'memfs.wasm', sysroot: 'sysroot.tar',
});
self.onmessage = async (e) => {
  const { id, source } = e.data; const t0 = Date.now();
  try {
    diag = '';
    const wasm = await api.buildC(source);
    const output = diag.replace(/\x1b\[[0-9;]*m/g, '').replace(/main\.c:/g, 'main.c:').trim();
    self.postMessage({ id, ok: !!wasm, output, wasm, ms: Date.now() - t0, timing: api.timing }, wasm ? [wasm] : []);
  } catch (err) {
    self.postMessage({ id, ok: false, output: 'Internal compiler error: ' + err.message, wasm: null, ms: Date.now() - t0 });
  }
};
// Warm up: load + compile clang and lld and run one tiny build, so the first real compile is fast.
api.buildC('int main(void){return 0;}').catch(() => {}).then(() => self.postMessage({ id: 'boot' }));
