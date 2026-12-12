'use strict';
// Progress dashboard: MY WEAKNESSES and RECOMMENDED PRACTICE, computed from localStorage history.
const Dash = (() => {
  const median = (a) => { if (!a.length) return 0; const s = a.slice().sort((x, y) => x - y); return s[Math.floor(s.length / 2)]; };
  function analyse() {
    const d = Store.data();
    const at = d.attempts.filter((a) => a.correct != null);
    const topics = {}, kinds = {}, diffs = {};
    for (const a of at) {
      for (const [m, k] of [[topics, a.topic], [kinds, a.kind], [diffs, a.diff]]) { const e = (m[k] = m[k] || { n: 0, ok: 0 }); e.n++; if (a.correct) e.ok++; }
    }
    // slow questions: time well above the median for answered questions (at least 40s)
    const med = median(at.map((a) => a.ms).filter((x) => x > 0));
    const slowMap = {};
    for (const a of at) if (a.ms > Math.max(40000, med * 2)) { const e = (slowMap[a.qid] = slowMap[a.qid] || { ms: 0, n: 0 }); e.ms += a.ms; e.n++; }
    const slow = Object.entries(slowMap).map(([qid, v]) => ({ qid, avg: v.ms / v.n })).sort((a, b) => b.avg - a.avg).slice(0, 5);
    // coding
    const ctopic = {}, mistakes = {};
    for (const c of d.coding) { const e = (ctopic[c.topic] = ctopic[c.topic] || { passed: 0, total: 0, n: 0, solved: 0 }); e.passed += c.passed; e.total += c.total; e.n++; if (c.passed === c.total) e.solved++; (c.errs || []).forEach((m) => (mistakes[m] = (mistakes[m] || 0) + 1)); }
    // theory vs implementation gap
    const gap = [];
    for (const [t, e] of Object.entries(ctopic)) { const o = topics[t]; if (o && o.n >= 3 && e.total && o.ok / o.n >= 0.7 && e.passed / e.total < 0.5) gap.push({ topic: t, obj: U.pct(o.ok, o.n), code: U.pct(e.passed, e.total) }); }
    // repeatedly wrong questions
    const wrongCount = {}; for (const a of at) if (a.correct === false) wrongCount[a.qid] = (wrongCount[a.qid] || 0) + 1;
    const stillWrong = Object.keys(wrongCount).filter((id) => { const last = [...at].reverse().find((a) => a.qid === id); return last && last.correct === false; });
    return { d, at, topics, kinds, diffs, slow, ctopic, mistakes, gap, stillWrong, wrongCount };
  }

  function render(host) {
    const A = analyse(); const d = A.d;
    const nObj = A.at.length, okObj = A.at.filter((a) => a.correct).length;
    const cTests = d.coding.reduce((s, c) => s + c.total, 0), cPass = d.coding.reduce((s, c) => s + c.passed, 0);
    const weakTopics = Object.entries(A.topics).filter(([, v]) => v.n >= 3).map(([t, v]) => ({ t, pct: U.pct(v.ok, v.n), n: v.n })).sort((a, b) => a.pct - b.pct);
    const weak = weakTopics.filter((x) => x.pct < 70);
    const mist = Object.entries(A.mistakes).sort((a, b) => b[1] - a[1]);
    host.innerHTML = `<h1>My progress</h1>
    <div class="stats"><div class="stat"><b>${nObj}</b><span>objective questions answered</span></div><div class="stat"><b>${U.pct(okObj, nObj)}%</b><span>objective accuracy</span></div><div class="stat"><b>${d.coding.length}</b><span>coding submissions</span></div><div class="stat"><b>${U.pct(cPass, cTests)}%</b><span>coding tests passed</span></div><div class="stat"><b>${d.sessions.length}</b><span>exams / sessions</span></div></div>
    <h2>MY WEAKNESSES</h2><div class="card" id="weak">${!nObj && !d.coding.length ? '<p class="muted">No data yet. Answer some questions or submit some code and your weak areas will appear here.</p>' : ''}
      ${weakTopics.length ? `<h3>Topic accuracy (objective)</h3><table class="t"><tr><th>Topic</th><th>Answered</th><th></th><th>Accuracy</th></tr>${weakTopics.map((x) => `<tr><td>${U.esc(x.t)}</td><td>${x.n}</td><td>${U.bar(x.pct)}</td><td>${x.pct}% ${x.pct < 70 ? '<span class="bad">&#9888; weak</span>' : ''}</td></tr>`).join('')}</table>` : (nObj ? '<p class="muted">Answer at least 3 questions in a topic to see its accuracy.</p>' : '')}
      ${A.kinds.code && A.kinds.theory ? `<h3>Question types</h3><p>Code-reading / output prediction: <b>${U.pct(A.kinds.code.ok, A.kinds.code.n)}%</b> (${A.kinds.code.n}) &middot; Theory / definitions: <b>${U.pct(A.kinds.theory.ok, A.kinds.theory.n)}%</b> (${A.kinds.theory.n})</p>` : ''}
      ${Object.keys(A.diffs).length ? `<p>By difficulty: ${['easy', 'medium', 'hard'].filter((k) => A.diffs[k]).map((k) => `${k} <b>${U.pct(A.diffs[k].ok, A.diffs[k].n)}%</b>`).join(' &middot; ')}</p>` : ''}
      ${A.slow.length ? `<h3>Questions that take you too long</h3><ul>${A.slow.map((s) => { const q = Obj.get(s.qid); return q ? `<li>${U.fmtTime(s.avg / 1000)} &mdash; ${U.esc(q.topic)}: <span class="small muted">${U.esc(q.stem.slice(0, 80))}</span></li>` : ''; }).join('')}</ul>` : ''}
      ${mist.length ? `<h3>Coding mistakes and compile errors</h3><ul>${mist.map(([m, n]) => `<li>${U.esc(m)} <span class="badge">${n}x</span></li>`).join('')}</ul>` : ''}
      ${A.gap.length ? `<h3>Understand it, but struggle to implement it</h3><ul>${A.gap.map((g) => `<li><b>${U.esc(g.topic)}</b>: ${g.obj}% in objective questions but only ${g.code}% of coding tests passed.</li>`).join('')}</ul>` : ''}
      ${Object.keys(A.ctopic).length ? `<h3>Coding by topic</h3><table class="t"><tr><th>Topic</th><th>Submissions</th><th>Tests passed</th><th>Fully solved</th></tr>${Object.entries(A.ctopic).map(([t, e]) => `<tr><td>${U.esc(t)}</td><td>${e.n}</td><td>${U.pct(e.passed, e.total)}%</td><td>${e.solved}</td></tr>`).join('')}</table>` : ''}
    </div>
    <h2>RECOMMENDED PRACTICE</h2><div class="card" id="recs"></div>
    <h2>History</h2><div class="card">${d.sessions.length ? `<table class="t"><tr><th>When</th><th>What</th><th>Result</th></tr>${d.sessions.slice().reverse().slice(0, 15).map((s) => `<tr><td>${new Date(s.t).toLocaleString()}</td><td>${U.esc(s.title || s.kind)}</td><td>${s.kind === 'sim' ? `overall ${s.pct}%` : s.kind === 'coding' ? `${s.marks.toFixed(1)}/${s.max} marks` : `${s.correct}/${s.total} (${s.pct}%)`}</td></tr>`).join('')}</table>` : '<p class="muted">No completed exams yet.</p>'}</div>
    <h2>Your data</h2><div class="card row"><button class="btn sec" id="exp">Export progress</button><label class="btn sec">Import<input type="file" id="imp" accept=".json" hidden></label><button class="btn red" id="rst">Reset all progress</button><span class="small muted">Progress is stored only in this browser (localStorage).</span></div>`;
    // recommendations
    const recs = [];
    const start = (title, ids, fb) => { Store.saveActive('obj', Obj.newSession('weakness', title, ids, 0, true)); location.hash = '#/obj/run'; };
    const R = host.querySelector('#recs');
    const items = [];
    items.push(`<div class="row"><button class="btn" data-r="weak">Weakness Mode: 15 mixed questions aimed at my gaps</button></div>`);
    weak.slice(0, 3).forEach((w, i) => items.push(`<div class="row" style="margin-top:6px"><button class="btn sec" data-r="topic" data-t="${U.esc(w.t)}">Practise ${U.esc(w.t)} (10)</button><span class="small muted">${w.pct}% accuracy over ${w.n} questions</span></div>`));
    if (A.stillWrong.length) items.push(`<div class="row" style="margin-top:6px"><button class="btn sec" data-r="wrong">Retry the ${A.stillWrong.length} question(s) I last got wrong</button></div>`);
    // coding recommendations
    const best = {}; d.coding.forEach((c) => { const s = c.total ? c.passed / c.total : 0; if (best[c.qid] === undefined || s > best[c.qid]) best[c.qid] = s; });
    const weakT = new Set(weak.map((w) => w.t)); Object.entries(A.ctopic).forEach(([t, e]) => { if (e.total && e.passed / e.total < 0.6) weakT.add(t); });
    let cr = Coding.all().filter((q) => (best[q.id] === undefined || best[q.id] < 1) && weakT.has(Coding.objTopic(q))).sort((a, b) => (best[a.id] ?? -1) - (best[b.id] ?? -1) || a.level - b.level).slice(0, 4);
    if (!cr.length) cr = Coding.all().filter((q) => best[q.id] === undefined).slice(0, 4);
    if (!cr.length) cr = Coding.all().filter((q) => best[q.id] < 1).slice(0, 4);
    if (cr.length) items.push(`<h3>Coding practice</h3><ul>${cr.map((q) => `<li><a href="#/coding/${q.id}">${q.id} ${U.esc(q.title)}</a> <span class="badge">${U.esc(q.topic)}</span> <span class="small muted">${best[q.id] === undefined ? 'not attempted' : 'best ' + Math.round(best[q.id] * 100) + '%'}</span></li>`).join('')}</ul>`);
    if (!nObj && !d.coding.length) items.unshift('<p class="muted">Recommendations become specific after you have some history. Until then, start with Weakness Mode (a broad mix) and Level 1 coding.</p>');
    R.innerHTML = items.join('');
    R.onclick = (e) => {
      const b = e.target.closest('[data-r]'); if (!b) return;
      if (b.dataset.r === 'weak') start('Weakness Mode', Obj.pickWeak(15));
      else if (b.dataset.r === 'topic') start('Topic Practice: ' + b.dataset.t, Obj.pickFilter((q) => q.topic === b.dataset.t, 10));
      else if (b.dataset.r === 'wrong') start('Retry: questions I got wrong', A.stillWrong.filter((id) => Obj.get(id)));
    };
    host.querySelector('#exp').onclick = () => { const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([Store.exportJSON()], { type: 'application/json' })); a.download = 'c-exam-progress.json'; a.click(); };
    host.querySelector('#imp').onchange = (e) => { const f = e.target.files[0]; if (!f) return; f.text().then((t) => { try { Store.importJSON(t); U.toast('Progress imported'); render(host); } catch (x) { U.toast('Invalid file'); } }); };
    host.querySelector('#rst').onclick = () => { if (confirm('Erase ALL saved progress? This cannot be undone.')) { Store.reset(); render(host); } };
  }
  return { render, analyse };
})();
