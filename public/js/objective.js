'use strict';
// Objective examination: session builders, exam/practice engine, review and results.
const Obj = (() => {
  let Q = [], byId = {}, timerId = null;
  const TOPIC_W = { 'Getting Started & printf': 1, 'Types & Arithmetic': 2, 'Decisions & Bitwise': 2, Loops: 2, Arrays: 1.5, Functions: 2, Pointers: 2, 'Input (scanf & getchar)': 0.6, Strings: 0.5, 'Structures & Unions': 0.3, 'Mixed Theory': 0.2 };
  const init = (data) => { Q = data; byId = Object.fromEntries(Q.map((q) => [q.id, q])); };
  const get = (id) => byId[id];
  const all = () => Q;
  const topics = () => [...new Set(Q.map((q) => q.topic))].sort();
  const kindOf = (q) => (q.code ? 'code' : 'theory');

  // ---------- grading ----------
  const normNum = (t) => String(t == null ? '' : t).trim().replace(/,/g, '').toLowerCase();
  function grade(q, ans, self) {
    if (q.type === 'short') return self === 'right' ? true : self === 'wrong' ? false : null;
    if (ans == null || String(ans).trim() === '') return null;
    if (q.type === 'num') { const a = normNum(ans), b = normNum(q.answer); const na = Number(a), nb = Number(b); return a !== '' && !isNaN(na) && !isNaN(nb) ? na === nb : a === b; }
    return q.ans.includes(ans);
  }

  // ---------- selecting questions ----------
  function history() {
    const h = {};
    for (const a of Store.data().attempts) { const e = (h[a.qid] = h[a.qid] || { n: 0, wrong: 0, right: 0 }); if (a.correct === false) { e.wrong++; e.n++; } else if (a.correct === true) { e.right++; e.n++; } }
    return h;
  }
  function topicStats() {
    const t = {};
    for (const a of Store.data().attempts) { if (a.correct == null) continue; const e = (t[a.topic] = t[a.topic] || { n: 0, ok: 0 }); e.n++; if (a.correct) e.ok++; }
    return t;
  }
  const pickFull = (n, ext) => {
    const pool = Q.filter((q) => q.type !== 'short' && (ext || q.scope === 'core'));
    return U.weightedSample(pool, (q) => (TOPIC_W[q.topic] || 1) * (q.code ? 1.6 : 1) * (q.source === 'Question bank' ? 1 : 1.5), n).map((q) => q.id);
  };
  const pickFilter = (f, n) => U.shuffle(Q.filter(f)).slice(0, n).map((q) => q.id);
  function pickWeak(n) {
    const h = history(), ts = topicStats();
    const w = (q) => {
      const e = h[q.id]; const t = ts[q.topic]; const tAcc = t && t.n >= 3 ? t.ok / t.n : 0.6;
      let s = 1 + (1 - tAcc) * 3;
      if (e) s += e.wrong * 4 - e.right * 1.2; else s += 0.8;
      return Math.max(0.05, s) * (q.scope === 'core' ? 1 : 0.2);
    };
    return U.weightedSample(Q, w, n).map((q) => q.id);
  }

  // ---------- session ----------
  function newSession(mode, title, qids, limitSec, feedback) {
    return { mode, title, qids, answers: {}, flags: {}, checked: {}, self: {}, idx: 0, view: 'q', startedAt: Date.now(), endsAt: limitSec ? Date.now() + limitSec * 1000 : null, limitSec: limitSec || 0, times: {}, qStart: Date.now(), feedback: !!feedback, done: false, recorded: false };
  }

  function mount(host, S, hooks) {
    hooks = hooks || {};
    const persist = () => { (hooks.persist || ((s) => Store.saveActive('obj', s)))(S); };
    clearInterval(timerId);
    const cur = () => byId[S.qids[S.idx]];
    const flushTime = () => { const q = cur(); if (q && S.view === 'q' && !S.done) { S.times[q.id] = (S.times[q.id] || 0) + (Date.now() - S.qStart); } S.qStart = Date.now(); };
    const status = (q) => {
      const a = S.answers[q.id], g = grade(q, a, S.self[q.id]);
      if (S.feedback && S.checked[q.id]) return g ? 'ok' : 'no';
      if (q.type === 'short') return S.self[q.id] || S.checked[q.id] ? 'ans' : '';
      return a != null && String(a).trim() !== '' ? 'ans' : '';
    };
    const recordOne = (q, mode) => {
      const g = grade(q, S.answers[q.id], S.self[q.id]);
      Store.addAttempt({ qid: q.id, topic: q.topic, diff: q.difficulty, source: q.source, kind: kindOf(q), correct: g, ms: S.times[q.id] || 0, mode });
    };
    function finish(auto) {
      if (S.done) return;
      flushTime(); S.done = true; S.view = 'result'; S.finishedAt = Date.now();
      if (!S.feedback) S.qids.forEach((id) => recordOne(byId[id], S.mode)); // exam style: record at submit
      else S.qids.forEach((id) => { if (!S.checked[id]) { /* unchecked in practice: not recorded */ } });
      S.recorded = true;
      persist(); clearInterval(timerId);
      if (hooks.onFinish) hooks.onFinish(S, auto); else { Store.addSession(summary(S)); Store.clearActive('obj'); }
      render();
    }
    function result(S2) { return summary(S2); }
    function render() {
      if (S.view === 'result') return renderResult();
      if (S.view === 'summary') return renderSummary();
      renderQuestion();
    }
    const NOTE_RE = /\s*\(Inside\s+`?main\(\)`?.*?included\.?\)\s*$/;
    const codeify = (t) => U.esc(t).replace(/`([^`]+)`/g, '<code>$1</code>').replace(/(main\(\)|&lt;stdio\.h&gt;|&lt;stdint\.h&gt;)/g, '<code>$1</code>');
    function stemParts(q) {
      const m = q.stem.match(NOTE_RE);
      const stem = codeify(m ? q.stem.replace(NOTE_RE, '') : q.stem);
      const text = m ? m[0].trim() : (q.code && !/\bmain\s*\(|#include/.test(q.code) ? '(Inside `main()`, with <stdio.h> and <stdint.h> included, unless the code shows otherwise.)' : '');
      return { stem, note: text ? `<div class="qnote">${codeify(text).replace(/<code>(<code>.*?<\/code>)<\/code>/g, '$1')}</div>` : '' };
    }
    const FLAG = `<svg class="ic" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"><path d="M4 22V3h16l-3 5 3 5H4"/></svg>`, QICON = `<svg width="46" height="46" viewBox="0 0 24 24" fill="none" stroke="#e83e8c" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="18" height="18" rx="3"/><path d="M7 8l1.2 1.2L10.5 7M7 15l1.2 1.2 2.3-2.2M13 8h4M13 15h4"/></svg>`;
    const hms = (t) => { t = Math.max(0, t); const h = Math.floor(t / 3600), m = Math.floor((t % 3600) / 60), sec = t % 60; return h + ':' + String(m).padStart(2, '0') + ':' + String(sec).padStart(2, '0'); };
    function timerBox() { return S.endsAt ? `<div class="tmrow"><div class="timerbox" id="tm" ${S.hideTm ? 'hidden' : ''}>Time left --</div><button class="btn sec sm" data-action="hidetm">${S.hideTm ? 'Show' : 'Hide'}</button></div>` : ''; }
    function navHTML() {
      const grid = S.qids.map((id, i) => { const q = byId[id]; const st = status(q); return `<button class="nb ${st} ${i === S.idx && S.view === 'q' ? 'cur' : ''} ${S.flags[id] ? 'fl' : ''}" data-action="goto" data-i="${i}" title="Question ${i + 1}">${i + 1}</button>`; }).join('');
      return `<button class="navfab" data-action="navtoggle" aria-label="Quiz navigation"><svg width="26" height="26" viewBox="0 0 24 24" fill="currentColor"><circle cx="4" cy="6" r="1.8"/><circle cx="4" cy="12" r="1.8"/><circle cx="4" cy="18" r="1.8"/><rect x="9" y="5" width="13" height="2.4" rx="1"/><rect x="9" y="10.8" width="13" height="2.4" rx="1"/><rect x="9" y="16.8" width="13" height="2.4" rx="1"/></svg></button><button class="navfab r" data-action="navtoggle" aria-label="Quiz navigation">&#8249;</button><aside class="qnav" id="qnav"><h3>Quiz navigation<button class="x" data-action="navtoggle" aria-label="Close">&times;</button></h3><div class="in">
                <div class="small muted" style="margin-top:6px">Answered ${S.qids.filter((id) => status(byId[id]) !== '').length} / ${S.qids.length} &middot; Flagged ${Object.values(S.flags).filter(Boolean).length}</div>
        <div class="ngrid">${grid}</div>
        <a href="#" data-action="summary">Finish attempt ...</a>
      </div></aside>`;
    }
    function optsHTML(q, review) {
      const a = S.answers[q.id]; const showFb = review || (S.feedback && S.checked[q.id]);
      return q.opts.map((o, i) => {
        const L = 'ABCDEF'[i]; let cls = 'opt';
        if (showFb) { if (q.ans.includes(L)) cls += ' right'; else if (a === L) cls += ' wrong'; if (a === L) cls += ' chosen'; } else if (a === L) cls += ' sel';
        const mk = showFb && a === L ? (q.ans.includes(L) ? '<span class="mkr tick">&#10003;</span>' : '<span class="mkr cross">&#10007;</span>') : '';
        const mono = q.type !== 'tf' && (/\n/.test(o) || (q.code && o.length < 80));
        return `<div class="${cls}" ${showFb ? '' : `data-action="pick" data-l="${L}"`}><span class="rd"></span>${q.type === 'tf' ? '' : `<span class="l">${L.toLowerCase()}.</span>`}<span class="t ${mono ? 'mono' : ''}">${U.esc(o)}</span>${mk}</div>`;
      }).join('');
    }
    function feedbackHTML(q, a, self) {
      const g = grade(q, a, self);
      let h = '';
      if (q.type === 'short') {
        h += `<b>Model answer</b>${U.codeBlock(q.answer)}`;
      } else {
        const right = q.type === 'num' ? q.answer : [].concat(q.ans).join('').split('').map((L) => `${L}. ${q.opts['ABCDEF'.indexOf(L)]}`).join('  |  or  ');
        h += `<b>${g === true ? '<span class="ok">Correct.</span>' : g === false ? '<span class="bad">Incorrect.</span>' : 'Not answered.'}</b> The correct answer is: <b>${U.esc(right)}</b>`;
      }
      if (q.explain) h += `<div style="margin-top:6px"><b>Explanation:</b> ${U.esc(q.explain)}</div>`;
      else if (q.type !== 'short') h += `<div class="muted small" style="margin-top:6px">${q.source === 'Question bank' ? 'The original question bank gives the answer key but no written explanation.' : ''}${q.code ? ' Use "Run this code" to see what a real compiler does.' : ''}</div>`;
      if (q.why) { const parts = Object.entries(q.why).map(([L, r]) => `<div class="why"><b>${L}.</b> ${U.esc(q.opts['ABCDEF'.indexOf(L)]).replace(/\n/g, ' / ')} &mdash; ${U.esc(r)}</div>`); if (parts.length) h += `<div style="margin-top:6px"><b>Why the other options are wrong:</b>${parts.join('')}</div>`; }
      if (q.verified) h += `<div class="small ok" style="margin-top:6px">&#10003; ${U.esc(q.verified)}</div>`;
      if (q.note) h += `<div class="note">${U.esc(q.note)}</div>`;
      h += `<div class="small muted" style="margin-top:6px">Origin: ${U.esc(q.srcDetail)}</div>`;
      if (q.code) h += `<div style="margin-top:6px"><button class="btn sec sm" data-action="sandbox" data-qid="${q.id}">Run this code in the compiler</button></div>`;
      return `<div class="fb ${g === true ? 'good' : g === false ? 'bad' : ''}">${h}</div>`;
    }
    function renderQuestion() {
      const q = cur(); const i = S.idx; const a = S.answers[q.id]; const checked = S.feedback && S.checked[q.id];
      const g = checked ? grade(q, a, S.self[q.id]) : null;
      let input = '';
      if (q.type === 'mcq' || q.type === 'tf') input = `<div class="sel1">${q.type === 'mcq' ? 'Select one:' : ''}</div><div>${optsHTML(q, false)}</div>`;
      else if (q.type === 'num') input = `<label class="ansrow"><span class="ansl">Answer:</span><input type="text" class="numin" id="numans" value="${U.esc(a || '')}" ${checked ? 'disabled' : ''} autocomplete="off"></label>`;
      else input = `<p class="muted small">Short-answer question: work it out, then reveal the model answer and mark yourself honestly.</p>`;
      let controls = '';
      if (S.feedback) {
        if (q.type === 'short') controls = !S.checked[q.id] ? `<button class="btn" data-action="check">Show model answer</button>` : `<span class="small">Did you get it right? </span><button class="btn sm ${S.self[q.id] === 'right' ? '' : 'sec'}" data-action="self" data-v="right">Yes</button> <button class="btn sm ${S.self[q.id] === 'wrong' ? 'red' : 'sec'}" data-action="self" data-v="wrong">No</button>`;
        else controls = !checked ? `<button class="btn" data-action="check">Check</button>` : '';
      }
      const stState = checked ? (g === true ? 'Correct' : g === false ? 'Incorrect' : 'Answered') : status(q) ? 'Answer saved' : 'Not yet answered';
      host.innerHTML = `<div class="crumb"><a href="#/">Dashboard</a><i>/</i><a href="#/">COE251: C Programming</a><i>/</i><span>${U.esc(S.title)}</span></div><div class="qhead"><span class="qicon">${QICON}</span><h1 class="qtitle">${U.esc(S.title)}</h1></div>
      <div class="quiz"><div class="qmain">
        ${timerBox()}
        <div class="que"><div class="qinfo"><div class="qno">Question <b>${i + 1}</b></div><div>${stState}</div><div>Marked out of 1.00</div><div><button class="flagbtn ${S.flags[q.id] ? 'on' : ''}" data-action="flag">${FLAG}${S.flags[q.id] ? ' Flagged' : ' Flag question'}</button></div></div>
        <div class="qbody"><div class="small" style="margin-bottom:6px">${S.feedback || S.mode === 'previous' ? U.srcBadge(q) + `<span class="badge">${U.esc(q.topic)}</span>` : ''}${S.feedback ? U.diffBadge(q.difficulty) : ''}</div>
          <div class="qstem">${stemParts(q).stem}</div>${U.codeBlock(q.code)}${stemParts(q).note}${input}
          <div style="margin-top:8px">${controls}</div>${checked ? feedbackHTML(q, a, S.self[q.id]) : ''}</div></div>
        <div class="navbtns"><button class="btn sec" data-action="prev" ${i === 0 ? 'disabled' : ''}>Previous page</button><button class="btn" data-action="next">${i === S.qids.length - 1 ? 'Finish attempt ...' : 'Next page'}</button></div>
        <p class="hint"><kbd>a</kbd>&ndash;<kbd>d</kbd> choose &nbsp; <kbd>&larr;</kbd> <kbd>&rarr;</kbd> move &nbsp; <kbd>F</kbd> flag</p>
      </div>${navHTML()}</div>`;
      tick();
    }
    function renderSummary() {
      const rows = S.qids.map((id, i) => { const q = byId[id]; const st = status(q); return `<tr><td><a href="#" data-action="goto" data-i="${i}">${i + 1}</a></td><td>${st ? 'Answer saved' : 'Not yet answered'}${S.flags[id] ? ' &middot; <span class="bad">flagged</span>' : ''}</td></tr>`; }).join('');
      const un = S.qids.filter((id) => !status(byId[id])).length;
      host.innerHTML = `<div class="crumb"><a href="#/">Dashboard</a><i>/</i><a href="#/">COE251: C Programming</a><i>/</i><span>${U.esc(S.title)}</span></div><div class="qhead"><span class="qicon">${QICON}</span><h1 class="qtitle">${U.esc(S.title)}</h1></div><h2 class="sumh">Summary of attempt</h2><div class="quiz"><div class="qmain">${timerBox()}<div class="card"><table class="t"><tr><th>Question</th><th>Status</th></tr>${rows}</table>
        ${un ? `<p class="warnbox" style="margin-top:10px">${un} question(s) are not yet answered.</p>` : ''}
        <div class="row" style="margin-top:12px"><button class="btn sec" data-action="back">Return to attempt</button><button class="btn" data-action="submit">Submit all and finish</button></div></div></div>${navHTML()}</div>`;
      tick();
    }
    function reviewItem(q, i) {
      const a = S.answers[q.id], g = grade(q, a, S.self[q.id]), sp = stemParts(q);
      const st = g === true ? 'Correct' : g === false ? 'Incorrect' : 'Not answered';
      const optsBlock = q.opts ? `<div class="sel1">${q.type === 'mcq' ? 'Select one:' : ''}</div><div>${optsHTML(q, true)}</div>` : q.type === 'num' ? `<div class="ansrow"><span class="ansl">Answer:</span><div class="numin ro">${U.esc(a == null || a === '' ? '(no answer)' : a)}</div></div>` : '';
      return `<div class="rvq" data-g="${g}" data-f="${S.flags[q.id] ? 1 : 0}"><div class="qinfo"><div class="qno">Question <b>${i + 1}</b></div><div class="${g === true ? 'ok' : g === false ? 'bad' : ''}">${st}</div><div>Mark ${g === true ? '1.00' : '0.00'} out of 1.00</div>${S.flags[q.id] ? `<div>${FLAG} Flagged</div>` : ''}</div>
        <div class="qbody"><div class="small" style="margin-bottom:6px">${U.srcBadge(q)}<span class="badge">${U.esc(q.topic)}</span></div><div class="qstem">${sp.stem}</div>${U.codeBlock(q.code)}${sp.note}${optsBlock}${feedbackHTML(q, a, S.self[q.id])}<div class="small muted" style="margin-top:8px">Time spent: ${U.fmtTime((S.times[q.id] || 0) / 1000)}</div></div></div>`;
    }
    function renderResult() {
      const sm = summary(S);
      const tr = Object.entries(sm.topics).sort((a, b) => a[1].ok / a[1].n - b[1].ok / b[1].n).map(([t, v]) => `<tr><td>${U.esc(t)}</td><td>${v.ok} / ${v.n}</td><td>${U.bar(U.pct(v.ok, v.n))}</td><td>${U.pct(v.ok, v.n)}%</td></tr>`).join('');
      host.innerHTML = `<div class="crumb"><a href="#/">Dashboard</a><i>/</i><a href="#/">COE251: C Programming</a><i>/</i><span>${U.esc(S.title)}</span></div><div class="qhead"><span class="qicon">${QICON}</span><h1 class="qtitle">${U.esc(S.title)}</h1></div>
      <table class="gt"><tr><th>Started on</th><td>${U.fmtDate(S.startedAt)}</td></tr><tr><th>State</th><td>Finished</td></tr><tr><th>Completed on</th><td>${U.fmtDate(S.finishedAt || Date.now())}</td></tr><tr><th>Time taken</th><td>${U.fmtDur(sm.seconds)}</td></tr>
        <tr><th>Marks</th><td>${sm.correct.toFixed(2)}/${sm.total.toFixed(2)}</td></tr><tr><th>Grade</th><td><b>${(100 * sm.correct / (sm.total || 1)).toFixed(2)}</b> out of 100.00</td></tr><tr><th>Summary</th><td>${sm.correct} correct &middot; ${sm.wrong} incorrect &middot; ${sm.unanswered} unanswered</td></tr></table>
      <h2>Topic by topic</h2><div class="card"><table class="t"><tr><th>Topic</th><th>Correct</th><th></th><th>%</th></tr>${tr}</table></div>
      <div class="row" style="margin:18px 0 12px"><h2 style="margin:0">Review</h2><span class="sp"></span><select id="rvf"><option value="all">All questions</option><option value="wrong">Incorrect / unanswered</option><option value="flag">Flagged</option></select></div>
      <div id="rvlist">${S.qids.map((id, i) => reviewItem(byId[id], i)).join('')}</div>
      ${hooks.afterResult ? '' : `<div class="row" style="margin-top:18px"><a class="btn" href="#/objective">Finish review</a><button class="btn sec" data-action="retrywrong">Practise the ones I got wrong</button></div>`}`;
      const sel = host.querySelector('#rvf');
      if (sel) sel.onchange = () => host.querySelectorAll('#rvlist .rvq').forEach((d) => { const v = sel.value; d.hidden = v === 'wrong' ? d.dataset.g === 'true' : v === 'flag' ? d.dataset.f !== '1' : false; });
    }
    function tick() {
      if (!S.endsAt) return;
      const el = host.querySelector('#tm');
      const rem = Math.round((S.endsAt - Date.now()) / 1000);
      if (el) { el.textContent = 'Time left ' + hms(rem); el.classList.toggle('low', rem < 120); }
      if (rem <= 0 && !S.done) finish(true);
    }
    if (keyH) document.removeEventListener('keydown', keyH);
    keyH = (e) => {
      if (!document.body.contains(host) || S.view !== 'q' || S.done || e.ctrlKey || e.metaKey || e.altKey) return;
      if (/^(INPUT|TEXTAREA|SELECT)$/.test((e.target.tagName || ''))) return;
      const k = e.key.toLowerCase(), opts = host.querySelectorAll('.opt[data-action=pick]');
      if (k === 'arrowright') host.querySelector('[data-action=next]')?.click();
      else if (k === 'arrowleft') host.querySelector('[data-action=prev]:not([disabled])')?.click();
      else if (k === 'f') host.querySelector('[data-action=flag]')?.click();
      else if (/^[a-f]$/.test(k) && opts[k.charCodeAt(0) - 97]) opts[k.charCodeAt(0) - 97].click();
      else if (/^[1-6]$/.test(k) && opts[+k - 1]) opts[+k - 1].click();
      else return;
      e.preventDefault();
    };
    document.addEventListener('keydown', keyH);
    host.onclick = (e) => {
      const el = e.target.closest('[data-action]'); if (!el) return; e.preventDefault();
      const act = el.dataset.action; const q = cur();
      if (act === 'pick') { if (S.feedback && S.checked[q.id]) return; S.answers[q.id] = el.dataset.l; persist(); render(); }
      else if (act === 'navtoggle') { const nv = host.querySelector('#qnav'); if (innerWidth > 900) { nv.classList.toggle('shut'); host.querySelector('.quiz').classList.toggle('shut'); } else nv.classList.toggle('open'); }
      else if (act === 'hidetm') { S.hideTm = !S.hideTm; const t = host.querySelector('#tm'); if (t) t.hidden = S.hideTm; el.textContent = S.hideTm ? 'Show' : 'Hide'; }
      else if (act === 'flag') { S.flags[q.id] = !S.flags[q.id]; persist(); render(); }
      else if (act === 'goto') { flushTime(); S.idx = +el.dataset.i; S.view = 'q'; persist(); render(); window.scrollTo(0, 0); }
      else if (act === 'prev') { flushTime(); S.idx = Math.max(0, S.idx - 1); persist(); render(); window.scrollTo(0, 0); }
      else if (act === 'next') { flushTime(); if (S.idx >= S.qids.length - 1) S.view = 'summary'; else S.idx++; persist(); render(); window.scrollTo(0, 0); }
      else if (act === 'summary') { flushTime(); S.view = 'summary'; persist(); render(); }
      else if (act === 'back') { S.view = 'q'; S.qStart = Date.now(); persist(); render(); }
      else if (act === 'submit') { if (confirm('Submit all answers and finish? You cannot change them afterwards.')) finish(false); }
      else if (act === 'check') {
        if (q.type === 'num') { const v = host.querySelector('#numans'); if (v) S.answers[q.id] = v.value; }
        flushTime(); S.checked[q.id] = true;
        if (q.type !== 'short') recordOne(q, S.mode);
        persist(); render();
      } else if (act === 'self') { const first = !S.self[q.id]; S.self[q.id] = el.dataset.v; if (first || true) { /* record once per question */ if (!S.recSelf) S.recSelf = {}; if (!S.recSelf[q.id]) { S.recSelf[q.id] = 1; recordOne(q, S.mode); } else { const h = Store.data().attempts; for (let k = h.length - 1; k >= 0; k--) if (h[k].qid === q.id) { h[k].correct = el.dataset.v === 'right'; break; } } } persist(); render(); }
      else if (act === 'sandbox') { sessionStorage.setItem('csim.sandbox', U.wrapSnippet(byId[el.dataset.qid].code)); location.hash = '#/sandbox'; }
      else if (act === 'retrywrong') { const ids = S.qids.filter((id) => grade(byId[id], S.answers[id], S.self[id]) !== true); if (!ids.length) return U.toast('Nothing wrong to retry'); const s2 = newSession('practice', 'Retry: questions to revisit', ids, 0, true); Store.saveActive('obj', s2); location.hash = '#/obj/run'; location.reload(); }
    };
    host.oninput = (e) => { if (e.target.id === 'numans') { const q = cur(); S.answers[q.id] = e.target.value; persist(); } };
    host.onkeydown = (e) => { if (e.target.id === 'numans' && e.key === 'Enter' && S.feedback) { e.preventDefault(); host.querySelector('[data-action=check]')?.click(); } };
    S.qStart = Date.now();
    if (S.endsAt) timerId = setInterval(tick, 1000);
    render();
    return { finish, S };
  }

  function summary(S) {
    let correct = 0, wrong = 0, un = 0; const topics = {};
    for (const id of S.qids) {
      const q = byId[id]; const g = grade(q, S.answers[id], S.self[id]);
      if (g === true) correct++; else if (g === false) wrong++; else un++;
      const t = (topics[q.topic] = topics[q.topic] || { ok: 0, n: 0 }); t.n++; if (g === true) t.ok++;
    }
    const total = S.qids.length;
    return { kind: 'objective', mode: S.mode, title: S.title, total, correct, wrong, unanswered: un, pct: U.pct(correct, total), topics, seconds: Math.round(((S.finishedAt || Date.now()) - S.startedAt) / 1000) };
  }

  // ---------- menu screen ----------
  function home(host) {
    const act = Store.loadActive('obj');
    const tps = topics(); const opt = (arr) => arr.map((t) => `<option>${U.esc(t)}</option>`).join('');
    const cnt = (f) => Q.filter(f).length;
    host.innerHTML = `<h1>Objective examination</h1>
    ${act && !act.done ? `<div class="warnbox row" style="margin-bottom:12px"><span>You have an unfinished attempt: <b>${U.esc(act.title)}</b>.</span><span class="sp"></span><a class="btn sm" href="#/obj/run">Resume</a> <button class="btn sec sm" id="discard">Discard</button></div>` : ''}
    <p class="muted">Bank: <b>${Q.length}</b> questions &mdash; ${cnt((q) => q.source === 'Question bank')} from your PDF question bank (original), ${cnt((q) => q.source === 'VClass quiz')} from your VClass quizzes (original wording), ${cnt((q) => q.source === 'Generated')} generated variations. Every question shows where it came from.</p>
    <div class="grid">
    <div class="card"><h3>1. Full Examination Mode</h3><p class="small muted">Timed, no answers until you submit. Questions are weighted toward the topics and code-reading style seen in your quizzes.</p>
      <div class="row"><label class="f">Questions<input type="number" id="f_n" value="30" min="5" max="100" style="width:80px"></label><label class="f">Minutes<input type="number" id="f_m" value="35" min="5" max="180" style="width:80px"></label></div>
      <label class="small"><input type="checkbox" id="f_ext"> include topics beyond Lectures 1-7 (strings, structs, advanced pointers)</label><br><button class="btn" id="go_full" style="margin-top:8px">Start exam</button></div>
    <div class="card"><h3>2. Practice Mode</h3><p class="small muted">Immediate feedback and explanations after each answer.</p>
      <div class="row"><label class="f">Questions<input type="number" id="p_n" value="15" min="3" max="100" style="width:80px"></label><label class="f">Difficulty<select id="p_d"><option value="">any</option><option>easy</option><option>medium</option><option>hard</option></select></label></div>
      <button class="btn" id="go_prac" style="margin-top:8px">Start practice</button></div>
    <div class="card"><h3>3. Weakness Mode</h3><p class="small muted">Prioritises topics and exact questions you keep getting wrong. ${Store.data().attempts.length ? '' : '<b>No history yet</b> &mdash; it will pick a broad mix until you have answered some questions.'}</p>
      <label class="f">Questions<input type="number" id="w_n" value="15" min="3" max="100" style="width:80px"></label><button class="btn" id="go_weak" style="margin-top:8px">Start weakness mode</button></div>
    <div class="card"><h3>4. Topic Practice</h3><div class="row"><label class="f">Topic<select id="t_t">${opt(tps)}</select></label><label class="f">Difficulty<select id="t_d"><option value="">any</option><option>easy</option><option>medium</option><option>hard</option></select></label><label class="f">Questions<input type="number" id="t_n" value="15" min="3" max="100" style="width:80px"></label></div><button class="btn" id="go_topic" style="margin-top:8px">Start topic practice</button></div>
    <div class="card"><h3>5. Previous Questions Mode</h3><p class="small muted">Only ORIGINAL questions: your VClass quizzes and your PDF question bank. Origin is labelled on each question.</p>
      <div class="row"><label class="f">Source<select id="v_s"><option value="both">VClass + PDF bank</option><option value="VClass quiz">VClass quizzes only (${cnt((q) => q.source === 'VClass quiz')})</option><option value="Question bank">PDF bank only</option></select></label><label class="f">Topic<select id="v_t"><option value="">all</option>${opt(tps)}</select></label><label class="f">Questions<input type="number" id="v_n" value="20" min="3" max="100" style="width:80px"></label></div><button class="btn" id="go_prev" style="margin-top:8px">Start</button></div>
    </div>`;
    const $ = (id) => host.querySelector('#' + id); const val = (id) => $(id).value;
    const start = (s) => { Store.saveActive('obj', s); location.hash = '#/obj/run'; };
    if ($('discard')) $('discard').onclick = () => { Store.clearActive('obj'); home(host); };
    $('go_full').onclick = () => start(newSession('full', 'Full Examination (objective)', pickFull(+val('f_n'), $('f_ext').checked), +val('f_m') * 60, false));
    $('go_prac').onclick = () => { const d = val('p_d'); start(newSession('practice', 'Practice Mode', pickFilter((q) => q.scope === 'core' && (!d || q.difficulty === d), +val('p_n')), 0, true)); };
    $('go_weak').onclick = () => start(newSession('weakness', 'Weakness Mode', pickWeak(+val('w_n')), 0, true));
    $('go_topic').onclick = () => { const t = val('t_t'), d = val('t_d'); start(newSession('topic', 'Topic Practice: ' + t, pickFilter((q) => q.topic === t && (!d || q.difficulty === d), +val('t_n')), 0, true)); };
    $('go_prev').onclick = () => { const s = val('v_s'), t = val('v_t'); start(newSession('previous', 'Previous Questions', pickFilter((q) => q.source !== 'Generated' && (s === 'both' || q.source === s) && (!t || q.topic === t), +val('v_n')), 0, true)); };
  }
  function run(host) {
    const S = Store.loadActive('obj');
    if (!S) { host.innerHTML = '<p class="card">No active attempt. <a href="#/objective">Go to the objective menu</a>.</p>'; return; }
    S.qids = S.qids.filter((id) => byId[id]);
    if (S.done) S.view = 'result';
    return mount(host, S, {});
  }
  let keyH = null;
  const stop = () => { clearInterval(timerId); if (keyH) { document.removeEventListener('keydown', keyH); keyH = null; } };
  return { init, get, all, topics, grade, newSession, mount, summary, home, run, stop, pickFull, pickWeak, pickFilter, topicStats, history, kindOf };
})();
