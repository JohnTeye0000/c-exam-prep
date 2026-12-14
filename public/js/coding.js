'use strict';
// Live C coding: workspace (editor + real compiler), test-case judge, practice pages and timed coding exam.
const Coding = (() => {
  let L = [], byId = {}, timerId = null;
  const TOPIC_BY_LEC = { 1: 'Getting Started & printf', 2: 'Types & Arithmetic', 3: 'Decisions & Bitwise', 4: 'Loops', 5: 'Arrays', 6: 'Functions', 7: 'Pointers' };
  const objTopic = (q) => TOPIC_BY_LEC[(q.lec.match(/\d/) || [1])[0]] || 'Getting Started & printf';
  const init = (list) => { L = list; byId = Object.fromEntries(L.map((q) => [q.id, q])); };
  const get = (id) => byId[id];
  const all = () => L;
  const MARKS = 10;

  // ---------- console rendering ----------
  function consoleHTML(res) {
    if (!res) return '';
    const fmtCompile = (t) => U.esc(t).split('\n').map((l) => (/error/.test(l) ? `<span class="e">${l}</span>` : /warning/.test(l) ? `<span class="w">${l}</span>` : l)).join('\n');
    if (!res.compile.ok) return `<span class="e">&#10007; Compilation failed</span>\n${fmtCompile(res.compile.output)}`;
    let h = `<span class="g">&#10003; Compiled</span> (${res.compile.ms} ms)`;
    if (res.compile.output) h += `\n<span class="w">Compiler warnings:</span>\n${fmtCompile(res.compile.output)}`;
    h += `\n--- program output ---\n${U.esc(res.run.stdout)}`;
    if (res.run.stderr) h += `\n<span class="e">${U.esc(res.run.stderr)}</span>`;
    if (res.run.status) h += `\n<span class="e">&#10007; ${U.esc(res.run.status)}</span>`;
    else h += `\n<span class="g">--- exited normally (${res.run.ms} ms) ---</span>`;
    return h;
  }

  function judgeHTML(j, q) {
    if (!j.compile.ok) return `<div class="cr"><div class="crfail">Compilation failed, so 0 of ${q.nTests} tests could run. Fix the errors below and try again.</div><pre class="crpre">${U.esc(j.compile.output)}</pre></div>`;
    const total = j.results.length, passed = j.results.filter((r) => r.pass).length;
    const rows = j.results.map((r, i) => {
      const t = r.hidden ? `<i>Hidden test ${i + 1}</i>` : `Test ${i + 1}${r.input ? `<pre>${U.esc(r.input)}</pre>` : ''}`;
      const exp = r.hidden ? '<span class="muted">not shown</span>' : `<pre>${U.esc(r.expected)}</pre>`;
      const got = r.hidden ? (r.status ? `<span class="bad">${U.esc(r.status)}</span>` : '<span class="muted">not shown</span>') : `<pre>${U.esc(r.actual)}</pre>${r.status ? `<div class="bad">${U.esc(r.status)}</div>` : ''}`;
      return `<tr class="${r.pass ? 'ok' : 'no'}"><td class="mk">${r.pass ? '<span class="tick">&#10003;</span>' : '<span class="cross">&#10007;</span>'}</td><td>${t}</td><td>${exp}</td><td>${got}</td></tr>`;
    }).join('');
    const all = passed === total;
    return `<div class="cr"><div class="crmarks">Marks for this submission: ${(MARKS * passed / total).toFixed(2)}/${MARKS}.00 &middot; ${passed} of ${total} tests passed</div>
      <div class="crscroll"><table class="crt"><tr><th></th><th>Test</th><th>Expected</th><th>Got</th></tr>${rows}</table></div>
      ${all ? '<div class="crok"><span class="tick">&#10003;</span> Passed all tests!</div>' : '<div class="crfail">Your code must pass all tests to earn full marks. Try again.</div>'}
      ${j.results.some((r) => r.hidden && !r.pass) ? '<div class="small muted" style="margin-top:6px">Hidden tests do not show their input or expected output. Check boundary values (0, negatives, maximums) and the exact output format.</div>' : ''}</div>`;
  }

  function classifyJudge(j) {
    const errs = [];
    if (!j.compile.ok) errs.push(...U.classifyError(j.compile.output));
    else {
      const f = j.results.filter((r) => !r.pass);
      if (f.some((r) => /Time limit/.test(r.status))) errs.push('Infinite loop / too slow');
      if (f.some((r) => /Runtime error/.test(r.status))) errs.push('Runtime crash (bad memory access, division by zero, stack overflow)');
      const sampleFail = j.results.some((r) => !r.hidden && !r.pass), hidFail = j.results.some((r) => r.hidden && !r.pass);
      if (sampleFail && !errs.length) errs.push('Wrong output on sample tests (logic or format)');
      else if (hidFail && !sampleFail) errs.push('Passes samples but fails hidden edge cases');
    }
    return errs;
  }

  async function submitJudge(q, code) {
    const j = await U.api('/api/judge', { qid: q.id, code });
    const total = j.results.length || q.nTests;
    const passed = j.results.filter((r) => r.pass).length;
    return { j, passed, total: j.compile.ok ? total : q.nTests, compileOk: j.compile.ok, errs: classifyJudge(j) };
  }

  // ---------- workspace ----------
  function problemHTML(q) {
    const samples = q.samples.map((s, i) => `<h4>Sample ${i + 1}</h4>${s.input ? `<div class="small muted">Input</div><pre>${U.esc(s.input)}</pre>` : ''}<div class="small muted">Expected output</div><pre>${U.esc(s.expected)}</pre>${s.input ? `<button class="btn sec sm" data-act="useinput" data-i="${i}">Use as program input</button>` : ''}`).join('');
    return `<span class="lvl lvl${q.level}">LEVEL ${q.level} &middot; ${['', 'Foundation', 'Intermediate', 'Examination challenge'][q.level]}</span> <span class="badge">${U.esc(q.lec)}</span>
      <h2>${U.esc(q.id)}: ${U.esc(q.title)}</h2>
      <p style="white-space:pre-wrap">${U.esc(q.statement)}</p>
      ${q.todo ? `<h4>What your program must do</h4><ol class="todo">${q.todo.map((t) => `<li>${U.esc(t)}</li>`).join('')}</ol>` : ''}
      <h4>Input</h4><pre>${U.esc(q.inp)}</pre><h4>Output</h4><pre>${U.esc(q.out)}</pre>
      ${q.constraints ? `<h4>Constraints / notes</h4><pre>${U.esc(q.constraints)}</pre>` : ''}
      ${q.sample_main ? `<h4>main() supplied for you (hidden tests use different values)</h4>${U.codeBlock(q.sample_main)}<p class="small muted">Write only the requested functions. The Run button appends the sample main for you.</p>` : ''}
      ${samples}
      ${q.walk ? `<h4>Worked example (how the input becomes the output)</h4><pre class="walk">${U.esc(q.walk)}</pre>` : ''}
      <h4>Marking</h4><p class="small">${q.nTests} tests (${q.nHidden} hidden), ${MARKS} marks. A program that merely compiles scores 0: the output must match.</p>
      <p class="small muted">Origin: ${U.esc(q.basis)}. Generated practice question, not an original VClass question.</p>`;
  }

  function workspace(host, q, o) {
    o = o || {};
    const draftKey = 'csim.draft.' + q.id;
    let code = o.code != null ? o.code : localStorage.getItem(draftKey) || q.starter;
    let stdin = o.stdin != null ? o.stdin : (q.samples[0] && q.samples[0].input) || '';
    host.innerHTML = `<div class="que"><div class="qinfo"><div class="qno">Question <b>${U.esc(q.id)}</b></div><div>${['', 'Foundation', 'Intermediate', 'Examination challenge'][q.level]} &middot; ${U.esc(q.lec)}</div><div>Marked out of ${MARKS}.00</div><div><a href="#" data-act="toed">Jump to editor &darr;</a></div></div><div class="cwrap"><div class="prob">${problemHTML(q)}</div><div>
      <div class="ansl">Answer:</div><div class="edwrap"><div class="edbar"><button class="btn sec" data-act="run" title="Ctrl+Enter">&#9654; Run</button>${o.exam ? '' : '<button class="btn" data-act="submit" title="Marks your program against all tests">Check</button>'}
        <button class="btn sec" data-act="reset">Reset</button><button class="btn sec" data-act="format">Format code</button><button class="btn sec" data-act="clear">Clear output</button><span class="sp"></span><span class="small muted" id="st"></span></div>
        <div id="ed"></div>
        <div class="io"><div><h4>Program input (stdin)</h4><textarea id="stdin" spellcheck="false"></textarea></div><div><h4>Compilation / output</h4><div class="out" id="out">Press Run (Ctrl+Enter) to compile and execute your program with a real C compiler.</div></div></div></div>
      <div class="tests" id="res"></div><div id="sol"></div></div></div></div>`;
    const $ = (s) => host.querySelector(s);
    const cm = CodeMirror($('#ed'), { value: code, mode: 'text/x-csrc', lineNumbers: true, indentUnit: 4, tabSize: 4, indentWithTabs: false, matchBrackets: true, autoCloseBrackets: true, styleActiveLine: true, extraKeys: { 'Ctrl-Enter': () => run(), Tab: (c) => c.replaceSelection('    ', 'end') } });
    $('#stdin').value = stdin;
    cm.on('change', () => { code = cm.getValue(); if (o.onChange) o.onChange(code); else localStorage.setItem(draftKey, code); });
    $('#stdin').oninput = (e) => { stdin = e.target.value; if (o.onStdin) o.onStdin(stdin); };
    setTimeout(() => cm.refresh(), 50);
    let busy = false;
    const setBusy = (b, m) => { busy = b; host.querySelectorAll('[data-act=run],[data-act=submit]').forEach((x) => (x.disabled = b)); $('#st').textContent = m || ''; };
    async function run() {
      if (busy) return; setBusy(true, 'Compiling and running...');
      $('#out').textContent = 'Compiling...';
      try {
        const res = await U.api(q.harness ? '/api/runq' : '/api/run', { qid: q.id, code: cm.getValue(), stdin: $('#stdin').value });
        $('#out').innerHTML = consoleHTML(res);
        if (o.onRun) o.onRun(res);
      } catch (e) { $('#out').innerHTML = '<span class="e">Could not reach the local compiler server: ' + U.esc(e.message) + '</span>'; }
      setBusy(false, '');
    }
    async function submit() {
      if (busy) return; setBusy(true, 'Judging against all tests...');
      $('#res').innerHTML = '<div class="tr">Compiling and running every test case...</div>';
      try {
        const r = await submitJudge(q, cm.getValue());
        $('#res').innerHTML = judgeHTML(r.j, q);
        if (o.onSubmit) o.onSubmit(r);
        showSolution();
      } catch (e) { $('#res').innerHTML = '<div class="tr f">Judge error: ' + U.esc(e.message) + '</div>'; }
      setBusy(false, '');
    }
    async function showSolution() {
      const s = await U.api('/api/solution/' + encodeURIComponent(q.id));
      $('#sol').innerHTML = solutionHTML(s);
    }
    host.onclick = (e) => {
      const b = e.target.closest('[data-act]'); if (!b) return; e.preventDefault();
      const a = b.dataset.act;
      if (a === 'run') run(); else if (a === 'submit') submit();
      else if (a === 'toed') { $('#ed').scrollIntoView({ behavior: 'smooth', block: 'start' }); }
      else if (a === 'reset') { if (confirm('Reset your code to the starter file?')) { cm.setValue(q.starter); } }
      else if (a === 'format') { cm.setValue(U.formatC(cm.getValue())); }
      else if (a === 'clear') { $('#out').textContent = ''; $('#res').innerHTML = ''; }
      else if (a === 'useinput') { $('#stdin').value = q.samples[+b.dataset.i].input; stdin = $('#stdin').value; if (o.onStdin) o.onStdin(stdin); }
    };
    return { cm, run, submit, getCode: () => cm.getValue() };
  }

  function solutionHTML(s) {
    return `<div class="outcome gfb"><h3 style="margin-top:0">Solution review</h3>${U.codeBlock(s.solution)}
      <h4>Algorithm explained</h4><p>${U.esc(s.explain)}</p>
      <h4>Step by step</h4><ol>${s.steps.map((x) => `<li>${U.esc(x)}</li>`).join('')}</ol>
      <h4>Important C concepts</h4><p>${s.concepts.map((c) => `<span class="badge">${U.esc(c)}</span>`).join(' ')}</p>
      <h4>Common mistakes</h4><ul>${s.mistakes.map((x) => `<li>${U.esc(x)}</li>`).join('')}</ul>
      ${s.alt ? `<h4>Alternative</h4>${U.codeBlock(s.alt)}` : ''}</div>`;
  }

  // ---------- list page ----------
  function bestScores() {
    const b = {};
    for (const c of Store.data().coding) { const s = c.total ? c.passed / c.total : 0; if (!b[c.qid] || s > b[c.qid].s) b[c.qid] = { s, passed: c.passed, total: c.total }; }
    return b;
  }
  function home(host) {
    const best = bestScores(); const act = Store.loadActive('cex');
    const groups = [1, 2, 3].map((lv) => `<h2><span class="lvl lvl${lv}">LEVEL ${lv}</span> ${['', 'Foundation', 'Intermediate', 'Examination challenge'][lv]}</h2><div class="grid">${L.filter((q) => q.level === lv).map((q) => { const b = best[q.id]; return `<a class="tile" href="#/coding/${q.id}" style="text-decoration:none"><b>${q.id} &middot; ${U.esc(q.title)}</b><span>${U.esc(q.topic)} &middot; ${U.esc(q.lec)}</span><span>${b ? (b.s === 1 ? '<span class="ok">&#10003; solved</span>' : `best: ${b.passed}/${b.total} tests`) : 'not attempted'}</span></a>`; }).join('')}</div>`).join('');
    host.innerHTML = `<h1>Live C programming</h1>
    <p class="muted">Write real C, compile and run it with a real compiler (clang via <code>zig cc</code>, running on this computer), then submit to be marked against hidden test cases. ${L.length} questions modelled on your Lab 1-7 tasks and VClass quizzes. <a href="#/sandbox">Open the free sandbox</a>.</p>
    ${act && !act.done ? `<div class="warnbox row" style="margin-bottom:12px"><span>Unfinished coding exam: <b>${U.esc(act.title)}</b></span><span class="sp"></span><a class="btn sm" href="#/coding/exam">Resume</a></div>` : ''}
    <div class="card"><h3>Timed coding examination</h3><div class="row"><label class="f">Level 1<input type="number" id="c1" value="1" min="0" max="8" style="width:70px"></label><label class="f">Level 2<input type="number" id="c2" value="1" min="0" max="8" style="width:70px"></label><label class="f">Level 3<input type="number" id="c3" value="1" min="0" max="8" style="width:70px"></label><label class="f">Minutes<input type="number" id="cm" value="60" min="10" max="240" style="width:80px"></label><button class="btn" id="cgo">Start coding exam</button></div><p class="small muted">Solutions stay hidden until you finish. Run as often as you like; all questions are marked when you submit.</p></div>
    ${groups}`;
    host.querySelector('#cgo').onclick = () => {
      const ids = [];
      [1, 2, 3].forEach((lv) => { const n = +host.querySelector('#c' + lv).value; ids.push(...U.shuffle(L.filter((q) => q.level === lv)).slice(0, n).map((q) => q.id)); });
      if (!ids.length) return U.toast('Choose at least one question');
      Store.saveActive('cex', newExam('Live Coding Examination', ids, +host.querySelector('#cm').value * 60));
      location.hash = '#/coding/exam';
    };
  }

  // ---------- practice page ----------
  function practice(host, id) {
    const q = byId[id]; if (!q) { host.innerHTML = '<p class="card">Unknown question.</p>'; return; }
    const t0 = Date.now();
    host.innerHTML = `<div class="row" style="margin-bottom:8px"><a class="btn sec" href="#/coding">Back</a><span class="sp"></span>${L.findIndex((x) => x.id === id) > 0 ? `<a class="btn sec sm" href="#/coding/${L[L.findIndex((x) => x.id === id) - 1].id}">&lsaquo; Previous</a>` : ''}${L.findIndex((x) => x.id === id) < L.length - 1 ? `<a class="btn sec sm" href="#/coding/${L[L.findIndex((x) => x.id === id) + 1].id}">Next &rsaquo;</a>` : ''}</div><div id="w"></div>`;
    workspace(host.querySelector('#w'), q, {
      onSubmit: (r) => { Store.addCoding({ qid: q.id, level: q.level, topic: objTopic(q), passed: r.passed, total: r.total, compileOk: r.compileOk, errs: r.errs, ms: Date.now() - t0, mode: 'practice' }); },
    });
  }

  // ---------- timed exam ----------
  function newExam(title, ids, limitSec) {
    return { title, qids: ids, codes: {}, stdins: {}, idx: 0, startedAt: Date.now(), endsAt: Date.now() + limitSec * 1000, limitSec, results: {}, done: false, view: 'work' };
  }
  function mountExam(host, S, hooks) {
    hooks = hooks || {}; clearInterval(timerId);
    const hmsC = (t) => { t = Math.max(0, t); return Math.floor(t / 3600) + ':' + String(Math.floor((t % 3600) / 60)).padStart(2, '0') + ':' + String(t % 60).padStart(2, '0'); };
    const persist = () => (hooks.persist || ((s) => Store.saveActive('cex', s)))(S);
    let ws = null;
    const cur = () => byId[S.qids[S.idx]];
    function saveCur() { if (ws) { S.codes[cur().id] = ws.getCode(); persist(); } }
    function renderWork() {
      const q = cur();
      host.innerHTML = `<div class="card row" style="position:sticky;top:56px;z-index:5"><b>${U.esc(S.title)}</b><span class="sp"></span>${S.qids.map((id, i) => `<button class="btn sm ${i === S.idx ? '' : 'sec'}" data-ex="go" data-i="${i}">Q${i + 1} <span class="lvl lvl${byId[id].level}">L${byId[id].level}</span></button>`).join('')}<span class="timerbox sm" id="ctm">Time left --</span><button class="btn red" data-ex="finish">Finish &amp; submit</button></div><div id="w"></div>`;
      ws = workspace(host.querySelector('#w'), q, { exam: true, code: S.codes[q.id] != null ? S.codes[q.id] : q.starter, stdin: S.stdins[q.id], onChange: (c) => { S.codes[q.id] = c; persist(); }, onStdin: (s) => { S.stdins[q.id] = s; persist(); } });
      tick();
    }
    function tick() { const el = host.querySelector('#ctm'); const rem = Math.round((S.endsAt - Date.now()) / 1000); if (el) { el.textContent = 'Time left ' + hmsC(rem); el.classList.toggle('low', rem < 300); } if (rem <= 0 && !S.done && !S.judging) finish(true); }
    async function finish(auto) {
      if (S.done || S.judging) return;
      if (!auto && !confirm('Submit all programs for marking and finish?')) return;
      saveCur(); S.judging = true; clearInterval(timerId);
      for (let i = 0; i < S.qids.length; i++) {
        const q = byId[S.qids[i]];
        host.innerHTML = `<div class="card"><h2>Marking your programs...</h2><p>Question ${i + 1} of ${S.qids.length}: ${U.esc(q.title)}</p></div>`;
        const r = await submitJudge(q, S.codes[q.id] != null ? S.codes[q.id] : q.starter);
        S.results[q.id] = { passed: r.passed, total: r.total, compileOk: r.compileOk, errs: r.errs, html: judgeHTML(r.j, q) };
        Store.addCoding({ qid: q.id, level: q.level, topic: objTopic(q), passed: r.passed, total: r.total, compileOk: r.compileOk, errs: r.errs, ms: 0, mode: hooks.mode || 'exam' });
      }
      S.done = true; S.judging = false; S.view = 'result'; S.finishedAt = Date.now(); persist();
      if (hooks.onFinish) hooks.onFinish(S, auto); else { Store.addSession(examSummary(S)); Store.clearActive('cex'); }
      renderResult();
    }
    function renderResult() {
      const sm = examSummary(S);
      const QI = `<svg width="46" height="46" viewBox="0 0 24 24" fill="none" stroke="#e83e8c" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="18" height="18" rx="3"/><path d="M7 8l1.2 1.2L10.5 7M7 15l1.2 1.2 2.3-2.2M13 8h4M13 15h4"/></svg>`;
      host.innerHTML = `<div class="crumb"><a href="#/">Dashboard</a><i>/</i><a href="#/">COE251: C Programming</a><i>/</i><span>${U.esc(S.title)}</span></div><div class="qhead"><span class="qicon">${QI}</span><h1 class="qtitle">${U.esc(S.title)}</h1></div>
      <table class="gt"><tr><th>Started on</th><td>${U.fmtDate(S.startedAt)}</td></tr><tr><th>State</th><td>Finished</td></tr><tr><th>Completed on</th><td>${U.fmtDate(S.finishedAt || Date.now())}</td></tr><tr><th>Time taken</th><td>${U.fmtDur(sm.seconds)}</td></tr>
        <tr><th>Marks</th><td>${sm.marks.toFixed(2)}/${sm.max.toFixed(2)}</td></tr><tr><th>Grade</th><td><b>${(sm.pct).toFixed(2)}</b> out of 100.00</td></tr><tr><th>Test cases</th><td>${sm.passed} of ${sm.tests} passed &middot; ${sm.completed} of ${sm.total} questions fully solved</td></tr></table>
      ${S.qids.map((id, i) => { const q = byId[id], r = S.results[id]; const full = r.passed === r.total; const mk = MARKS * (r.total ? r.passed / r.total : 0); return `<div class="rvq"><div class="qinfo"><div class="qno">Question <b>${i + 1}</b></div><div class="${full ? 'ok' : 'bad'}">${full ? 'Correct' : r.passed > 0 ? 'Partially correct' : 'Incorrect'}</div><div>Mark ${mk.toFixed(2)} out of ${MARKS}.00</div></div>
        <div class="qbody"><div class="qstem"><b>${U.esc(q.id)}: ${U.esc(q.title)}</b></div><div class="tests">${r.html}</div>
        <div class="outcome"><p style="margin-top:0"><b>Concepts ${full ? 'demonstrated' : 'to review'}:</b> ${q.concepts.map((c) => `<span class="badge">${U.esc(c)}</span>`).join(' ')}</p>${r.errs.length ? `<p class="bad"><b>Mistakes detected:</b> ${r.errs.map(U.esc).join('; ')}</p>` : ''}
        <button class="btn sec sm" data-ex="sol" data-id="${id}">Show solution review</button></div><div id="sol-${id}"></div></div></div>`; }).join('')}
      ${hooks.afterResult ? '' : '<p><a class="btn" href="#/coding">Finish review</a></p>'}`;
    }
    host.onclick = async (e) => {
      const b = e.target.closest('[data-ex]'); if (!b) return;
      if (b.dataset.ex === 'go') { saveCur(); S.idx = +b.dataset.i; persist(); renderWork(); }
      else if (b.dataset.ex === 'finish') finish(false);
      else if (b.dataset.ex === 'sol') { const s = await U.api('/api/solution/' + encodeURIComponent(b.dataset.id)); host.querySelector('#sol-' + b.dataset.id).innerHTML = solutionHTML(s); }
    };
    if (S.done) { renderResult(); return { S }; }
    timerId = setInterval(tick, 1000);
    renderWork();
    return { S, finish };
  }
  function examSummary(S) {
    let marks = 0, attempted = 0, completed = 0, passed = 0, tests = 0; const concepts = new Set(), mistakes = [];
    S.qids.forEach((id) => { const r = S.results[id]; if (!r) return; marks += MARKS * (r.total ? r.passed / r.total : 0); tests += r.total; passed += r.passed; if (r.passed > 0 || (S.codes[id] && S.codes[id] !== byId[id].starter)) attempted++; if (r.passed === r.total) { completed++; byId[id].concepts.forEach((c) => concepts.add(c)); } mistakes.push(...r.errs); });
    return { kind: 'coding', title: S.title, marks, max: MARKS * S.qids.length, pct: U.pct(marks, MARKS * S.qids.length), attempted, completed, passed, tests, concepts: [...concepts], mistakes, total: S.qids.length, seconds: Math.round(((S.finishedAt || Date.now()) - S.startedAt) / 1000) };
  }
  function examPage(host) {
    const S = Store.loadActive('cex');
    if (!S) { host.innerHTML = '<p class="card">No active coding exam. <a href="#/coding">Start one</a>.</p>'; return; }
    mountExam(host, S, {});
  }
  const stop = () => clearInterval(timerId);
  return { init, get, all, home, practice, workspace, newExam, mountExam, examSummary, examPage, stop, objTopic, solutionHTML };
})();
