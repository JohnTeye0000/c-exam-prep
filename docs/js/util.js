'use strict';
const U = (() => {
  const esc = (s) => String(s == null ? '' : s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const KW = /\b(int|char|short|long|float|double|void|unsigned|signed|const|static|volatile|struct|union|enum|typedef|if|else|for|while|do|switch|case|default|break|continue|return|sizeof|goto|register|extern|uint8_t|uint16_t|uint32_t|int8_t|int16_t|int32_t|size_t|NULL)\b/g;
  function hl(code) {
    // tokenise strings/comments/preprocessor first so keywords inside them are not coloured
    const out = [];
    const re = /(\/\*[\s\S]*?\*\/|\/\/[^\n]*)|("(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*')|(^[ \t]*#[^\n]*)/gm;
    let last = 0, m;
    const plain = (t) => esc(t).replace(KW, '<span class="k">$1</span>').replace(/\b(0x[0-9A-Fa-f]+|\d+\.?\d*[uUlLfF]*)\b/g, '<span class="n">$1</span>');
    while ((m = re.exec(code))) {
      out.push(plain(code.slice(last, m.index)));
      if (m[1]) out.push('<span class="c">' + esc(m[1]) + '</span>');
      else if (m[2]) out.push('<span class="s">' + esc(m[2]) + '</span>');
      else out.push('<span class="p">' + esc(m[3]) + '</span>');
      last = m.index + m[0].length;
    }
    out.push(plain(code.slice(last)));
    return out.join('');
  }
  const codeBlock = (c) => (c ? '<pre class="code">' + hl(c) + '</pre>' : '');
  const fmtTime = (sec) => { sec = Math.max(0, Math.round(sec)); const h = Math.floor(sec / 3600), m = Math.floor((sec % 3600) / 60), s = sec % 60; return (h ? h + ':' + String(m).padStart(2, '0') : m) + ':' + String(s).padStart(2, '0'); };
  function shuffle(a, rnd = Math.random) { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; }
  function weightedSample(items, weightFn, n) {
    const pool = items.map((x) => ({ x, w: Math.max(0.0001, weightFn(x)) })); const res = [];
    while (res.length < n && pool.length) {
      const tot = pool.reduce((s, p) => s + p.w, 0); let r = Math.random() * tot, i = 0;
      for (; i < pool.length; i++) { r -= pool[i].w; if (r <= 0) break; }
      i = Math.min(i, pool.length - 1); res.push(pool[i].x); pool.splice(i, 1);
    }
    return res;
  }
  let toastT;
  function toast(msg) { const t = document.getElementById('toast'); t.textContent = msg; t.hidden = false; clearTimeout(toastT); toastT = setTimeout(() => (t.hidden = true), 2600); }
  const pct = (a, b) => (b ? Math.round((100 * a) / b) : 0);
  const barCls = (p) => (p >= 75 ? 'hi' : p >= 50 ? 'mid' : 'lo');
  const bar = (p) => `<div class="bar"><i class="${barCls(p)}" style="width:${Math.max(2, p)}%"></i></div>`;
  const srcBadge = (q) => (q.source === 'VClass quiz' ? '<span class="badge vc">VClass quiz &middot; original</span>' : q.source === 'Question bank' ? '<span class="badge orig">Question bank &middot; original</span>' : '<span class="badge gen">Generated variation</span>');
  const diffBadge = (d) => `<span class="badge ${d[0]}">${d}</span>`;
  // wrap a snippet so it can be run in the sandbox
  function wrapSnippet(code) {
    if (/\bmain\s*\(/.test(code)) return /#include/.test(code) ? code : '#include <stdio.h>\n#include <stdint.h>\n#include <string.h>\n#include <math.h>\n#include <stdlib.h>\n' + code;
    return '#include <stdio.h>\n#include <stdint.h>\n#include <string.h>\n#include <math.h>\n#include <stdlib.h>\n\nint main(void)\n{\n' + code.split('\n').map((l) => '    ' + l).join('\n') + '\n    return 0;\n}\n';
  }
  // very small C re-indenter
  function formatC(code) {
    const lines = code.replace(/\r/g, '').split('\n'); let depth = 0, inBlock = false; const out = [];
    for (let raw of lines) {
      const line = raw.trim();
      if (!line) { out.push(''); continue; }
      let s = line.replace(/"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'/g, '""').replace(/\/\/.*$/, '');
      if (inBlock) { out.push(' '.repeat(depth * 4 + 1) + line); if (s.includes('*/')) inBlock = false; continue; }
      if (s.includes('/*') && !s.includes('*/')) inBlock = true;
      s = s.replace(/\/\*.*?\*\//g, '');
      const opens = (s.match(/[{(]/g) || []).length, closes = (s.match(/[})]/g) || []).length;
      let lead = 0; const m = s.match(/^[})\s]*/)[0]; lead = (m.match(/[})]/g) || []).length;
      const d = Math.max(0, depth - lead);
      const isLabel = /^(case\b.*|default)\s*:/.test(s);
      out.push(' '.repeat(Math.max(0, (isLabel ? d - 0 : d)) * 4) + line);
      depth = Math.max(0, depth + opens - closes);
    }
    return out.join('\n');
  }
  function classifyError(text) {
    const r = []; const t = text || '';
    if (/expected ';'|expected ';' after/.test(t)) r.push('Missing semicolon');
    if (/undeclared identifier/.test(t)) r.push('Undeclared variable or function');
    if (/call to undeclared library function|implicit declaration/.test(t)) r.push('Missing #include / function prototype');
    if (/format specifies type|format '%/.test(t)) r.push('printf/scanf format does not match type');
    if (/expected '}'|expected '\)'|unterminated|missing terminating|expected expression|extraneous/.test(t)) r.push('Unbalanced braces, brackets or quotes');
    if (/redefinition|conflicting types/.test(t)) r.push('Duplicate or conflicting definition');
    if (/undefined symbol|undefined reference|WinMain/.test(t)) r.push('Linker: missing function definition or main');
    if (/incompatible (pointer|integer)|incompatible/.test(t)) r.push('Type / pointer mismatch');
    if (/too few arguments|too many arguments/.test(t)) r.push('Wrong number of function arguments');
    if (/assignment to|lvalue|read-only/.test(t)) r.push('Illegal assignment');
    if (!r.length && t.trim()) r.push('Other compile error');
    return r;
  }
  const api = async (path, body) => {
    const r = await fetch(path, body ? { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) } : undefined);
    return r.json();
  };
  const fmtDate = (ts) => new Date(ts).toLocaleString('en-GB', { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric', hour: 'numeric', minute: '2-digit' });
  const fmtDur = (sec) => { sec = Math.max(0, Math.round(sec)); const h = Math.floor(sec / 3600), m = Math.floor((sec % 3600) / 60), s = sec % 60; const p = []; if (h) p.push(h + (h === 1 ? ' hour' : ' hours')); if (m) p.push(m + (m === 1 ? ' min' : ' mins')); if (s || !p.length) p.push(s + (s === 1 ? ' sec' : ' secs')); return p.join(' '); };
  return { fmtDate, fmtDur, esc, hl, codeBlock, fmtTime, shuffle, weightedSample, toast, pct, bar, barCls, srcBadge, diffBadge, wrapSnippet, formatC, classifyError, api };
})();
