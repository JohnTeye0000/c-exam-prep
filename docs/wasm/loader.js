// Fetches wasm files through the Cache API (kept between visits) and compiles them as a stream when possible.
const WASM_CACHE = 'cexam-wasm-v2';
async function cachedResponse(url) {
  try {
    const c = await caches.open(WASM_CACHE);
    let r = await c.match(url);
    if (!r) { const f = await fetch(url); if (!f.ok) throw new Error('fetch ' + url + ' ' + f.status); await c.put(url, f.clone()); r = await c.match(url); }
    return r;
  } catch (e) { return fetch(url); }
}
async function loadBuffer(url) { return (await cachedResponse(url)).arrayBuffer(); }
async function loadModule(url) {
  const r = await cachedResponse(url);
  try { return await WebAssembly.compileStreaming(r.clone()); } catch (e) { return WebAssembly.compile(await r.arrayBuffer()); }
}
