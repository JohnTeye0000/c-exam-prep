'use strict';
// Assessment Intelligence Report (Phase 3). Counts are computed live from the loaded data;
// narrative findings are tagged OBSERVED / INFERRED / SPECULATIVE.
const Report = (() => {
  const tag = (t) => ({ o: '<span class="badge orig">OBSERVED</span>', i: '<span class="badge vc">INFERRED</span>', s: '<span class="badge gen">SPECULATIVE</span>' }[t]);
  function render(host) {
    const Q = Obj.all(); const by = (f) => Q.filter(f).length;
    const topics = Obj.topics();
    const rows = topics.map((t) => { const items = Q.filter((q) => q.topic === t); return `<tr><td>${U.esc(t)}</td><td>${items.filter((q) => q.source === 'Question bank').length}</td><td>${items.filter((q) => q.source === 'VClass quiz').length}</td><td>${items.filter((q) => q.source === 'Generated').length}</td><td>${items.filter((q) => q.difficulty === 'easy').length} / ${items.filter((q) => q.difficulty === 'medium').length} / ${items.filter((q) => q.difficulty === 'hard').length}</td><td>${items.filter((q) => q.code).length}</td></tr>`; }).join('');
    const cl = Coding.all(); const lv = (n) => cl.filter((q) => q.level === n).length;
    host.innerHTML = `<h1>Assessment intelligence report</h1>
    <p class="muted">Built from: your PDF question bank (${by((q) => q.source === 'Question bank')} usable questions), the lecture PDFs (Lectures 1-7), your submitted Lab 1-4, 6 and 7 solutions, and the two VClass quiz reviews that the course allows you to open (Quiz 6 and Quiz 7, 12 questions each). Tags: ${tag('o')} seen directly in the materials, ${tag('i')} reasonable reading of them, ${tag('s')} a guess. Nothing here is a guaranteed exam question.</p>
    <h2>1. Assessment overview</h2><div class="card"><ul>
      <li>${tag('o')} The course is <b>"C Programming for Electrical Engineers" (COE 251)</b>. Seven lectures: source to program, variables/types/arithmetic, decisions and bitwise, loops, arrays, functions, pointers. Each has a lecture quiz and a 40-minute lab.</li>
      <li>${tag('o')} Quiz 5 and 7 allow 2 attempts and show a 20-minute limit; Quiz 6 and 7 are graded out of 10 and show per-question feedback. Quizzes 1, 2, 4 and 5 say "Review not permitted", so their questions could not be read. Quiz 3 has not been attempted; I did not start it for you.</li>
      <li>${tag('o')} The lecturer's own slides include a "Last year's trial question" (Lecture 5: loop with <code>i &lt;= 5</code> over a 5-element array), so past-style questions reuse lecture examples.</li>
      <li>${tag('o')} Course framing is embedded-systems: ADC counts, GPIO ports, status registers, battery and sensor examples, GCC warnings, MISRA, <code>volatile</code>.</li></ul></div>
    <h2>2. Objective examination patterns</h2><div class="card"><ul>
      <li>${tag('o')} <b>Structure of the two readable quizzes:</b> both are 12 questions = 6 multiple-choice (4 options) + 5 typed-number answers + 1 true/false.</li>
      <li>${tag('o')} <b>About two thirds are code questions</b> ("What does this code print?" / "What number does this code print?"): 8 of 12 in Quiz 6 and 7 of 12 in Quiz 7. Their snippets are 4-12 lines and nearly always about a single trap.</li>
      <li>${tag('o')} <b>Traps tested:</b> call by value vs by address, static locals, recursion trace, scope/shadowing, <code>sizeof</code> of an array parameter (decays to a pointer), pointer arithmetic by element not by byte, bit set/toggle on a port, uninitialised pointer, missing <code>return</code>, <code>&amp;</code> in <code>scanf</code>.</li>
      <li>${tag('o')} <b>Concept (no code) questions ask "why"</b>: purpose of a prototype, why MISRA forbids recursion, why registers are <code>volatile</code>, what <code>&amp;x</code> means.</li>
      <li>${tag('o')} The <b>PDF bank</b> is much more traditional (${by((q) => q.source === 'Question bank' && q.type === 'mcq')} multiple-choice, ${by((q) => q.source === 'Question bank' && q.type === 'short')} show-the-output / short-answer items), covers all C topics from <code>main()</code> to unions, and ${by((q) => q.source === 'Question bank' && q.code)} of its questions contain code.</li></ul></div>
    <h2>3. Practical (lab) patterns</h2><div class="card"><ul>
      <li>${tag('o')} Every lab = <b>3 tasks (40 minutes) plus a challenge</b>. Task shapes seen: <b>(a) complete the TODOs / write functions</b> around a given main(); <b>(b) find and fix bugs</b> (compile errors, warnings, one logic bug per function); <b>(c) simulate a hardware register</b> (bit operations on a <code>uint8_t</code> port or status byte).</li>
      <li>${tag('o')} Tasks carry their <b>expected output inside the file</b> (e.g. "expected 0x81"), so correctness is output-based. Exact print formats matter (<code>%.2f</code>, <code>0x%02X</code>, column widths).</li>
      <li>${tag('o')} Most programs are non-interactive (fixed values); a few read with <code>scanf</code> (Lab 2 Ohm's law, Lab 3 battery monitor, Lab 4 timer tool).</li>
      <li>${tag('o')} Skills by lab: L1 printf, escapes, fixing syntax and linker errors; L2 types, integer vs real division, <code>scanf</code>, <code>uint32_t</code> arithmetic; L3 if/else chains, <code>switch</code>, shifts and masks, joining bytes into a signed value; L4 for-loop tables, off-by-one / missing 0 / stray semicolon, exponential filter, search with break, enum state machine; L5 (task list only; no submission found) min/max/mean, array bug-fixing, lookup table, ring buffer; L6 write functions (series, parallel, divider), fix three one-bug functions, GPIO set/clear/toggle/read; L7 pointer basics, pointer-parameter functions, GPIO driver with <code>uint8_t *</code>.</li>
      <li>${tag('i')} A live coding exam will most likely resemble a lab task: <b>short, output-checked programs that combine one or two of these skills</b>, with a given skeleton or a clear specification.</li></ul></div>
    <h2>4. Topic frequency and difficulty (live counts of the question banks in this app)</h2><div class="card"><table class="t"><tr><th>Topic</th><th>PDF bank</th><th>VClass quiz</th><th>Generated</th><th>Easy / Med / Hard</th><th>With code</th></tr>${rows}</table>
      <p class="small muted">Difficulty is a heuristic (code length, topic) for bank questions and my judgement for generated ones. ${tag('i')} By lecture weight the quizzes lean on functions, pointers, bitwise/ports and loops more than the PDF bank does.</p></div>
    <h2>5. Conceptual gaps</h2><div class="card"><ul>
      <li>${tag('o')} The PDF bank contains <b>no question using fixed-width types</b> (<code>uint8_t</code>, <code>uint32_t</code>, <code>int16_t</code>) although the labs and quizzes use them constantly, only a handful on shifts/masks/XOR, one on <code>enum</code>, and only 3 mentioning <code>volatile</code>. I generated questions to fill these (Decisions &amp; Bitwise, Types &amp; Arithmetic, Pointers).</li>
      <li>${tag('o')} The bank has little on <b>reading compiler warnings and linker errors</b> (Lab 1) and on <b>precise printf formatting of hex and widths</b> as used in the labs; generated questions cover both.</li>
      <li>${tag('o')} The bank has ~${by((q) => q.source === 'Question bank' && q.scope === 'extended')} questions on strings, structures, unions, command-line arguments and function pointers that are <b>beyond Lectures 1-7</b>. They stay available but are excluded from exam mode unless you tick "include topics beyond Lectures 1-7".</li>
      <li>${tag('o')} Lecture topics with <b>no matching lab submission available to me</b>: Lab 5 (arrays). The arrays coding questions are therefore modelled on the Lecture 5 slides (which list the Lab 5 tasks), not on a lab file.</li></ul></div>
    <h2>6. Likely assessment areas</h2><div class="card"><ul>
      <li>${tag('i')} <b>Bit operations on a register</b> (set / clear / toggle / test, field extraction): appears in Lab 3, Lab 6, Lab 7 and Quiz 6 and 7.</li>
      <li>${tag('i')} <b>Functions and pointers</b>: pass by value vs address, writing a small function, an output parameter. The most recent lectures, and both readable quizzes (6 and 7) are entirely about them.</li>
      <li>${tag('i')} <b>Loops with an exact bound</b>: off-by-one, stray semicolon, countdown, search-and-break, nested loops.</li>
      <li>${tag('i')} <b>Integer vs real division and type size</b> in calculations (ADC to millivolts, 9/5).</li>
      <li>${tag('s')} A "fix this program" question with deliberately planted bugs, and a "write the function; main is given" question. Both formats appear in every lab, so they are plausible for a live coding exam, but no exam paper was available to confirm.</li>
      <li>${tag('s')} Whether the objective paper keeps the 6 + 5 + 1 structure of the quizzes is unknown.</li></ul></div>
    <h2>7. Coding question collection (generated for practice)</h2><div class="card"><p>${cl.length} questions: ${lv(1)} Foundation, ${lv(2)} Intermediate, ${lv(3)} Examination challenge. Each has public sample tests, hidden tests, a reference solution compiled and checked against an independent calculation, and a written review. None of them is an original VClass question; each lists the lab pattern it follows.</p></div>
    <h2>8. Limits of this analysis</h2><div class="card"><ul>
      <li>VClass quizzes 1-5 could not be read ("Review not permitted"); Quiz 3 not attempted. Lab instruction handouts are not downloadable as files; only your own submitted <code>.c</code> files (with your solutions and some original comments) and the lab task lists on the lecture slides were available. The original buggy lab files were therefore <b>reconstructed</b> in L1-03 and L2-08 and are labelled as such.</li>
      <li>The PDF bank has a few answer keys that depend on a 32-bit compiler, undefined behaviour or old compilers. 90 code questions were compiled and agreed with the key; items that could not be confirmed carry a visible note.</li></ul></div>`;
  }
  return { render };
})();
