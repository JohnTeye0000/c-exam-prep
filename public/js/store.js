'use strict';
// All progress lives in the browser's localStorage (nothing leaves this computer).
const Store = (() => {
  const KEY = 'csim.v1', ACTIVE = 'csim.active.';
  const blank = () => ({ attempts: [], coding: [], sessions: [] });
  let d = (() => { try { return Object.assign(blank(), JSON.parse(localStorage.getItem(KEY) || '{}')); } catch (e) { return blank(); } })();
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(d)); } catch (e) { U.toast('Could not save progress (storage full?)'); } };
  return {
    data: () => d,
    // objective attempt: {t, qid, topic, diff, source, kind('code'|'theory'), correct(bool|null), ms, mode}
    addAttempt(a) { d.attempts.push(Object.assign({ t: Date.now() }, a)); save(); },
    addCoding(c) { d.coding.push(Object.assign({ t: Date.now() }, c)); save(); },
    addSession(s) { d.sessions.push(Object.assign({ t: Date.now() }, s)); if (d.sessions.length > 60) d.sessions.shift(); save(); },
    reset() { d = blank(); save(); Object.keys(localStorage).filter((k) => k.startsWith(ACTIVE)).forEach((k) => localStorage.removeItem(k)); },
    exportJSON() { return JSON.stringify(d); },
    importJSON(txt) { const o = JSON.parse(txt); d = Object.assign(blank(), o); save(); },
    // resumable in-progress sessions (survive a page refresh)
    saveActive(name, s) { try { localStorage.setItem(ACTIVE + name, JSON.stringify(s)); } catch (e) {} },
    loadActive(name) { try { return JSON.parse(localStorage.getItem(ACTIVE + name) || 'null'); } catch (e) { return null; } },
    clearActive(name) { localStorage.removeItem(ACTIVE + name); },
  };
})();
