'use strict';
(async function () {
  const app = document.getElementById('app');
  try {
    await Engine.install();
    const [obj, cod] = await Promise.all([fetch('data/objective.json').then((r) => r.json()), U.api('/api/coding')]);
    Obj.init(obj); Coding.init(cod);
  } catch (e) { app.innerHTML = '<p class="card bad">Could not load the question data. Start the app with <code>node server.js</code> and open http://localhost:3000. (' + U.esc(e.message) + ')</p>'; return; }

  function home() {
    const d = Store.data(), a = d.attempts.length, cc = d.coding.length;
    const ok = d.attempts.filter((x) => x.correct).length;
    const o = Store.loadActive('obj'), s = Store.loadActive('sim'), x = Store.loadActive('cex');
    const res = [];
    if (o && !o.done) res.push(['Objective: ' + o.title, '#/obj/run']);
    if (x && !x.done) res.push(['Coding exam: ' + x.title, '#/coding/exam']);
    if (s && !s.final) res.push(['Full midsem simulation', '#/sim/run']);
    const tile = (href, rgb, ico, title, sub) => `<a class="course-card" href="${href}"><div class="img" style="background-color:${rgb}">${ico}</div><div class="info"><b>${title}</b><span>${sub}</span></div></a>`;
    app.innerHTML = `<div class="dash-wrap"><h1>Dashboard</h1>
    <div class="card"><h3>Start an exam</h3><div id="launch"></div></div>
    <div class="card"><h3>Timeline</h3>${res.length ? res.map((r) => `<div class="resume"><span>${U.esc(r[0])}</span><span class="sp"></span><a class="btn sm" href="${r[1]}">Resume</a></div>`).join('') : '<div class="noact"><img src="img/activities.svg" alt="" width="70" height="70"><p>No activities require action</p></div>'}</div>
    <div class="card"><h3>Your progress</h3>${a + cc ? `<div class="statrow"><div><b>${a}</b>objective answered</div><div><b>${a ? Math.round((100 * ok) / a) : 0}%</b>objective accuracy</div><div><b>${cc}</b>coding submissions</div></div><p style="margin:12px 0 0"><a href="#/dashboard">View weaknesses and recommended practice</a></p>` : '<div class="noact"><p>No activity yet. Pick an exam type above.</p></div>'}</div>
    <div class="card"><h3>Study resources</h3><div class="cc-row">
      ${tile('#/coding', 'rgb(24,119,170)', '&lt;/&gt;', 'Coding questions', `${Coding.all().length} questions`)}
      ${tile('#/dashboard', 'rgb(19,140,150)', '&#8599;', 'My progress', 'Weak topics, recommendations')}
      ${tile('#/report', 'rgb(70,110,170)', 'i', 'Assessment report', 'What the quizzes and labs test')}
      ${tile('#/sandbox', 'rgb(40,90,140)', '&gt;_', 'Sandbox', 'Free C editor')}
    </div></div></div>`;
    Launcher.render(app.querySelector('#launch'));
  }

  let sandboxCM = null;
  function sandbox() {
    const preset = sessionStorage.getItem('csim.sandbox'); sessionStorage.removeItem('csim.sandbox');
    const code = preset || localStorage.getItem('csim.sandbox.code') || '#include <stdio.h>\n\nint main(void)\n{\n    int n;\n    printf("Enter a number: ");\n    scanf("%d", &n);\n    printf("Square = %d\\n", n * n);\n    return 0;\n}\n';
    app.innerHTML = `<h1>Sandbox</h1><div class="edwrap"><div class="edbar"><button class="btn" id="run">&#9654; Run</button><button class="btn sec" id="fmt">Format code</button><button class="btn sec" id="clr">Clear output</button><span class="sp"></span><span class="small muted" id="st">Ctrl+Enter to run</span></div><div id="ed"></div><div class="io"><div><h4>Program input (stdin)</h4><textarea id="stdin" spellcheck="false">7</textarea></div><div><h4>Compilation / output</h4><div class="out" id="out"></div></div></div></div>`;
    const cm = CodeMirror(app.querySelector('#ed'), { value: code, mode: 'text/x-csrc', lineNumbers: true, indentUnit: 4, tabSize: 4, matchBrackets: true, autoCloseBrackets: true, styleActiveLine: true, extraKeys: { 'Ctrl-Enter': () => run(), Tab: (c) => c.replaceSelection('    ', 'end') } });
    cm.on('change', () => localStorage.setItem('csim.sandbox.code', cm.getValue()));
    sandboxCM = cm; setTimeout(() => cm.refresh(), 50);
    const run = async () => {
      const out = app.querySelector('#out'); out.textContent = 'Compiling...'; app.querySelector('#run').disabled = true;
      try { out.innerHTML = Coding_console(await U.api('/api/run', { code: cm.getValue(), stdin: app.querySelector('#stdin').value })); } catch (e) { out.textContent = 'Server error: ' + e.message; }
      app.querySelector('#run').disabled = false;
    };
    app.querySelector('#run').onclick = run;
    app.querySelector('#fmt').onclick = () => cm.setValue(U.formatC(cm.getValue()));
    app.querySelector('#clr').onclick = () => (app.querySelector('#out').textContent = '');
  }
  function Coding_console(res) {
    const fmt = (t) => U.esc(t).split('\n').map((l) => (/error/.test(l) ? `<span class="e">${l}</span>` : /warning/.test(l) ? `<span class="w">${l}</span>` : l)).join('\n');
    if (!res.compile.ok) return `<span class="e">&#10007; Compilation failed</span>\n${fmt(res.compile.output)}`;
    let h = `<span class="g">&#10003; Compiled</span> (${res.compile.ms} ms)`;
    if (res.compile.output) h += `\n<span class="w">Warnings:</span>\n${fmt(res.compile.output)}`;
    h += `\n--- program output ---\n${U.esc(res.run.stdout)}`;
    if (res.run.stderr) h += `\n<span class="e">${U.esc(res.run.stderr)}</span>`;
    h += res.run.status ? `\n<span class="e">&#10007; ${U.esc(res.run.status)}</span>` : `\n<span class="g">--- exited normally (${res.run.ms} ms) ---</span>`;
    return h;
  }

  function route() {
    Obj.stop(); Coding.stop();
    const h = (location.hash || '#/').replace(/^#\/?/, ''); const parts = h.split('/');
    document.querySelectorAll('#nav a').forEach((a) => a.classList.toggle('on', a.dataset.r === (['obj', 'sim', 'objective'].includes(parts[0]) ? '' : parts[0])));
    document.getElementById('nav').classList.remove('open');
    window.scrollTo(0, 0);
    app.onclick = null; app.oninput = null; app.onkeydown = null;
    const p0 = parts[0];
    if (p0 === '') home();
    else if (p0 === 'objective' || (p0 === 'sim' && !parts[1])) location.hash = '#/';
    else if (p0 === 'obj' && parts[1] === 'run') Obj.run(app);
    else if (p0 === 'coding' && !parts[1]) Coding.home(app);
    else if (p0 === 'coding' && parts[1] === 'exam') Coding.examPage(app);
    else if (p0 === 'coding') Coding.practice(app, parts[1]);
    else if (p0 === 'sim' && parts[1] === 'run') Sim.run(app);
    else if (p0 === 'dashboard') Dash.render(app);
    else if (p0 === 'report') Report.render(app);
    else if (p0 === 'sandbox') sandbox();
    else home();
  }
  document.getElementById('burger').onclick = () => document.getElementById('nav').classList.toggle('open');
  window.addEventListener('hashchange', route);
  route();
})();
