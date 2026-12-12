'use strict';
// "Start an exam" block for the Dashboard: Moodle-style tabs, one compact form per exam type.
const Launcher = (() => {
  const TABS = [
    ['full', 'Full examination'], ['practice', 'Practice'], ['weak', 'Weakness'], ['topic', 'Topic practice'],
    ['prev', 'Previous questions'], ['code', 'Coding exam'], ['sim', 'Full midsem'],
  ];
  let cur = 'full';
  const num = (id, label, v, min, max, w) => `<label class="f">${label}<input type="number" id="${id}" value="${v}" min="${min}" max="${max}" style="width:${w || 84}px"></label>`;
  const sel = (id, label, opts) => `<label class="f">${label}<select id="${id}">${opts}</select></label>`;
  const opts = (arr) => arr.map((t) => `<option>${U.esc(t)}</option>`).join('');
  const diff = '<option value="">any</option><option>easy</option><option>medium</option><option>hard</option>';

  function panel() {
    const tps = Obj.topics(), all = Obj.all();
    const nVc = all.filter((q) => q.source === 'VClass quiz').length;
    switch (cur) {
      case 'full': return ['Timed. No answers until you submit. Questions are weighted toward the topics and code-reading style of your quizzes.',
        num('f_n', 'Questions', 30, 5, 100) + num('f_m', 'Minutes', 35, 5, 180) + '<label class="chk"><input type="checkbox" id="f_ext"> include topics beyond Lectures 1-7</label>', 'Start exam'];
      case 'practice': return ['Immediate feedback and an explanation after each answer.', num('p_n', 'Questions', 15, 3, 100) + sel('p_d', 'Difficulty', diff), 'Start practice'];
      case 'weak': return [Store.data().attempts.length ? 'Picks the topics and exact questions you keep getting wrong.' : 'No history yet: it will pick a broad mix until you have answered some questions.', num('w_n', 'Questions', 15, 3, 100), 'Start weakness mode'];
      case 'topic': return ['Questions from one topic only.', sel('t_t', 'Topic', opts(tps)) + sel('t_d', 'Difficulty', diff) + num('t_n', 'Questions', 15, 3, 100), 'Start topic practice'];
      case 'prev': return ['Only original questions: your VClass quizzes and your PDF question bank. Origin is labelled on each question.',
        sel('v_s', 'Source', `<option value="both">VClass + PDF bank</option><option value="VClass quiz">VClass quizzes only (${nVc})</option><option value="Question bank">PDF bank only</option>`) + sel('v_t', 'Topic', '<option value="">all</option>' + opts(tps)) + num('v_n', 'Questions', 20, 3, 100), 'Start'];
      case 'code': return ['Live C with a real compiler. Marked against hidden tests when you submit; solutions stay hidden until you finish.',
        num('c1', 'Level 1', 1, 0, 8, 70) + num('c2', 'Level 2', 1, 0, 8, 70) + num('c3', 'Level 3', 1, 0, 8, 70) + num('cm', 'Minutes', 60, 10, 240), 'Start coding exam'];
      default: return ['Part A (objective) then Part B (live coding), each with its own timer, then a final report.',
        num('an', 'Part A questions', 20, 5, 60) + num('am', 'Part A minutes', 25, 5, 120) + num('b1', 'B level 1', 1, 0, 5, 64) + num('b2', 'B level 2', 1, 0, 5, 64) + num('b3', 'B level 3', 1, 0, 5, 64) + num('bm', 'Part B minutes', 50, 10, 180)
        + sel('ord', 'Order', '<option value="AB">Part A then Part B</option><option value="BA">Part B then Part A</option>') + num('wa', 'Part A counts (%)', 40, 0, 100) + '<label class="chk"><input type="checkbox" id="aext"> Part A beyond Lectures 1-7</label>', 'Start simulation'];
    }
  }

  function go(host) {
    const v = (id) => host.querySelector('#' + id).value, n = (id) => +v(id), chk = (id) => host.querySelector('#' + id).checked;
    const run = (s) => { Store.saveActive('obj', s); location.hash = '#/obj/run'; };
    if (cur === 'full') run(Obj.newSession('full', 'Full Examination (objective)', Obj.pickFull(n('f_n'), chk('f_ext')), n('f_m') * 60, false));
    else if (cur === 'practice') { const d = v('p_d'); run(Obj.newSession('practice', 'Practice Mode', Obj.pickFilter((q) => q.scope === 'core' && (!d || q.difficulty === d), n('p_n')), 0, true)); }
    else if (cur === 'weak') run(Obj.newSession('weakness', 'Weakness Mode', Obj.pickWeak(n('w_n')), 0, true));
    else if (cur === 'topic') { const t = v('t_t'), d = v('t_d'); run(Obj.newSession('topic', 'Topic Practice: ' + t, Obj.pickFilter((q) => q.topic === t && (!d || q.difficulty === d), n('t_n')), 0, true)); }
    else if (cur === 'prev') { const s = v('v_s'), t = v('v_t'); run(Obj.newSession('previous', 'Previous Questions', Obj.pickFilter((q) => q.source !== 'Generated' && (s === 'both' || q.source === s) && (!t || q.topic === t), n('v_n')), 0, true)); }
    else if (cur === 'code') {
      const ids = []; [1, 2, 3].forEach((lv) => ids.push(...U.shuffle(Coding.all().filter((q) => q.level === lv)).slice(0, n('c' + lv)).map((q) => q.id)));
      if (!ids.length) return U.toast('Choose at least one question');
      Store.saveActive('cex', Coding.newExam('Live Coding Examination', ids, n('cm') * 60)); location.hash = '#/coding/exam';
    } else {
      const cfg = { an: n('an'), am: n('am'), aext: chk('aext'), b: [n('b1'), n('b2'), n('b3')], bm: n('bm'), wa: n('wa') };
      if (cfg.b.reduce((a, b) => a + b, 0) === 0) return U.toast('Part B needs at least one coding question');
      Store.saveActive('sim', { cfg, order: v('ord').split(''), p: 0, parts: {}, partDone: {}, results: {}, final: false, startedAt: Date.now() }); location.hash = '#/sim/run';
    }
  }

  function render(host) {
    const [desc, fields, btn] = panel();
    host.innerHTML = `<ul class="nav-tabs">${TABS.map(([k, l]) => `<li><a href="#" class="${k === cur ? 'active' : ''}" data-tab="${k}">${l}</a></li>`).join('')}</ul>
      <div class="tabpane"><p class="tdesc">${desc}</p><div class="frow">${fields}</div><button class="btn" id="lgo">${btn}</button></div>`;
    host.querySelectorAll('[data-tab]').forEach((a) => (a.onclick = (e) => { e.preventDefault(); cur = a.dataset.tab; render(host); }));
    host.querySelector('#lgo').onclick = () => go(host);
  }
  return { render };
})();
