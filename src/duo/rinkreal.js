// The rink's real sounds: the owner's recorded clips (crowd, shot, post, pads, glove, boards, stick, stop, strides, a fan yelling), cut by /home/claude/sfx/build.py,
// take the place of the sounds sound.js makes up, under the same names, at the same levels and moments. Only with a #sound-N word in the address, after sound.js.
// What has no recording (net, bottle, toe drag, fake-shot whip, the skate's carve) stays as sound.js makes it.
(() => {
  const D = window.DANGLERINK,
    E = window.DANGLESND,
    SYN = window.DANGLESYN;
  if (!D || !E || !SYN) return;
  const bytes = (s) => {
      const b = atob(s),
        u = new Uint8Array(b.length);
      for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i);
      return u.buffer;
    },
    SR = SYN.SR,
    // to the engine's rate: each sample the mean of the stretch it stands for
    fit = (x, r, from, n) => {
      const k = r / SR,
        y = new Float32Array(n);
      for (let i = 0; i < n; i++) {
        const a = from + i * k,
          b = Math.min(x.length, Math.max(Math.floor(a) + 1, Math.floor(a + k)));
        let s = 0;
        for (let j = Math.floor(a); j < b; j++) s += x[j];
        y[i] = s / Math.max(1, b - Math.floor(a));
      }
      return y;
    };
  const TAKES = {}, // name -> the takes there are of it
    G0 = {},
    last = {};
  E.real = 0;
  E.ready = E.ready.then(async () => {
    const ctx = E.ctx,
      Mx = E.mixer;
    if (!ctx || !Mx) return;
    const t0 = performance.now();
    await Promise.all(
      Object.entries(D).map(
        ([k, c]) =>
          new Promise((ok) => {
            const done = (b) => {
              try {
                const x = b.getChannelData(0),
                  r = b.sampleRate;
                let from = 0,
                  len = x.length;
                if (c.loop) ((from = Math.round((c.loop[0] + 0.03) * r)), (len = Math.round(c.loop[1] * r))); // a loop: exactly its length, from a little inside the run-in (the decoder's own offset does not matter: it comes round the same)
                else if (c.hit) {
                  // a hit starts on the hit: whatever silence the decoder put in front goes
                  let pk = 0;
                  for (let i = 0; i < x.length; i++) pk = Math.max(pk, Math.abs(x[i]));
                  while (from < x.length && Math.abs(x[from]) < pk * 0.04) from++;
                  from = Math.max(0, from - Math.round(r * 0.001));
                  len = x.length - from;
                }
                const y = fit(x, r, from, Math.floor((len * SR) / r));
                for (let i = 0; i < y.length; i++) y[i] = Math.max(-1, Math.min(1, y[i] * c.g));
                for (const n of c.use) {
                  Mx.put(n, y);
                  SYN.GAIN[n] = (G0[n] ??= SYN.GAIN[n] || 1) * c.up;
                  if (c.lead != null) SYN.LEAD[n] = c.lead;
                  else if (c.hit) SYN.LEAD[n] = 0;
                  (TAKES[n] ||= []).unshift(n);
                  E.real++;
                }
                // one more take of a sound: kept under a name of its own, at that sound's level
                (c.alt || []).forEach((n) => {
                  const a = n + '~' + k;
                  Mx.put(a, y);
                  SYN.GAIN[a] = (G0[n] ??= SYN.GAIN[n] || 1) * c.up;
                  SYN.LEAD[a] = c.lead != null ? c.lead : 0;
                  (TAKES[n] ||= []).push(a);
                });
              } catch {}
              ok();
            };
            try {
              ctx.decodeAudioData(bytes(c.d), done, ok);
            } catch {
              ok();
            }
          }),
      ),
    );
    // where there are several takes of a sound, each playing picks one, never the same twice running; the crossbar has a ring of its own
    const play = Mx.play;
    const pr = window.DANGLE && window.DANGLE.prof; // the device report (#prof): each rink sound as it starts, and how long the starting took, to set beside slow frames
    let cost = 0,
      calls = 0,
      worst = 0;
    Mx.play = (name, g, pan, rate, dl) => {
      if (pr) {
        const t = performance.now(),
          out = pick(name, g, pan, rate, dl),
          d = performance.now() - t;
        cost += d;
        calls++;
        if (d > worst) worst = d;
        if (!/^(stride|tap|edge)/.test(name)) pr.event('rink: ' + name + (d > 1 ? ' ' + d.toFixed(1) + ' ms' : ''));
        if (calls % 50 == 0) pr.event('rink sounds so far: ' + calls + ' started in ' + cost.toFixed(0) + ' ms, slowest ' + worst.toFixed(1));
        return out;
      }
      return pick(name, g, pan, rate, dl);
    };
    const pick = (name, g, pan, rate, dl) => {
      if (name.startsWith('post') && rate < 0.9 && TAKES.bar) return play(TAKES.bar[0], g, pan, 1, dl);
      const t = TAKES[name];
      if (t && t.length > 1) {
        let i;
        do i = Math.floor(Math.random() * t.length);
        while (t[i] == last[name]);
        name = last[name] = t[i];
      }
      return play(name, g, pan, rate, dl);
    };
    E.realMs = Math.round(performance.now() - t0);
    window.DANGLERINK = null;
  });
})();
