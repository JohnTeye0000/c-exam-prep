'use strict';
// Full midsem simulation: Part A (objective) + Part B (live coding), configurable timers and order, final report.
const Sim = (() => {
  const KEY = 'sim';
  const load = () => Store.loadActive(KEY);
  const save = (s) => Store.saveActive(KEY, s);

  function home(host) {
    const act = load();
    host.innerHTML = `<h1>Full midsem simulation</h1>
    <p class="muted">Part A is a timed objective paper; Part B is timed live coding with a real compiler. Configure it to match what your lecturer announced. Question styles follow the VClass quizzes and labs (see the Assessment Report).</p>
    ${act && !act.final ? `<div class="warnbox row" style="margin-bottom:12px"><span>Unfinished simulation in progress.</span><span class="sp"></span><a class="btn sm" href="#/sim/run">Resume</a> <button class="btn sec sm" id="sdisc">Discard</button></div>` : ''}
    <div class="grid"><div class="card"><h3>Part A &mdash; Objective</h3><div class="row"><label class="f">Questions<input type="number" id="an" value="20" min="5" max="60" style="width:80px"></label><label class="f">Minutes<input type="number" id="am" value="25" min="5" max="120" style="width:80px"></label></div><label class="small"><input type="checkbox" id="aext"> include topics beyond Lectures 1-7</label></div>
    <div class="card"><h3>Part B &mdash; Live coding</h3><div class="row"><label class="f">Level 1<input type="number" id="b1" value="1" min="0" max="5" style="width:64px"></label><label class="f">Level 2<input type="number" id="b2" value="1" min="0" max="5" style="width:64px"></label><label class="f">Level 3<input type="number" id="b3" value="1" min="0" max="5" style="width:64px"></label><label class="f">Minutes<input type="number" id="bm" value="50" min="10" max="180" style="width:80px"></label></div></div>
    <div class="card"><h3>Order and weighting</h3><div class="row"><label class="f">Order<select id="ord"><option value="AB">Part A then Part B</option><option value="BA">Part B then Part A</option></select></label><label class="f">Part A counts for (%)<input type="number" id="wa" value="40" min="0" max="100" style="width:80px"></label></div><p class="small muted">Part B counts for the remainder. Your real weights may differ; change them here.</p></div></div>
    <button class="btn" id="sgo">Go to the start screen</button>`;
    host.querySelector('#sdisc') && (host.querySelector('#sdisc').onclick = () => { Store.clearActive(KEY); home(host); });
    host.querySelector('#sgo').onclick = () => {
      const v = (id) => +host.querySelector('#' + id).value;
      const cfg = { an: v('an'), am: v('am'), aext: host.querySelector('#aext').checked, b: [v('b1'), v('b2'), v('b3')], bm: v('bm'), wa: v('wa') };
      if (cfg.b.reduce((a, b) => a + b, 0) === 0) return U.toast('Part B needs at least one coding question');
      save({ cfg, order: host.querySelector('#ord').value.split(''), p: 0, parts: {}, partDone: {}, results: {}, final: false, startedAt: Date.now() });
      location.hash = '#/sim/run';
    };
  }

  function run(host) {
    const sim = load();
    if (!sim) { host.innerHTML = '<p class="card">No simulation in progress. <a href="#/">Go to the dashboard</a>.</p>'; return; }
    Obj.stop(); Coding.stop();
    const part = () => sim.order[sim.p];
    function bar() {
      const el = host.querySelector('#simbar'); if (!el) return;
      const done = sim.partDone[part()]; const last = sim.p === sim.order.length - 1;
      el.innerHTML = `<div class="card row" style="margin-bottom:10px"><b>Midsem simulation &mdash; Part ${part()} of ${sim.order.length === 2 ? 'A + B' : part()} (${sim.p + 1}/${sim.order.length})</b><span class="sp"></span>${done ? (last ? '<button class="btn" id="tofinal">View final report</button>' : `<button class="btn" id="tonext">Continue to Part ${sim.order[sim.p + 1]}</button>`) : '<span class="small muted">Timer is running. Your work is saved automatically.</span>'}</div>`;
      const n = el.querySelector('#tonext'); if (n) n.onclick = () => { sim.p++; save(sim); run(host); };
      const f = el.querySelector('#tofinal'); if (f) f.onclick = () => { finalize(); run(host); };
    }
    if (sim.final) return report(host, sim);
    host.innerHTML = '<div id="simbar"></div><div id="simhost"></div>';
    const hh = host.querySelector('#simhost'); const p = part();
    if (!sim.parts[p]) {
      const isA = p === 'A';
      const items = isA ? [`${sim.cfg.an} objective questions, ${sim.cfg.am} minutes`, 'No answers or feedback until you submit', 'You can flag questions, move freely and change answers', 'The paper submits automatically when the timer reaches zero'] : [`${sim.cfg.b.reduce((a, b) => a + b, 0)} programming questions (L1 x${sim.cfg.b[0]}, L2 x${sim.cfg.b[1]}, L3 x${sim.cfg.b[2]}), ${sim.cfg.bm} minutes`, 'Write real C; Run compiles and executes it with your own test input', 'All programs are marked against hidden test cases when you finish', 'Solutions are shown only after submission'];
      hh.innerHTML = `<h1>Part ${p}: ${isA ? 'Objective questions' : 'Live C programming'}</h1><div class="card"><h3>Instructions</h3><ul>${items.map((x) => `<li>${x}</li>`).join('')}</ul><button class="btn" id="startpart">Start Part ${p} (timer starts now)</button></div>`;
      hh.querySelector('#startpart').onclick = () => {
        if (isA) sim.parts.A = Obj.newSession('sim', 'Part A: Objective', Obj.pickFull(sim.cfg.an, sim.cfg.aext), sim.cfg.am * 60, false);
        else { const ids = []; [1, 2, 3].forEach((lv) => ids.push(...U.shuffle(Coding.all().filter((q) => q.level === lv)).slice(0, sim.cfg.b[lv - 1]).map((q) => q.id))); sim.parts.B = Coding.newExam('Part B: Live coding', ids, sim.cfg.bm * 60); }
        save(sim); run(host);
      };
      bar(); return;
    }
    bar();
    if (p === 'A') {
      Obj.mount(hh, sim.parts.A, { persist: (s) => { sim.parts.A = s; save(sim); }, afterResult: true, onFinish: (s) => { sim.partDone.A = true; sim.results.A = Obj.summary(s); save(sim); bar(); } });
      if (sim.parts.A.done) { sim.partDone.A = true; bar(); }
    } else {
      Coding.mountExam(hh, sim.parts.B, { persist: (s) => { sim.parts.B = s; save(sim); }, afterResult: true, mode: 'sim', onFinish: (s) => { sim.partDone.B = true; sim.results.B = Coding.examSummary(s); save(sim); bar(); } });
      if (sim.parts.B.done) { sim.partDone.B = true; sim.results.B = Coding.examSummary(sim.parts.B); bar(); }
    }
  }

  function finalize() {
    const sim = load(); sim.final = true;
    const a = sim.results.A || (sim.parts.A ? Obj.summary(sim.parts.A) : null), b = sim.results.B || (sim.parts.B && sim.parts.B.done ? Coding.examSummary(sim.parts.B) : null);
    sim.results.A = a; sim.results.B = b;
    const wa = sim.cfg.wa / 100, wb = 1 - wa;
    sim.overall = Math.round((a ? a.pct : 0) * wa + (b ? b.pct : 0) * wb);
    save(sim);
    Store.addSession({ kind: 'sim', title: 'Full midsem simulation', pct: sim.overall, a: a && { pct: a.pct, correct: a.correct, total: a.total }, b: b && { pct: b.pct, marks: b.marks, max: b.max } });
  }

  function report(host, sim) {
    const a = sim.results.A, b = sim.results.B;
    const topicRows = a ? Object.entries(a.topics).sort((x, y) => x[1].ok / x[1].n - y[1].ok / y[1].n).map(([t, v]) => `<tr><td>${U.esc(t)}</td><td>${v.ok} / ${v.n}</td><td>${U.bar(U.pct(v.ok, v.n))}</td></tr>`).join('') : '';
    const mistakes = {}; (b ? b.mistakes : []).forEach((m) => (mistakes[m] = (mistakes[m] || 0) + 1));
    const weak = a ? Object.entries(a.topics).filter(([, v]) => v.ok / v.n < 0.6).map(([t]) => t) : [];
    host.innerHTML = `<h1>Midsem simulation &mdash; performance report</h1>
    <div class="stats"><div class="stat"><b>${sim.overall}%</b><span>overall (A ${sim.cfg.wa}% / B ${100 - sim.cfg.wa}%)</span></div>${a ? `<div class="stat"><b>${a.pct}%</b><span>Part A objective</span></div>` : ''}${b ? `<div class="stat"><b>${b.pct}%</b><span>Part B coding</span></div>` : ''}</div>
    ${a ? `<h2>Part A &mdash; objective</h2><div class="stats"><div class="stat"><b>${a.total}</b><span>questions</span></div><div class="stat"><b>${a.correct}</b><span>correct</span></div><div class="stat"><b>${a.wrong}</b><span>incorrect</span></div><div class="stat"><b>${a.unanswered}</b><span>unanswered</span></div><div class="stat"><b>${a.pct}%</b><span>score</span></div></div><div class="card" style="margin-top:10px"><table class="t"><tr><th>Topic</th><th>Correct</th><th></th></tr>${topicRows}</table></div>` : '<p class="muted">Part A was not completed.</p>'}
    ${b ? `<h2>Part B &mdash; coding</h2><div class="stats"><div class="stat"><b>${b.attempted} / ${b.total}</b><span>questions attempted</span></div><div class="stat"><b>${b.completed}</b><span>completed (all tests)</span></div><div class="stat"><b>${b.passed}</b><span>test cases passed</span></div><div class="stat"><b>${b.tests - b.passed}</b><span>test cases failed</span></div><div class="stat"><b>${b.marks.toFixed(1)} / ${b.max}</b><span>marks</span></div></div>
      <div class="card" style="margin-top:10px"><p><b>Concepts demonstrated:</b> ${b.concepts.length ? b.concepts.map((c) => `<span class="badge">${U.esc(c)}</span>`).join(' ') : '<span class="muted">none yet</span>'}</p><p><b>Mistakes made:</b> ${Object.keys(mistakes).length ? '<ul>' + Object.entries(mistakes).map(([m, n]) => `<li>${U.esc(m)} (${n})</li>`).join('') + '</ul>' : 'none detected'}</p></div>` : '<p class="muted">Part B was not completed.</p>'}
    <h2>What to do next</h2><div class="card"><ul>${weak.length ? `<li>Objective weak topics: <b>${weak.map(U.esc).join(', ')}</b> &mdash; use Topic Practice or Weakness Mode.</li>` : '<li>No objective topic below 60% in this attempt.</li>'}${b && b.completed < b.total ? '<li>Redo the unsolved coding questions from the Live Coding menu and read the solution reviews.</li>' : ''}<li>Your full history and recommendations are on <a href="#/dashboard">My Progress</a>.</li></ul></div>
    <p><a class="btn" href="#/">Start another exam</a> <a class="btn sec" href="#/dashboard">My progress</a></p>`;
  }
  return { home, run };
})();
