// prof2.js: the "why" half of Dangle's device report. Loaded right after prof.js and only when the address asks for prof, so a normal visit never fetches it.
// It wraps prof.js's own hooks (rec, rink) and adds its text to the report. It reads the game, it never changes it. Everything is guarded: a browser without a feature just gets fewer lines.
{
  const D = window.DANGLEPROF, now = () => performance.now(), MC = new MessageChannel(), errs = [];
  const safe = (f, d) => { try { return f(); } catch (e) { if (errs.length < 5) errs.push(String((e && e.message) || e).slice(0, 90)); return d; } };
  const PH = ['home', 'pickup', 'rush', 'shot', 'save or goal', 'between shots'], PLAY = { pickup: 1, rush: 1, shot: 1, 'save or goal': 1 };
  const f1 = (x) => (Math.round(x * 10) / 10).toFixed(1), pc = (a, n) => (n ? ((100 * a) / n).toFixed(a / n < 0.1 ? 1 : 0) + '%' : '-'), kb = (b) => (b > 1048576 ? (b / 1048576).toFixed(1) + ' MB' : Math.round(b / 1024) + ' KB');

  // ---- what each frame costs outside the game's own script: counted where it happens, emptied every frame
  const E = { up: 0, ups: 0, prog: 0, wait: 0, freed: 0, task: 0, who: '', dom: 0 }; // since the last frame began: bytes sent to the chip, sends, programs linked, ms the page waited on the chip, things freed, ms of work between frames and its longest piece, page changes
  const clear = () => { E.up = E.ups = E.prog = E.wait = E.freed = E.task = E.dom = 0; E.who = ''; };
  const G2 = window.WebGL2RenderingContext && WebGL2RenderingContext.prototype;
  const wrap = (k, f) => { const o = G2 && G2[k]; if (o) G2[k] = function (...a) { const t = now(), r = o.apply(this, a); f(a, now() - t, r); return r; }; };
  const size = (d) => (d == null ? 0 : typeof d == 'number' ? d : d.byteLength != null ? d.byteLength : (d.width || d.videoWidth || 0) * (d.height || d.videoHeight || 0) * 4);
  const sent = (b) => { E.up += b; E.ups++; };
  wrap('bufferData', (a) => sent(size(a[1])));
  wrap('bufferSubData', (a) => sent(a[4] ? a[4] * (a[2].BYTES_PER_ELEMENT || 1) : size(a[2])));
  for (const k of ['texImage2D', 'texSubImage2D', 'compressedTexImage2D', 'compressedTexSubImage2D']) wrap(k, (a) => sent(size(a[a.length - 1]) || size(a[a.length - 2])));
  for (const k of ['deleteTexture', 'deleteBuffer', 'deleteProgram', 'deleteFramebuffer']) wrap(k, () => E.freed++);
  const PR = { n: 0, ms: 0, max: 0, play: [] }; // shader programs: all of them, and those made while playing (each of those can be seen as a stutter)
  wrap('linkProgram', () => { E.prog++; PR.n++; if (last && last.k != 'home' && PR.play.length < 20) PR.play.push(`${(now() / 1000).toFixed(1)} s ${last.k}`); });
  for (const k of ['getProgramParameter', 'getShaderParameter', 'getProgramInfoLog', 'readPixels', 'finish', 'clientWaitSync', 'getError']) wrap(k, (a, ms) => { E.wait += ms; if (k == 'getProgramParameter') { PR.ms += ms; PR.max = Math.max(PR.max, ms); } });

  // ---- work outside the frame: timers, listeners, answers. The name is the function's own, or the start of its text
  const TK = new Map(), nm = (f) => (f && f.name) || String(f).replace(/\s+/g, ' ').slice(0, 48);
  let depth = 0, inFrame = false;
  const timed = (kind, f) => function (...a) {
    if (depth || inFrame) return f.apply(this, a);
    depth++; const t = now();
    try { return f.apply(this, a); } finally {
      depth--; const ms = now() - t;
      if (ms > 0.05) { E.task += ms; if (ms > 1 && ms > (E.wm || 0)) { E.wm = ms; E.who = `${kind} ${nm(f)} ${ms.toFixed(0)} ms`; } }
      if (ms > 4) { const k = kind + ' ' + nm(f), r = TK.get(k) || [0, 0, 0]; r[0] = Math.max(r[0], ms); r[1] += ms; r[2]++; if (TK.size < 200 || TK.has(k)) TK.set(k, r); }
    }
  };
  const sT = window.setTimeout, sI = window.setInterval;
  window.setTimeout = function (f, ...a) { return sT.call(window, typeof f == 'function' ? timed('timer', f) : f, ...a); };
  window.setInterval = function (f, ...a) { return sI.call(window, typeof f == 'function' ? timed('interval', f) : f, ...a); };
  const aL = EventTarget.prototype.addEventListener, rL = EventTarget.prototype.removeEventListener, WL = new WeakMap(), TIMED = /^(pointer|touch|click|mouse|key|resize|visibility|message|load|ended|canplay)/;
  EventTarget.prototype.addEventListener = function (t, f, o) {
    if (typeof f != 'function' || !TIMED.test(t)) return aL.call(this, t, f, o);
    let m = WL.get(f); if (!m) WL.set(f, (m = {})); return aL.call(this, t, m[t] || (m[t] = timed('on ' + t, f)), o);
  };
  EventTarget.prototype.removeEventListener = function (t, f, o) { const m = typeof f == 'function' && WL.get(f); if (m && m[t]) rL.call(this, t, m[t], o); return rL.call(this, t, f, o); };
  safe(() => new MutationObserver((L) => (E.dom += L.length)).observe(document, { subtree: true, childList: true, characterData: true, attributes: true }));

  // ---- Chrome only: its own account of frames over 50 ms, and a sampler that says which function was running (the sampler needs the header Document-Policy: js-profiling on the page)
  const LF = []; let lfOn = false;
  safe(() => { if (PerformanceObserver.supportedEntryTypes.includes('long-animation-frame')) { new PerformanceObserver((l) => { for (const e of l.getEntries()) { LF.push(e); if (LF.length > 300) LF.shift(); } }).observe({ type: 'long-animation-frame', buffered: true }); lfOn = true; } });
  let pr = null, prWhy = '', prErr = 0; const TR = [];
  const sample = () => { if (typeof Profiler != 'function') return void (prWhy = 'not in this browser'); try { pr = new Profiler({ sampleInterval: 10, maxBufferSize: 6000 }); pr.addEventListener('samplebufferfull', () => cut()); prWhy = ''; } catch (e) { pr = null; prWhy = 'off: ' + String(e.message || e).slice(0, 80); } };
  const cut = async () => { const p = pr; if (!p) return; pr = null; try { TR.push(await p.stop()); while (TR.length > 4) TR.shift(); } catch { if (++prErr > 3) return; } sample(); };
  sample();
  const samples = () => { const O = []; for (const T of TR) for (const s of T.samples) { let f = s.stackId != null && T.stacks[s.stackId] && T.frames[T.stacks[s.stackId].frameId]; O.push([s.timestamp, f ? `${f.name || '(anon)'}${f.line != null ? ':' + f.line : ''}${f.resourceId != null ? ' [' + (T.resources[f.resourceId].replace(/[?#].*$/, '').split('/').slice(-2).join('/') || 'page') + ']' : ''}` : null]); } return O; };
  const top = (S, a, b, n) => { const M = new Map(); let c = 0, all = 0; for (const [t, k] of S) if (t >= a && t < b) { all++; if (k) { c++; M.set(k, (M.get(k) || 0) + 1); } } return [c, all, [...M].sort((x, y) => y[1] - x[1]).slice(0, n)]; };

  // ---- the frames themselves
  const CAP = 20000, GAP = {}, QL = {}, SLOW = []; // gaps by screen; by sharpness: frames, late ones, causes, with / without; the slowest frames in full
  const WITH = [['script over half a beat', (p) => p.js > p.beat * 0.5], ['twice the usual amount sent to the chip', (p) => p.up > 2 * upAvg && p.up > 51200], ['the page itself changed (words, marks, classes)', (p) => p.dom > 0], ['a task between frames over 1 ms', (p) => p.task > 1], ['thumb down', (p) => p.thumb], ['a thumb landed in the last 150 ms', (p) => p.fresh], ['the frame before was late too', (p) => p.late]];
  let last = null, draw = 0, scale = 0, skip = 5, thumb = false, landed = -1e9, own = 0, ownN = 0, upAvg = 0, tail = 0, tailT = 0;
  aL.call(window, 'pointerdown', () => { thumb = true; landed = now(); }, true);
  for (const k of ['pointerup', 'pointercancel']) aL.call(window, k, () => (thumb = false), true);
  aL.call(document, 'visibilitychange', () => (skip = 5));
  MC.port1.onmessage = () => { if (tailT) tail = now() - tailT; tailT = 0; }; // posted as a frame's script ends, answered once the browser has done its styles, layout, paint and hand-over
  const phase = (S) => PH[!S.user ? 0 : S.wait ? 5 : S.pre > 0 ? 1 : S.phase == 'skate' ? 2 : S.phase == 'shot' ? 3 : 4];
  const WHY = ['the game\'s own script', 'three.js drawing calls (script)', 'the browser after the frame (styles, layout, paint, hand-over)', 'work between frames', 'nothing of the page: the browser itself started the frame late'];
  const judge = (p, t, wait) => { // p: the frame before, whose cost made this gap
    const dt = t - p.t; if (!(dt > 0 && dt < 2000)) return false;
    const g = GAP[p.k] || (GAP[p.k] = { a: new Float32Array(CAP), n: 0 }); g.a[g.n++ % CAP] = dt;
    const late = dt > p.beat * 1.3;
    p.tail = tail; p.task = E.task; p.who = [p.pre.who, E.who].filter(Boolean).join(', '); p.dom += E.dom;
    const parts = [Math.max(0, p.js - p.draw) + p.pre.js, p.draw + p.pre.draw, p.tail + p.pre.tail, p.task + p.pre.task, p.wait], sum = parts.reduce((a, b) => a + b, 0);
    if (PLAY[p.k]) {
      const T = QL[p.dpr] || (QL[p.dpr] = { n: 0, late: 0, c: {}, v: {}, w: WITH.map(() => [0, 0, 0, 0]) }), v = T.v[p.k] || (T.v[p.k] = [0, 0]);
      T.n++; v[0]++; WITH.forEach((w, j) => { const o = w[1](p) ? 0 : 2; T.w[j][o]++; if (late) T.w[j][o + 1]++; });
      if (late) { T.late++; v[1]++; let k = 'the page was ready in time: the graphics chip, or the browser putting the picture up'; if (sum > p.beat * 0.85) k = WHY[parts.indexOf(Math.max(...parts))]; const c = T.c[k] || (T.c[k] = [0, 0, 0]); c[0]++; c[1] += dt - p.beat; c[2] += sum; }
    }
    if (late && dt > 24 && (SLOW.length < 14 || dt > SLOW[SLOW.length - 1].dt)) { SLOW.push({ ...p, dt, parts, next: Math.max(0, wait), t1: t }); SLOW.sort((a, b) => b.dt - a.dt); if (SLOW.length > 14) SLOW.pop(); }
    return late;
  };
  const rec0 = D.rec, rink0 = D.rink;
  D.rink = (h, x) => { rink0(h, x); const o = x.R.render; x.R.render = function (...a) { const t = now(), r = o.apply(this, a); draw += now() - t; return r; }; };
  D.rec = (h, f, t) => {
    const x = h.x; if (!x || !x.S || document.getElementById('prof')) { skip = 5; last = null; return rec0(h, f, t); }
    const a = now(); let b = 0, js = 0; draw = 0;
    const beatN = x.Q.half ? x.Q.half * 2 : x.Q.q || 16.67, up0 = E.up, ups0 = E.ups, prog0 = E.prog, wait0 = E.wait, fr0 = E.freed;
    inFrame = true;
    try { rec0(h, (u) => { const s = now(); try { f(u); } finally { js = now() - s; } }, t); } finally { inFrame = false; }
    b = now(); if (!x.R.info.render.calls) return; // it left this beat out: not a picture
    let late = false; if (skip > 0) skip--; else if (last) late = safe(() => judge(last, t, a - t), false);
    if (scale && scale != x.Q.dpr) skip = 5; scale = x.Q.dpr;
    // a frame that began late: what ran in the time between its beat and its start? the frame before it, the browser's work after that one, a task; only the rest is the browser's own doing
    const pre = { js: 0, draw: 0, tail: 0, task: 0, who: '' }; let w = Math.max(0, a - t);
    if (w && last) { const over = (p, q) => Math.max(0, Math.min(a, q) - Math.max(t, p)), j = over(last.a, last.b), dr = last.js > 0 ? Math.min(1, last.draw / last.js) : 0; pre.draw = j * dr; pre.js = j - pre.draw; pre.tail = over(last.b, last.b + tail); w = Math.max(0, w - j - pre.tail); pre.task = Math.min(w, E.task); if (pre.task > 1) pre.who = E.who; w -= pre.task; }
    last = { t, a, b, pre, k: phase(x.S), era: h.era, dpr: x.Q.dpr, beat: beatN, wait: w, js, draw, up: E.up - up0, ups: E.ups - ups0, prog: E.prog - prog0, chipWait: E.wait - wait0, freed: E.freed - fr0, tri: x.R.info.render.triangles, calls: x.R.info.render.calls, dom: 0, thumb, fresh: a - landed < 150, late, tail: 0, task: 0, who: '' };
    upAvg = upAvg ? upAvg * 0.98 + last.up * 0.02 : last.up;
    clear(); E.wm = 0; tail = 0; tailT = now(); MC.port2.postMessage(0);
    own += now() - b; ownN++;
  };

  // ---- the text
  const q = (g, p) => { const a = g.a.slice(0, Math.min(g.n, CAP)).sort(); return a[Math.min(a.length - 1, Math.floor(p * a.length))] || 0; };
  const KEEP = 'dangle-prof-last';
  D.why = async () => {
    await safe(cut); const S = safe(samples, []), O = [], p = (...a) => O.push(a.join('')), V = [];
    let ver = window.DANGLEVER || '?'; if (ver == '?' || /_/.test(ver)) ver = await fetch('version.json').then((r) => r.json()).then((v) => v.version, () => '?');
    const names = PH.filter((k) => GAP[k]), now_ = {}; for (const k of names) now_[k] = [GAP[k].n, +q(GAP[k], 0.5).toFixed(1), +q(GAP[k], 0.95).toFixed(1), +q(GAP[k], 0.99).toFixed(1)];
    let L = 0, Nn = 0; const C = {}; for (const d in QL) { L += QL[d].late; Nn += QL[d].n; for (const k in QL[d].c) C[k] = (C[k] || 0) + QL[d].c[k][0]; }
    const main = Object.entries(C).sort((a, b) => b[1] - a[1])[0], big = SLOW.find((s) => PLAY[s.k]);
    p(`IN SHORT (version ${ver})`);
    p(`  playing: ${Nn} frames, ${pc(L, Nn)} late` + (main ? `; most often because: ${main[0]} (${pc(main[1], L)} of the late ones)` : ''));
    if (big) p(`  the longest stall while playing: ${big.dt.toFixed(0)} ms at ${(big.t1 / 1000).toFixed(1)} s, ${big.k}, mostly ${WHY[big.parts.indexOf(Math.max(...big.parts))]}`);
    if (PR.play.length) p(`  WARNING: ${PR.play.length} shader programs were made while playing (each can stutter): ${PR.play.slice(0, 6).join(', ')}`);
    p('');
    p('GAPS BY SCREEN, ms (half of the frames under p50, 95 in 100 under p95)');
    for (const k of names) p(`  ${k.padEnd(14)} ${String(now_[k][0]).padStart(6)} frames  p50 ${now_[k][1].toFixed(1)}  p95 ${now_[k][2].toFixed(1)}  p99 ${now_[k][3].toFixed(1)}`);
    let old = null; try { old = JSON.parse(localStorage.getItem(KEEP)); } catch {}
    if (old && old.g) { p(`  against this phone's report before (version ${old.v}, ${old.d}): ` + names.filter((k) => old.g[k]).map((k) => `${k} p95 ${old.g[k][2]} -> ${now_[k][2]}, p99 ${old.g[k][3]} -> ${now_[k][3]}`).join('; ') + `; late ${old.l} -> ${pc(L, Nn)}`); }
    if (Nn > 300) try { localStorage.setItem(KEEP, JSON.stringify({ v: ver, d: new Date().toISOString().slice(0, 16), g: now_, l: pc(L, Nn) })); } catch {}
    p('');
    p('LATE FRAMES AND WHY (playing only; late = over 1.3 beats; split by sharpness)');
    for (const d of Object.keys(QL).sort((a, b) => b - a)) { const T = QL[d];
      p(`  sharpness ${d}: ${T.late} of ${T.n} late (${pc(T.late, T.n)}) · ` + Object.keys(T.v).map((k) => `${k} ${pc(T.v[k][1], T.v[k][0])} of ${T.v[k][0]}`).join(' · '));
      for (const k of Object.keys(T.c).sort((a, b) => T.c[b][0] - T.c[a][0])) { const c = T.c[k]; p(`    ${String(c[0]).padStart(4)} (${pc(c[0], T.late)}) ${k} · late by ${f1(c[1] / c[0])} ms, the page's own work ${f1(c[2] / c[0])} ms on average`); }
      p('    how often late, with / without: ' + WITH.map((w, j) => { const r = T.w[j]; return `${w[0]} ${pc(r[1], r[0])} of ${r[0]} / ${pc(r[3], r[2])} of ${r[2]}`; }).join(' · ')); }
    p('');
    p('THE SLOWEST FRAMES, TAKEN APART (ms: the game | drawing calls | the browser after | work between frames | started late)');
    for (const s of SLOW) { const [c, n, F] = top(S, s.t - 1, s.t1 + s.next, 4);
      p(`  ${s.dt.toFixed(0).padStart(4)} ms @${(s.t1 / 1000).toFixed(1)} s ${s.era} ${s.k} @${s.dpr}: ${s.parts.map((v) => v.toFixed(0)).join(' | ')}${s.up ? ` · sent ${kb(s.up)} in ${s.ups}` : ''}${s.prog ? ` · ${s.prog} programs made` : ''}${s.chipWait > 1 ? ` · waited on the chip ${s.chipWait.toFixed(0)} ms` : ''}${s.freed ? ` · freed ${s.freed}` : ''}${s.dom ? ` · page changes ${s.dom}` : ''}${s.who ? ` · ${s.who}` : ''} · ${s.calls} calls, ${Math.round(s.tri / 1000)}k`);
      if (F.length) p(`         running: ${F.map((v) => v.join(' ')).join(', ')} · ${c} of ${n} samples in script`); }
    p('');
    if (lfOn) { const from = window.DANGLE && DANGLE.at1 || 0, A = LF.filter((e) => e.startTime > from).sort((a, b) => b.duration - a.duration);
      p(`FRAMES OVER 50 MS BY THE BROWSER'S OWN ACCOUNT (${A.length} since the opening screen, ${LF.length - A.length} while loading)`);
      for (const e of A.slice(0, 12)) { const end = e.startTime + e.duration, r = e.renderStart || end, y = e.styleAndLayoutStart || end; p(`  ${e.duration.toFixed(0)} ms @${(e.startTime / 1000).toFixed(1)} s: before the frame ${(r - e.startTime).toFixed(0)}, the frame ${(y - r).toFixed(0)}, styles and layout after ${(end - y).toFixed(0)} · ` + ([...e.scripts].sort((a, b) => b.duration - a.duration).slice(0, 3).map((s) => `${s.duration.toFixed(0)} ms${s.forcedStyleAndLayoutDuration > 1 ? ` (${s.forcedStyleAndLayoutDuration.toFixed(0)} of it a layout it forced)` : ''} ${s.invoker} ${s.sourceFunctionName || ''} ${(s.sourceURL || '').split('/').pop()}`).join(' · ') || 'no script named')); }
    } else p('FRAMES OVER 50 MS BY THE BROWSER\'S OWN ACCOUNT: not in this browser (Chrome only)');
    p('');
    const [c, n, F] = top(S, 0, 1e12, 14); p(prWhy && !n ? `WHICH FUNCTIONS RAN: ${prWhy}` : `WHICH FUNCTIONS RAN (${n} samples 10 ms apart, ${c} in script): ` + F.map((v) => v.join(' ')).join(', '));
    p('WORK BETWEEN FRAMES OVER 4 MS (worst ms / total / times): ' + ([...TK].sort((a, b) => b[1][0] - a[1][0]).slice(0, 12).map(([k, r]) => `${k} ${r[0].toFixed(0)}/${r[1].toFixed(0)}/${r[2]}`).join(' · ') || 'none'));
    p(`SENT TO THE CHIP: usually ${kb(upAvg)} a frame (lately)`);
    p(`SHADER PROGRAMS: ${PR.n} made, the page waited ${PR.ms.toFixed(0)} ms for them, dearest ${PR.max.toFixed(0)}; made while playing: ${PR.play.length}`);
    p(`this part's own cost: ${(own / Math.max(1, ownN)).toFixed(3)} ms a frame${errs.length ? '; its own errors: ' + errs.join(' | ') : ''}`);
    p(''); return O.join('\n');
  };
}
