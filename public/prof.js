// The device report. Loaded only when the address has the word prof in it (#prof): without it nothing of this is fetched or run.
// Play as usual; between shots and on the opening screen a small round "fps" button at the left edge opens the report, one tap copies it.
// While playing it only adds numbers into arrays made beforehand. The few hooks: shell.js (look, note), build.py (rec: round each frame of the game; rink: the game's own state).
{
  const D = window.DANGLE ?? {}, // (shell.js picks these up: it makes DANGLE itself)
    now = () => performance.now(),
    PH = ['home', 'pickup', 'rush', 'shot', 'save or goal', 'between shots'],
    ERA = ['modern', 'vintage'],
    N = PH.length * 2,
    F = 14, // numbers kept per screen: frames, ms, late, very late, longest, script ms, longest script, draw calls, triangles, chip probes, answered by the next frame, second, later, drawn-in-half-rate skips
    A = new Float64Array(N * F),
    BINS = [10, 14, 19, 28, 40, 60, 100],
    H = new Uint32Array(BINS.length + 1),
    // the slowest frames: gap, when, screen, script of this frame, script of the one before, that many events had happened, sharpness
    W = 10,
    slow = new Float64Array(W * 7),
    // what happened, in order (a ring): when, and a word
    M = 400,
    eT = new Float64Array(M),
    eS = new Array(M).fill(''),
    lines = [],
    hosts = [],
    marks = [],
    // the first 3 s of the opening screen, by half second: frames, late ones, longest gap
    OP = new Float64Array(18),
    // the frames just after a thumb lands (within 150 ms): thumbs, thumbs with a late frame after them, sum of each one's longest gap, the longest of all; overall and in a rush
    TH = new Float64Array(8),
    // what of a thumb's landing is the page's own: thumbs timed, the page's listeners (sum, worst), how long after the phone felt the touch the page was told (sum, worst), the game's script in the frames after (sum of each thumb's worst, worst)
    TD = new Float64Array(7),
    // frames of 19 to 29 ms, by quarter millisecond: a judge that counts frames "over 22 ms" needs to know on which side of 22 a 90 Hz screen's two-beat frames fall
    FINE = new Uint32Array(40),
    // how finely the frame clock reads: frames whose time was a whole millisecond, a whole tenth, all
    CG = new Uint32Array(3);
  let en = 0,
    lastT = 0,
    lastScript = 0,
    skip = 3,
    open = false,
    worst = 0, // the least of the ten
    n = 0,
    probe = null,
    pt = 0,
    pf = 0,
    pi = 0,
    probeOff = 0,
    probeMax = 0,
    recMs = 0,
    tapT = -1e9, // when the last thumb came down
    tapMax = 0, // the longest gap since
    tapRush = 0,
    tapLate = 0,
    tapScr = 0, // the game's longest script in the frames since
    tapIn = 0; // when the page's listeners began on the thumb now landing
  // one thumb's landing is over: its longest frame goes into the sums
  const thumb = () => {
    if (tapT < 0) return;
    for (const o of tapRush ? [0, 4] : [0]) {
      TH[o]++;
      TH[o + 1] += tapLate;
      TH[o + 2] += tapMax;
      if (tapMax > TH[o + 3]) TH[o + 3] = tapMax;
    }
    TD[5] += tapScr;
    if (tapScr > TD[6]) TD[6] = tapScr;
    tapT = -1e9;
  };
  const event = (s) => {
    const t = now();
    if (en && eS[(en - 1) % M] == s && t - eT[(en - 1) % M] < 80) return; // (six glints are one event)
    eT[en % M] = t;
    eS[en % M] = s;
    en++;
  };
  const note = (s) => marks.push([now(), s]);
  const flicks = [],
    flick = (t) => (flicks.length > 90 && flicks.shift(), flicks.push((now() / 1000).toFixed(2) + ' ' + t));

  // ---- what the graphics side holds: counted where it is handed over (nearly all of it while loading)
  const G2 = window.WebGL2RenderingContext?.prototype,
    CX = new Map(),
    cx = (g) => CX.get(g) ?? (CX.set(g, { tex: new Map(), buf: new Map(), rb: new Map(), b: new Map(), r: null, up: 0, upMs: 0, upMax: 0 }), CX.get(g)),
    BPP = { 6408: 4, 32856: 4, 35907: 4, 35905: 4, 6407: 4, 33321: 1, 6403: 1, 33190: 4, 33191: 4, 33189: 2, 35056: 4, 36012: 4, 34842: 8, 34836: 16 },
    hook = (k, after) => {
      const o = G2?.[k];
      if (o) G2[k] = function (...a) {
          const t = now(),
            r = o.apply(this, a);
          after(this, a, now() - t);
          return r;
        };
    },
    bound = (g, t) => g.getParameter(t == 3553 ? 32873 : t == 35866 ? 35869 : t == 32879 ? 32874 : 34068);
  hook('texStorage2D', (g, [t, l, f, w, h]) => {
    let b = 0;
    for (let i = 0; i < l; i++) b += Math.max(1, w >> i) * Math.max(1, h >> i);
    cx(g).tex.set(bound(g, t), [w, h, l, b * (BPP[f] ?? 4) * (t == 34067 ? 6 : 1)]);
  });
  const upload = (g, ms) => {
    const c = cx(g);
    c.up++;
    c.upMs += ms;
    c.upMax = Math.max(c.upMax, ms);
    if (ms > 8) event(`hand-over to the chip ${ms.toFixed(0)} ms`);
  };
  hook('texImage2D', (g, a, ms) => {
    if (a.length > 7 && !a[1]) cx(g).tex.set(bound(g, a[0]), [a[3], a[4], 1, a[3] * a[4] * (BPP[a[2]] ?? 4)]);
    upload(g, ms);
  });
  hook('texSubImage2D', (g, a, ms) => upload(g, ms));
  hook('deleteTexture', (g, [t]) => cx(g).tex.delete(t));
  hook('bindBuffer', (g, [t, b]) => cx(g).b.set(t, b));
  hook('bufferData', (g, [t, d]) => cx(g).buf.set(cx(g).b.get(t), typeof d == 'number' ? d : d?.byteLength || 0));
  hook('deleteBuffer', (g, [b]) => cx(g).buf.delete(b));
  hook('bindRenderbuffer', (g, [, b]) => (cx(g).r = b));
  hook('renderbufferStorage', (g, [, f, w, h]) => cx(g).rb.set(cx(g).r, w * h * (BPP[f] ?? 4)));
  hook('renderbufferStorageMultisample', (g, [, s, f, w, h]) => cx(g).rb.set(cx(g).r, w * h * (BPP[f] ?? 4) * Math.max(1, s)));
  hook('deleteRenderbuffer', (g, [b]) => cx(g).rb.delete(b));
  const CV = [], // our own painted pictures, to see what of them is still kept
    gc = HTMLCanvasElement.prototype.getContext;
  HTMLCanvasElement.prototype.getContext = function (k, ...a) {
    if (k == '2d' && !CV.includes(this)) CV.push(this);
    return gc.call(this, k, ...a);
  };

  // ---- what happens on the page
  const an = Element.prototype.animate;
  if (an) Element.prototype.animate = function (...a) {
      event('moves: ' + (this.id || this.getAttribute('class') || this.parentElement?.id + ' ' + this.tagName).slice(0, 24));
      return an.apply(this, a);
    };
  const was = new WeakMap();
  new MutationObserver((L) => {
    for (const { target: e, attributeName: k } of L) {
      if (!e.closest('.look')) continue;
      if (k == 'data-on') {
        event(('on' in e.dataset ? 'shows ' : 'puts away ') + e.dataset.era);
        continue;
      }
      if (!/^(ui|call|score|edge)$/.test(e.id) && !e.classList.contains('look')) continue;
      const c = e.getAttribute('class') || '';
      if (was.get(e) == c) continue;
      was.set(e, c);
      if (e.id) event(e.id + ': ' + (c || 'plain'));
      else {
        event('screen ' + c.replace('look', '').trim());
        if ('on' in e.dataset) dot.hidden = /play/.test(c);
      }
    }
  }).observe(document, { subtree: true, attributes: true, attributeFilter: ['class', 'data-on'] });
  document.addEventListener('visibilitychange', () => {
    event(document.hidden ? 'page hidden' : 'page back');
    skip = 3;
  });
  for (const k of ['pointerdown', 'pointerup']) addEventListener(k, (e) => {
      event(k == 'pointerdown' ? 'thumb down' : 'thumb up');
      if (k == 'pointerdown') {
        thumb();
        tapT = tapIn = now();
        tapMax = tapLate = tapRush = tapScr = 0;
        const d = tapT - e.timeStamp; // (both on the page's own clock)
        TD[0]++;
        if (d >= 0 && d < 2000) {
          TD[3] += d;
          if (d > TD[4]) TD[4] = d;
        }
      }
    }, true);
  // ... and the last listener of all on the same thumb: everything the page does when a thumb lands lies between the two (the shell's, the sound's, the game's own)
  addEventListener('pointerdown', () => {
    if (!tapIn) return;
    const d = now() - tapIn;
    tapIn = 0;
    TD[1] += d;
    if (d > TD[2]) TD[2] = d;
  });
  addEventListener('resize', () => event('resize'));

  // ---- the game's judgement of the phone, each change with its reason
  const judge = (x) => {
    const { Q } = x,
      o = x.o;
    let s = '';
    if (Q.dpr != o.d) s += `sharpness ${o.d} -> ${Q.dpr} (${Q.dpr > o.d && performance.now() - (Q.up?.at || -1e9) < 500 ? 'a step back up: smooth for a while' : Q.dpr > o.d ? 'given back: less of it changed nothing, the phone itself holds this pace' : Q.cut ? `frames took ${Q.was.toFixed(1)} ms on average over half a second, ${Q.slow} of 30 over 22 ms` : 'taken over from the other rink'}) `;
    if (Q.refl != o.r) s += 'reflections given up (still slow at the lowest sharpness) ';
    if (Q.half != o.h) s += `settles for every other beat of a ${(1000 / Q.half).toFixed(0)} Hz screen (over a quarter of the frames late, two seconds running) `;
    if (Q.q && Math.abs(Q.q - o.q) > 0.4) s += `screen beat ${(1000 / Q.q).toFixed(1)} a second `;
    if (s) {
      lines.push([now(), x.era, s]);
      event(s.split(' (')[0]);
    }
    o.d = Q.dpr;
    o.r = Q.refl;
    o.h = Q.half;
    if (Q.q) o.q = Q.q;
  };
  // a frame of the game: f is its loop, t the clock it is given
  const rec = (h, f, t) => {
    const x = h.x;
    if (!x || open) {
      if (open) skip = 3;
      return f(t);
    }
    const { S, Q, R } = x,
      I = R.info,
      a = now();
    if (probe && probe.h == x) {
      const u = now(),
        done = x.g.getSyncParameter(probe.s, 37140) == 37145;
      probeMax = Math.max(probeMax, now() - u);
      if (now() - u > 2 && ++probeOff > 2) (x.g.deleteSync(probe.s), (probe = null));
      else if (done) {
        A[pi + (pf < 1 ? 10 : pf < 2 ? 11 : 12)]++;
        x.g.deleteSync(probe.s);
        probe = null;
      } else pf++;
    } else if (probe && t - pt > 3000) probe = null;
    I.autoReset = false;
    I.reset();
    const b = now();
    f(t);
    const c = now();
    if (!I.render.calls) return; // it left this beat out (half rate), or stands still
    const p = !S.user ? 0 : S.wait ? 5 : S.pre > 0 ? 1 : S.phase == 'skate' ? 2 : S.phase == 'shot' ? 3 : 4,
      i = (p + (x.era == 'vintage' ? PH.length : 0)) * F,
      gap = t - lastT,
      ms = c - b;
    lastT = t;
    if (skip > 0) skip--;
    else if (gap > 0) {
      const beat = Q.q || 16.67;
      A[i]++;
      A[i + 1] += gap;
      if (gap > 1.5 * beat) A[i + 2]++;
      if (gap > 2.5 * beat) A[i + 3]++;
      if (gap > A[i + 4]) A[i + 4] = gap;
      A[i + 5] += ms;
      if (ms > A[i + 6]) A[i + 6] = ms;
      A[i + 7] += I.render.calls;
      A[i + 8] += I.render.triangles;
      let k = 0;
      while (k < BINS.length && gap > BINS[k]) k++;
      H[k]++;
      if (gap >= 19 && gap < 29) FINE[Math.floor((gap - 19) * 4)]++;
      CG[2]++;
      if (t == Math.round(t)) CG[0]++;
      if (Math.abs(t * 10 - Math.round(t * 10)) < 1e-6) CG[1]++;
      if (tapT > 0) {
        if (a - tapT < 150 + gap) {
          if (a > tapT) {
            if (ms > tapScr) tapScr = ms;
            if (gap > tapMax) tapMax = gap;
            if (gap > 1.5 * beat) tapLate = 1;
            if (p == 2 || p == 1) tapRush = 1;
          }
        } else thumb();
      }
      const o1 = window.DANGLE?.at1;
      if (o1 && a - o1 < 3000 && a > o1) {
        const j = Math.floor((a - o1) / 500) * 3;
        OP[j]++;
        if (gap > 1.5 * beat) OP[j + 1]++;
        if (gap > OP[j + 2]) OP[j + 2] = gap;
      }
      if (gap > worst && gap > 1.4 * beat) {
        let m = 0;
        for (let j = 1; j < W; j++) if (slow[j * 7] < slow[m * 7]) m = j;
        m *= 7;
        slow[m] = gap;
        slow[m + 1] = a;
        slow[m + 2] = i / F;
        slow[m + 3] = ms;
        slow[m + 4] = lastScript;
        slow[m + 5] = en;
        slow[m + 6] = Q.dpr;
        worst = 1e9;
        for (let j = 0; j < W; j++) worst = Math.min(worst, slow[j * 7]);
      }
      // once a second: a flag in the queue of the graphics chip, looked at when the next frames begin (never waited for)
      if (++n % 60 == 0 && !probe && probeOff < 3 && x.g.fenceSync) {
        probe = { h: x, s: x.g.fenceSync(37143, 0) };
        pt = t;
        pf = 0;
        pi = i;
        A[i + 9]++;
      }
    }
    lastScript = ms;
    const o = x.o;
    if (Q.dpr != o.d || Q.refl != o.r || Q.half != o.h || (Q.q && Math.abs(Q.q - o.q) > 0.4)) judge(x);
    recMs += now() - c + (b - a);
  };
  const look = (h) => {
    hosts.push(h);
    const br = h.breathe,
      st = h.start,
      B = (h.steps = []);
    let last = 0;
    h.breathe = async () => {
      const t = now();
      if (!last) note(h.era + ': files in, building starts');
      else if (t - last > 25) B.push([Math.round(t - last), Math.round(t), h.warmed ? 'the run-through out of sight' : +(new Error().stack.match(/game\.js[^:\n]*:(\d+)/g)?.[0].match(/(\d+)$/)?.[1] || 0)]);
      if (h.warm && !h.warmed) {
        h.warmed = true;
        note(h.era + ': all built, runs through a save and a goal out of sight');
      }
      await br();
      last = now();
    };
    h.start = () => {
      if (!h.asked) note(h.era + ': build asked for' + (h.rush ? ' (flat out)' : ' (behind the scenes)'));
      h.asked = true;
      const d = st();
      d.then(() => h.ok || ((h.ok = true), note(h.era + ': ready')), () => note(h.era + ': FAILED'));
      return d;
    };
  };
  const rink = (h, x) => {
    x.g = x.R.getContext();
    x.era = h.era;
    x.o = { d: x.Q.dpr, r: x.Q.refl, h: x.Q.half, q: x.Q.q };
    h.x = x;
    lines.push([now(), h.era, `starts at sharpness ${x.Q.dpr}`]);
  };

  // ---- the report
  const mb = (b) => (b / 1048576).toFixed(1),
    s1 = (t) => (t / 1000).toFixed(2) + ' s',
    sum = (m) => [...m.values()].reduce((a, b) => a + (b.length ? b[3] : b), 0);
  const names = {}; // line of game.js -> the heading above it
  const heads = async () => {
    for (const e of ERA) if (!names[e]) {
        try {
          names[e] = (await (await fetch(e + '/game.js')).text()).split('\n').map((l) => l.match(/^\s*\/\/ -{4,}\s*(.*?)\s*-*$/)?.[1]);
        } catch {}
      }
  };
  const report = () => {
    const O = [],
      p = (...a) => O.push(a.join('')),
      up = now();
    p('DANGLE DEVICE REPORT ', new Date().toISOString().slice(0, 16), '  address ending: ', location.hash || location.search || '-');
    p(navigator.userAgent);
    let gpu = '?';
    const g0 = hosts.find((h) => h.x)?.x.g;
    try {
      const e = g0.getExtension('WEBGL_debug_renderer_info');
      gpu = g0.getParameter(e ? 37446 : 7937);
    } catch {}
    p(`screen ${screen.width}x${screen.height}, page ${innerWidth}x${innerHeight}, pixel ratio ${devicePixelRatio}, cores ${navigator.hardwareConcurrency ?? '?'}, memory ${navigator.deviceMemory ?? '?'} GB, chip ${gpu}, touch ${navigator.maxTouchPoints}`);
    p(`in a frame ${window != window.top ? 'yes' : 'no'}, reduced motion ${matchMedia('(prefers-reduced-motion:reduce)').matches ? 'yes' : 'no'}, compressed pictures ${g0 ? ['astc', 'etc', 's3tc', 'pvrtc'].filter((k) => g0.getSupportedExtensions()?.some((e) => e.includes('compressed_texture_' + k))).join(' ') || 'none' : '?'}, open for ${s1(up)}`);
    {
      const F = window.DANGLEFAST || {},
        w = window.DANGLESLOW,
        y = (v) => (v ? 'yes' : 'no');
      let gone = 0;
      try {
        gone = JSON.parse(localStorage.getItem('dangle-lost') || '[]').length;
      } catch {}
      p(`switched on: soft shadow ${y(F.shadow)}, smooth ice lines ${y(F.lines)}, gentle ${y(window.DANGLEGENTLE)}, safe ${y(window.DANGLESAFE)}, slow step ${w ? w.l : '?'} of 4, rinks ready ${window.DANGLE?.two?.() ?? '?'}, 3D lost lately ${gone}`);
    }
    p('');
    p('FRAMES BY SCREEN (late = over 1.5 beats of the screen; script = the game\'s own work; calls and triangles are all passes together)');
    let tot = 0,
      late = 0;
    for (let i = 0; i < N; i++) {
      const a = A.subarray(i * F, i * F + F),
        c = a[0];
      if (!c) continue;
      tot += c;
      late += a[2];
      p(`${ERA[+(i >= PH.length)]} ${PH[i % PH.length]}: ${((c / a[1]) * 1000).toFixed(1)} fps, ${c} frames, late ${((a[2] / c) * 100).toFixed(1)}%, over 2.5 beats ${a[3]}, longest ${a[4].toFixed(0)} ms | script ${(a[5] / c).toFixed(1)} ms, longest ${a[6].toFixed(0)} | ${Math.round(a[7] / c)} calls, ${Math.round(a[8] / c / 1000)}k triangles` + (a[9] ? ` | chip done by the next frame ${a[10]}, the 2nd ${a[11]}, later ${a[12]} (of ${a[9]})` : ''));
    }
    p(`all: ${tot} frames, late ${((late / Math.max(1, tot)) * 100).toFixed(1)}%`);
    p('gaps in ms: ' + [...H].map((v, i) => `${i ? BINS[i - 1] : 0}-${BINS[i] ?? '...'}: ${v}`).join('  '));
    if (FINE.some((v) => v)) p('frames of 19 to 29 ms, by quarter ms (from: frames): ' + [...FINE].map((v, i) => (v ? `${(19 + i / 4).toFixed(2)}: ${v}` : '')).filter(Boolean).join('  ') + `; the frame clock reads to ${CG[0] > CG[2] * 0.98 ? 'whole milliseconds' : CG[1] > CG[2] * 0.98 ? 'tenths of a millisecond' : 'finer than a tenth of a millisecond'}`);
    p(`the recorder itself: ${(recMs / Math.max(1, tot)).toFixed(3)} ms a frame; dearest look at the chip's flag ${probeMax.toFixed(1)} ms${probeOff > 2 ? ' (switched itself off: too dear here)' : ''}`);
    p('');
    p('THE OPENING SCREEN\'S FIRST 3 SECONDS, by half second (frames, late, longest gap in ms): ' + [0, 1, 2, 3, 4, 5].map((j) => `${OP[j * 3]}/${OP[j * 3 + 1]}/${OP[j * 3 + 2].toFixed(0)}`).join('  '));
    thumb();
    p('WHEN A THUMB LANDS (the 150 ms after it): ' + [['all', 0], ['in a rush', 4]].map(([n, o]) => `${n}: ${TH[o]} thumbs, a late frame after ${TH[o + 1]} of them, longest gap on average ${(TH[o + 2] / Math.max(1, TH[o])).toFixed(1)} ms, at worst ${TH[o + 3].toFixed(0)} ms`).join('; '));
    if (TD[0]) p(`  the page's own share of that: its listeners ran ${(TD[1] / TD[0]).toFixed(2)} ms a thumb (at worst ${TD[2].toFixed(1)}); the page was told ${(TD[3] / TD[0]).toFixed(1)} ms after the phone felt the touch (at worst ${TD[4].toFixed(0)}); the game's longest script in those frames ${(TD[5] / Math.max(1, TH[0])).toFixed(1)} ms on average (at worst ${TD[6].toFixed(0)})`);
    p('');
    p('SLOWEST FRAMES (gap | when | screen | script of the frame before and of this one | sharpness | what happened in the 0.6 s before)');
    [...Array(W).keys()]
      .map((j) => slow.subarray(j * 7, j * 7 + 7))
      .filter((s) => s[0])
      .sort((a, b) => b[0] - a[0])
      .forEach((s) => {
        const L = [];
        for (let k = Math.max(0, en - M, s[5] - 8); k < s[5]; k++) if (s[1] - eT[k % M] < 600) L.push(`${eS[k % M]} ${(s[1] - eT[k % M]).toFixed(0)}`);
        p(`${s[0].toFixed(0)} ms | ${s1(s[1])} | ${ERA[+(s[2] >= PH.length)]} ${PH[s[2] % PH.length]} | ${s[4].toFixed(1)}, ${s[3].toFixed(1)} ms | ${s[6]} | ${L.join(', ') || 'nothing'}`);
      });
    p('');
    p('HOW THE GAME JUDGED THE PHONE');
    for (const [t, e, s] of lines) p(`${s1(t)} ${e}: ${s}`);
    const sl = window.DANGLESLOW;
    if (sl) p(`savings for a slow device: step ${sl.l} of 4${sl.x ? ` (of no use here: ${[2, 3, 4].filter((k) => (sl.x >> k) & 1).join(', ')})` : ''}${sl.b ? ' (the last one on trial)' : ''}, edges ${sl.edge ? 'plain' : 'smooth'}, shapes ${sl.light ? 'light' : 'full'}; this round ${sl.late} late of ${sl.n}; smooth rounds running ${sl.good} of the ${sl.w} for a step back, slow ones ${sl.bad}`);
    for (const h of hosts) if (h.x) p(`now ${h.era}: sharpness ${h.x.Q.dpr}, reflections ${h.x.Q.refl ? 'on' : 'off'}, beat ${h.x.Q.q ? (1000 / h.x.Q.q).toFixed(1) + ' a second' : 'not measured'}${h.x.Q.half ? ', every other beat' : ''}${h.x.Q.held ? ', pace held by the phone' : ''}`);
    try {
      p('kept from today: ' + (localStorage.getItem('dangle-q3') || 'nothing') + '; both rinks at once: ' + (localStorage.getItem('dangle-two') || 'no trouble'));
    } catch {}
    try {
      const z = window.DANGLESND?.state?.(),
        a = window.DANGLE?.audio;
      p('SOUND: ' + (z ? `rink sounds ${z.running ? 'running' : 'NOT running'}, phone's sound ${z.state}, woke at ${z.unlocked} ms, noticed late ${z.healed} times, made by ${z.how}, voices ${z.voices}, crowd ${z.crowd || 'none'}, rink ${z.live || 'none'}` : 'rink sounds not loaded') + `; switch ${window.DANGLE?.soundOff ? 'off' : 'on'}; clock ${a ? a.currentTime.toFixed(1) : '?'} s`);
    } catch {}
    p('');
    p('FLICKS OF THE THUMB (the last ' + flicks.length + ' notes; a fake is a fast flick up that then stops under the thumb)');
    for (const f of flicks) p(f);
    p('');
    p('MEMORY ON THE GRAPHICS SIDE');
    for (const [g, c] of CX) {
      const cv = g.canvas,
        era = cv.closest?.('.look')?.dataset.era ?? '?',
        px = cv.width * cv.height;
      p(`${era}: pictures ${mb(sum(c.tex))} MB in ${c.tex.size}, points ${mb(sum(c.buf))} MB, other buffers ${mb(sum(c.rb))} MB, screen ${cv.width}x${cv.height} about ${mb(px * 40)} MB; ${c.up} hand-overs took ${c.upMs.toFixed(0)} ms, dearest ${c.upMax.toFixed(0)}`);
      p('  ' + [...c.tex.values()].sort((a, b) => b[3] - a[3]).slice(0, 12).map((x) => `${x[0]}x${x[1]}${x[2] > 1 ? '+' : ''} ${mb(x[3])}`).join(', '));
    }
    p(`painted pictures still kept beside them: ${mb(CV.reduce((a, c) => a + c.width * c.height * 4, 0))} MB in ${CV.filter((c) => c.width * c.height > 1).length} of ${CV.length}`);
    if (performance.memory) p(`script memory ${mb(performance.memory.usedJSHeapSize)} MB`);
    p('');
    p('LOADING');
    for (const e of performance.getEntriesByType('resource')) if (/\.js|still/.test(e.name)) p(`${s1(e.startTime)} to ${s1(e.responseEnd)}  ${e.name.split('?')[0].split('/').slice(-2).join('/')}${e.decodedBodySize ? ' ' + (e.decodedBodySize / 1024).toFixed(0) + ' KB' : ''}`);
    const at = window.DANGLE;
    for (const [t, s] of [...marks, [at.at1, 'opening screen shown, first frame of the live rink (the loader waited ' + (window.DANGLE?.warm ?? '?') + ' ms for an even pace; this screen remembered as ' + (localStorage.getItem('dangle-beat') || 'unknown') + ')']].sort((a, b) => a[0] - b[0])) p(`${s1(t)}  ${s}`);
    for (const h of hosts) {
      p(`${h.era}, longest stretches of building (ms, up to where):`);
      p('  ' + [...h.steps].sort((a, b) => b[0] - a[0]).slice(0, 12).map(([ms, t, l]) => {
            let k = l;
            const L = names[h.era];
            while (typeof k == 'number' && L && k > 0 && !L[k - 1]) k--;
            return `${ms} ${typeof l == 'number' ? (L?.[k - 1] ? L[k - 1].slice(0, 40) + ' ' : '') + 'line ' + l : l}`;
          }).join('; '));
    }
    p('');
    p('LAST EVENTS');
    const L = [];
    for (let k = Math.max(0, en - 60); k < en; k++) L.push(`${(eT[k % M] / 1000).toFixed(2)} ${eS[k % M]}`);
    p(L.join(' | '));
    return O.join('\n');
  };

  const css = 'position:fixed;z-index:20;font:600 13px DG,system-ui,sans-serif;color:#fff;background:#14202bcc;border:1px solid #fff6;touch-action:manipulation;',
    dot = document.createElement('button');
  dot.type = 'button';
  dot.textContent = 'fps';
  dot.setAttribute('aria-label', 'Open the device report');
  dot.style.cssText = css + 'left:5px;top:46%;width:40px;height:40px;padding:0;border-radius:50%';
  dot.onclick = async () => {
    if (open) return;
    open = true;
    await Promise.race([heads(), new Promise((r) => setTimeout(r, 1500))]);
    const box = document.createElement('div'),
      ta = document.createElement('textarea'),
      row = document.createElement('div'),
      copy = document.createElement('button'),
      shut = document.createElement('button');
    box.id = 'prof';
    box.style.cssText = css + 'inset:0;z-index:30;background:#0c1118f5;border:0;display:flex;flex-direction:column;gap:10px;padding:calc(12px + env(safe-area-inset-top)) 12px calc(12px + env(safe-area-inset-bottom));touch-action:auto';
    ta.value = (await window.DANGLEPROF?.why?.().catch((e) => 'the why part failed: ' + e + '\n\n') ?? '') + report();
    ta.readOnly = true;
    ta.style.cssText = 'flex:1;min-height:0;width:100%;box-sizing:border-box;background:#14202b;color:#dfe8ef;border:1px solid #fff4;border-radius:8px;padding:8px;font:11px/1.4 ui-monospace,Menlo,monospace;-webkit-user-select:text;user-select:text;touch-action:pan-y;-webkit-touch-callout:default';
    row.style.cssText = 'display:flex;gap:10px';
    for (const b of [copy, shut]) b.type = 'button', (b.style.cssText = 'flex:1;min-height:48px;border-radius:12px;border:0;background:#ffb02e;color:#14202b;font:700 16px DG,system-ui,sans-serif');
    copy.textContent = 'Copy the report';
    shut.textContent = 'Back to the game';
    copy.onclick = async () => {
      let ok = false;
      try {
        await navigator.clipboard.writeText(ta.value);
        ok = true;
      } catch {
        ta.focus();
        ta.select();
        ta.setSelectionRange(0, ta.value.length);
        try {
          ok = document.execCommand('copy');
        } catch {}
      }
      copy.textContent = ok ? 'Copied' : 'All selected: hold the text, tap Copy';
    };
    shut.onclick = () => {
      box.remove();
      open = false;
      skip = 3;
    };
    for (const k of ['touchstart', 'touchmove', 'contextmenu', 'selectstart', 'keydown', 'pointerdown', 'pointerup', 'click']) box.addEventListener(k, (e) => e.stopPropagation()); // the game keeps thumbs from selecting text: not in here
    row.append(copy, shut);
    box.append(ta, row);
    document.body.append(box);
  };
  document.body.append(dot);
  window.DANGLEPROF = { rec, look, rink, note, report, event, flick };
}
