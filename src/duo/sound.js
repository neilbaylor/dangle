// Dangle: sound. Fetched ONLY when the address has #sound-1, #sound-2 or #sound-3 (see the page's head); without it this file never loads,
// no AudioContext exists and every `SND && SND(...)` in the game is one empty check.
// Three parts: (1) a synthesiser: every sound is computed here, sample by sample, into Float32Arrays (no recordings, no files);
// (2) a mixer and the table that says which prepared buffer an event starts (shared with the listening page, audition/index.html);
// (3) the game side: buffers made behind the loader (in a worker where allowed), unlocked on the first tap, one call per event.
// The same file runs in node (module.exports: for rendering to WAV and measuring) and as its own worker.
(function (G) {
  'use strict';
  const SR = 24000,
    PI2 = Math.PI * 2;
  // ------------------------------------------------------------------ toolkit
  let seed = 1;
  const rs = (n) => (seed = n),
    rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647, // its own dice: the game's are never touched
    rr = (a, b) => a + (b - a) * rnd(),
    N = (sec) => Math.round(sec * SR),
    buf = (sec) => new Float32Array(N(sec)),
    clamp = (v, a, b) => Math.min(b, Math.max(a, v)),
    mix = (a, b, t) => a + (b - a) * t,
    smooth = (a, b, x) => {
      const t = clamp((x - a) / (b - a), 0, 1);
      return t * t * (3 - 2 * t);
    };
  const noise = (sec) => {
    const x = buf(sec);
    for (let i = 0; i < x.length; i++) x[i] = rnd() * 2 - 1;
    return x;
  };
  // RBJ biquad, in place. f1 given: the frequency glides from f to f1 (exponentially) over the buffer, or f may be a function of time in seconds
  function bq(x, type, f, q, f1) {
    let b0 = 0, b1 = 0, b2 = 0, a1 = 0, a2 = 0, x1 = 0, x2 = 0, y1 = 0, y2 = 0;
    const set = (fc) => {
      const w = (PI2 * clamp(fc, 20, SR * 0.46)) / SR,
        c = Math.cos(w),
        al = Math.sin(w) / (2 * q),
        a0 = 1 + al;
      if (type == 'lp') ((b0 = (1 - c) / 2 / a0), (b1 = (1 - c) / a0), (b2 = b0));
      else if (type == 'hp') ((b0 = (1 + c) / 2 / a0), (b1 = -(1 + c) / a0), (b2 = b0));
      else ((b0 = al / a0), (b1 = 0), (b2 = -al / a0)); // bp, peak gain 1
      a1 = (-2 * c) / a0;
      a2 = (1 - al) / a0;
    };
    const fn = typeof f == 'function',
      sw = fn || f1 != null,
      n = x.length;
    set(fn ? f(0) : f);
    for (let i = 0; i < n; i++) {
      if (sw && (i & 31) == 0) set(fn ? f(i / SR) : f * Math.pow(f1 / f, i / n));
      const v = x[i],
        y = b0 * v + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2;
      x2 = x1;
      x1 = v;
      y2 = y1;
      y1 = y;
      x[i] = y;
    }
    return x;
  }
  const env = (x, f) => {
    for (let i = 0; i < x.length; i++) x[i] *= f(i / SR);
    return x;
  };
  // attack (linear) then exponential decay with time constant tau, from t0
  const ad = (a, tau, t0 = 0) => (t) => (t < t0 ? 0 : t - t0 < a ? (t - t0) / a : Math.exp(-(t - t0 - a) / tau));
  const add = (dst, src, at = 0, g = 1) => {
    const o = N(at),
      n = Math.min(src.length, dst.length - o);
    for (let i = 0; i < n; i++) dst[o + i] += src[i] * g;
    return dst;
  };
  // decaying sines: [freq, amp, tau, (freq it starts from, gliding to freq)]
  const modes = (dst, list, at = 0, g = 1) => {
    const o = N(at);
    for (const [f, a, tau, f1] of list) {
      const n = Math.min(dst.length - o, N(tau * 9));
      let ph = rnd() * 0.3;
      for (let i = 0; i < n; i++) {
        const t = i / SR,
          fr = f1 ? f + (f1 - f) * Math.exp(-t / (tau * 0.6)) : f;
        ph += (PI2 * fr) / SR;
        dst[o + i] += Math.sin(ph) * a * g * Math.exp(-t / tau) * Math.min(1, i / 12); // half a millisecond in: never a click
      }
    }
    return dst;
  };
  // a burst of filtered noise
  const burst = (dst, at, len, type, f, q, tau, g, f1, a = 0.0006) => add(dst, env(bq(noise(len), type, f, q, f1), ad(a, tau)), at, g);
  const fade = (x, a = 0.002, r = 0.01) => {
    const na = N(a),
      nr = N(r),
      n = x.length;
    for (let i = 0; i < na && i < n; i++) x[i] *= i / na;
    for (let i = 0; i < nr && i < n; i++) x[n - 1 - i] *= i / nr;
    return x;
  };
  const peak = (x) => {
    let m = 0;
    for (let i = 0; i < x.length; i++) m = Math.max(m, Math.abs(x[i]));
    return m;
  };
  const norm = (x, to = 0.9) => {
    const m = peak(x) || 1;
    for (let i = 0; i < x.length; i++) x[i] *= to / m;
    return x;
  };
  const drive = (x, k) => {
    for (let i = 0; i < x.length; i++) x[i] = Math.tanh(x[i] * k);
    return x;
  };
  // a small room or a big building: four feedback delays and two all-passes. Returns a new buffer `tail` seconds longer.
  function rev(x, wet, rt, tail = 0, damp = 0.35) {
    const n = x.length + N(tail),
      y = new Float32Array(n),
      D = [601, 653, 691, 739].map((d) => Math.round(d * (rt > 0.8 ? 1.9 : 1))),
      cb = D.map((d) => new Float32Array(d)),
      gk = D.map((d) => Math.pow(10, (-3 * d) / SR / rt)),
      lp = [0, 0, 0, 0],
      ci = [0, 0, 0, 0],
      A = [307, 241],
      ab = A.map((d) => new Float32Array(d)),
      ai = [0, 0];
    for (let i = 0; i < n; i++) {
      const v = i < x.length ? x[i] : 0;
      let s = 0;
      for (let k = 0; k < 4; k++) {
        const b = cb[k],
          o = b[ci[k]];
        lp[k] = o + (lp[k] - o) * damp;
        b[ci[k]] = v + lp[k] * gk[k];
        if (++ci[k] == b.length) ci[k] = 0;
        s += o;
      }
      s *= 0.25;
      for (let k = 0; k < 2; k++) {
        const b = ab[k],
          o = b[ai[k]],
          w = s + o * 0.5;
        b[ai[k]] = w;
        if (++ai[k] == b.length) ai[k] = 0;
        s = o - w * 0.5;
      }
      y[i] = v * (1 - wet * 0.3) + s * wet;
    }
    return y;
  }
  // makes a loop of exactly `sec` out of something longer: what runs past the end is laid over the beginning (a reverb tail, or a cross-fade for noise)
  const wrapTail = (x, sec) => {
    const n = N(sec),
      y = x.slice(0, n);
    for (let i = n; i < x.length; i++) y[(i - n) % n] += x[i];
    return y;
  };
  const xloop = (x, sec, over) => {
    const n = N(sec),
      m = N(over),
      y = x.slice(0, n);
    for (let i = 0; i < m; i++) {
      const t = i / m;
      y[i] = x[i] * Math.sin((t * Math.PI) / 2) + x[n + i] * Math.cos((t * Math.PI) / 2);
    }
    return y;
  };

  // ------------------------------------------------------------------ stick, puck, skates
  const M = {}; // name -> () => Float32Array
  const LEAD = { shotA: 0.03, shotB: 0.05, shotC: 0.012, back: 0.06, stopA: 0.05 }; // seconds of run-up before the moment that must sit on the picture
  // puck on blade. A: modern composite blade, a dry "tk". W: a wooden blade, lower "tok".
  M.tapA = () => {
    rs(11);
    const x = buf(0.08);
    modes(x, [[1850, 1, 0.011], [3050, 0.55, 0.007], [860, 0.5, 0.016]]);
    burst(x, 0, 0.02, 'hp', 2200, 0.7, 0.0025, 0.5);
    return norm(fade(x, 0.0003, 0.01));
  };
  M.tapW = () => {
    rs(13);
    const x = buf(0.1);
    modes(x, [[640, 1, 0.024], [1180, 0.7, 0.017], [2250, 0.3, 0.007], [410, 0.4, 0.02]]);
    burst(x, 0, 0.02, 'bp', 1500, 0.8, 0.003, 0.5);
    return norm(fade(x, 0.0003, 0.012));
  };
  // the puck landing on the ice after a save or in the net: duller than a blade
  M.land = () => {
    rs(14);
    const x = buf(0.07);
    modes(x, [[760, 1, 0.012], [1480, 0.5, 0.008], [450, 0.5, 0.012]]);
    burst(x, 0, 0.012, 'bp', 2400, 0.8, 0.002, 0.35);
    return norm(fade(x, 0.0003, 0.01));
  };
  // one push of a skate: "kshh". A: close and crisp. B: softer and lower, further away.
  M.strideA = () => {
    rs(21);
    const x = bq(noise(0.24), 'bp', 2300, 1.1, 3900);
    add(x, bq(noise(0.24), 'bp', 900, 2), 0, 0.35);
    bq(x, 'hp', 500, 0.7);
    env(x, (t) => smooth(0, 0.045, t) * Math.exp(-Math.max(0, t - 0.045) / 0.055));
    return norm(fade(x, 0.003, 0.03));
  };
  M.strideB = () => {
    rs(22);
    const x = bq(noise(0.28), 'bp', 1500, 0.9, 2600);
    bq(x, 'hp', 400, 0.7);
    env(x, (t) => smooth(0, 0.07, t) * Math.exp(-Math.max(0, t - 0.07) / 0.07));
    return norm(fade(x, 0.003, 0.04));
  };
  // blades on ice, as a loop: its loudness follows how hard you are carving
  M.edge = () => {
    rs(23);
    const x = bq(noise(1.5), 'bp', 3100, 0.7);
    bq(x, 'hp', 1300, 0.7);
    const w = bq(noise(1.5), 'lp', 9, 0.7); // slow unevenness
    const m = peak(w);
    for (let i = 0; i < x.length; i++) x[i] *= 0.75 + (0.25 * w[i]) / m;
    return norm(xloop(x, 1.2, 0.25), 0.6);
  };
  // the hockey stop: the edges bite, scrape and throw snow.
  M.stopA = () => {
    rs(24);
    const x = bq(noise(0.8), 'bp', 3600, 0.8, 1700);
    bq(x, 'hp', 700, 0.7);
    env(x, (t) => smooth(0.02, 0.085, t) * Math.exp(-Math.max(0, t - 0.085) / 0.2) * (0.72 + 0.28 * Math.sin(PI2 * 37 * t + 3 * Math.sin(PI2 * 5 * t))));
    // the snow it throws: a fine hiss that hangs a moment
    add(x, env(bq(noise(0.8), 'hp', 5000, 0.7), (t) => smooth(0.08, 0.2, t) * Math.exp(-Math.max(0, t - 0.2) / 0.16)), 0, 0.3);
    return norm(fade(x, 0.004, 0.08));
  };
  // toe drag: the blade's toe pulling the puck across the ice
  M.drag = () => {
    rs(26);
    const x = bq(noise(0.2), 'bp', 2700, 2.5, 1500);
    env(x, (t) => smooth(0, 0.03, t) * Math.exp(-Math.max(0, t - 0.03) / 0.05));
    const y = buf(0.2);
    add(y, x, 0, 0.8);
    modes(y, [[1250, 0.5, 0.012], [2100, 0.3, 0.008]]);
    return norm(fade(y, 0.001, 0.03));
  };
  // the fake shot: the stick whips at the net and the puck is cupped back
  M.whip = () => {
    rs(27);
    const x = bq(noise(0.26), 'bp', (t) => 500 + 2400 * Math.exp(-Math.pow((t - 0.065) / 0.045, 2)), 1.4);
    env(x, (t) => Math.exp(-Math.pow((t - 0.06) / 0.04, 2)));
    const y = buf(0.26);
    add(y, x);
    modes(y, [[1500, 0.45, 0.012], [900, 0.3, 0.014]], 0.085);
    return norm(fade(y, 0.004, 0.03));
  };
  // ------------------------------------------------------------------ the shot
  // A: close: the blade loads on the ice, then a dry crack and the puck is gone.
  M.shotA = () => {
    rs(31);
    const x = buf(0.3),
      t0 = LEAD.shotA;
    add(x, env(bq(noise(0.05), 'bp', 2600, 1.2, 3400), (t) => Math.pow(t / t0, 2) * (t < t0 ? 1 : Math.exp(-(t - t0) / 0.004))), 0, 0.3);
    burst(x, t0, 0.05, 'hp', 1100, 0.7, 0.007, 1.5);
    modes(x, [[1250, 0.8, 0.02], [2700, 0.55, 0.012], [520, 0.7, 0.028], [3900, 0.25, 0.006]], t0);
    burst(x, t0 + 0.004, 0.14, 'bp', 4200, 1.5, 0.035, 0.22, 7000); // the puck leaving
    return norm(fade(rev(x, 0.1, 0.25), 0.001, 0.05));
  };
  // B: the same stick heard a little further off: more of the blade dragging on the ice first, a fuller "thwack" and less snap.
  M.shotB = () => {
    rs(32);
    const x = buf(0.34),
      t0 = LEAD.shotB;
    add(x, env(bq(noise(0.07), 'bp', 2200, 1, 3200), (t) => Math.pow(Math.min(1, t / t0), 1.5) * (t < t0 ? 1 : Math.exp(-(t - t0) / 0.006))), 0, 0.45);
    burst(x, t0, 0.05, 'hp', 800, 0.7, 0.009, 1.3);
    modes(x, [[900, 0.9, 0.026], [1900, 0.55, 0.014], [440, 0.8, 0.034], [3100, 0.2, 0.007]], t0);
    burst(x, t0 + 0.004, 0.14, 'bp', 3800, 1.5, 0.04, 0.2, 6500);
    return norm(fade(rev(x, 0.16, 1.0), 0.002, 0.06));
  };
  // C (Vintage): a wooden blade slapping through the puck, lower and drier.
  M.shotC = () => {
    rs(33);
    const x = buf(0.26),
      t0 = LEAD.shotC;
    add(x, env(bq(noise(0.02), 'bp', 2000, 1), (t) => Math.pow(Math.min(1, t / t0), 2) * (t < t0 ? 1 : 0)), 0, 0.2);
    modes(x, [[540, 1, 0.034], [990, 0.8, 0.024], [1900, 0.45, 0.012], [3100, 0.2, 0.006]], t0);
    burst(x, t0, 0.05, 'bp', 1800, 0.7, 0.011, 1.4);
    burst(x, t0 + 0.004, 0.1, 'bp', 3800, 1.5, 0.025, 0.14, 6000);
    return norm(fade(x, 0.001, 0.04));
  };
  // backhand: no crack, the puck is pushed off the back of the blade
  M.back = () => {
    rs(34);
    const x = buf(0.24),
      t0 = LEAD.back;
    add(x, env(bq(noise(0.12), 'bp', 1700, 1.2, 2600), (t) => smooth(0, t0, t) * (t < t0 ? 1 : Math.exp(-(t - t0) / 0.015))), 0, 0.5);
    modes(x, [[900, 0.8, 0.02], [1650, 0.45, 0.012], [480, 0.5, 0.022]], t0);
    burst(x, t0, 0.03, 'bp', 2400, 1, 0.006, 0.4);
    return norm(fade(x, 0.003, 0.04));
  };
  // ------------------------------------------------------------------ the goalie
  // glove: the puck smacks into leather and the glove closes. A modern, C an old soft mitt.
  const glove = (sd, f, lp, slap, pow) => () => {
    rs(sd);
    const x = buf(0.24);
    modes(x, [[f, 1, 0.04, pow ? f * 1.8 : 0], [f * 1.55, 0.5, 0.028], [f * 2.4, 0.25, 0.015]]);
    burst(x, 0, 0.06, 'lp', lp, 0.7, 0.014, 1.4);
    burst(x, 0, 0.03, 'bp', 2600, 0.8, 0.006, slap);
    burst(x, 0.05, 0.06, 'bp', 900, 1, 0.02, 0.16, 500, 0.01); // the glove closing on it
    if (pow) {
      drive(x, 1.5);
      add(x, bq(x.slice(0, N(0.1)), 'lp', 2500, 0.7), 0.08, 0.2);
    }
    return norm(fade(x, 0.0004, 0.04));
  };
  M.gloveA = glove(41, 540, 2400, 0.7, 0);
  M.gloveC = glove(43, 450, 1600, 0.4, 0);
  // blocker: a hard flat board. A a "clack", C a leather-faced paddle, lower.
  const blocker = (sd, f, pow) => () => {
    rs(sd);
    const x = buf(0.16);
    modes(x, [[f, 1, 0.018, pow ? f * 1.3 : 0], [f * 1.57, 0.7, 0.013], [f * 2.52, 0.4, 0.009], [f * 0.5, 0.4, 0.02]]);
    burst(x, 0, 0.03, 'hp', 1500, 0.7, 0.004, 0.7);
    if (pow) drive(x, 1.5);
    return norm(fade(x, 0.0004, 0.03));
  };
  M.blockerA = blocker(44, 980, 0);
  M.blockerC = blocker(46, 700, 0);
  // pad (and chest): a thud. A modern, C stuffed leather, duller.
  const pad = (sd, f, lp, pow) => () => {
    rs(sd);
    const x = buf(0.22);
    modes(x, [[f, 1, 0.05, pow ? f * 1.9 : 0], [f * 1.5, 0.6, 0.035], [f * 2.3, 0.3, 0.018]]);
    burst(x, 0, 0.08, 'lp', lp, 0.7, 0.02, 1.5);
    burst(x, 0, 0.03, 'bp', 2200, 0.8, 0.005, pow ? 0.8 : 0.5);
    if (pow) drive(x, 1.7);
    return norm(fade(x, 0.0004, 0.04));
  };
  M.padA = pad(47, 430, 1500, 0);
  M.padC = pad(49, 390, 1100, 0);
  // poke check: his stick on yours and the puck is gone
  M.poke = () => {
    rs(50);
    const x = buf(0.2);
    modes(x, [[1300, 1, 0.014], [2150, 0.6, 0.01], [700, 0.5, 0.018]]);
    burst(x, 0, 0.02, 'hp', 1800, 0.7, 0.003, 0.5);
    modes(x, [[980, 0.6, 0.014], [1750, 0.35, 0.01]], 0.055);
    burst(x, 0.055, 0.02, 'hp', 1800, 0.7, 0.003, 0.25);
    return norm(fade(x, 0.0004, 0.03));
  };
  // ------------------------------------------------------------------ iron, net, bottle
  // A: "tink" with a short ring. B: struck lower down, a duller "tonk" that dies sooner. C (Vintage): an old steel pipe, a lower "clang".
  M.postA = () => {
    rs(51);
    const x = buf(0.9);
    burst(x, 0, 0.02, 'bp', 3200, 1, 0.003, 0.9);
    modes(x, [[1180, 1, 0.3], [1187, 0.22, 0.3], [3198, 0.6, 0.18], [6080, 0.3, 0.09], [560, 0.4, 0.04]]);
    return norm(fade(rev(x, 0.15, 1.1), 0.0003, 0.1), 0.85);
  };
  M.postB = () => {
    rs(52);
    const x = buf(0.6);
    burst(x, 0, 0.025, 'bp', 2600, 0.9, 0.004, 1);
    modes(x, [[960, 1, 0.15], [965, 0.2, 0.15], [2540, 0.7, 0.085], [4800, 0.3, 0.045], [480, 0.5, 0.04]]);
    return norm(fade(rev(x, 0.12, 1.0), 0.0003, 0.08), 0.85);
  };
  M.postC = () => {
    rs(53);
    const x = buf(0.7);
    burst(x, 0, 0.03, 'bp', 2400, 0.8, 0.005, 1);
    modes(x, [[830, 1, 0.2], [836, 0.2, 0.2], [1926, 0.7, 0.13], [3400, 0.4, 0.07], [5230, 0.2, 0.04], [415, 0.4, 0.035]]);
    return norm(fade(rev(x, 0.1, 0.5), 0.0003, 0.08), 0.85);
  };
  // into the mesh: twine takes the puck, a soft "fwup".
  M.meshA = () => {
    rs(54);
    const x = bq(noise(0.26), 'bp', 2600, 0.9, 900);
    env(x, (t) => smooth(0, 0.012, t) * Math.exp(-Math.max(0, t - 0.012) / 0.05));
    modes(x, [[390, 0.5, 0.035], [600, 0.3, 0.025]], 0.01);
    return norm(fade(x, 0.001, 0.04));
  };
  // the water bottle: a hollow plastic "pok" and a squirt; then it clatters on the ice
  M.bottle = () => {
    rs(56);
    const x = buf(0.34);
    modes(x, [[720, 1, 0.03, 1150], [1900, 0.4, 0.014], [2750, 0.25, 0.01]]);
    burst(x, 0, 0.02, 'bp', 2400, 1, 0.004, 0.5);
    add(x, env(bq(noise(0.26), 'bp', 5200, 2, 3600), (t) => smooth(0, 0.03, t) * Math.exp(-Math.max(0, t - 0.03) / 0.07)), 0.03, 0.3);
    return norm(fade(x, 0.0004, 0.05));
  };
  M.clat = () => {
    rs(57);
    const x = buf(0.36);
    [[0, 1, 1], [0.095, 0.6, 1.12], [0.16, 0.4, 0.94], [0.2, 0.25, 1.06]].forEach(([t, g, k]) => {
      modes(x, [[1450 * k, g, 0.011], [2380 * k, g * 0.5, 0.008], [820 * k, g * 0.5, 0.014]], t);
      burst(x, t, 0.012, 'hp', 2500, 0.7, 0.002, g * 0.3);
    });
    return norm(fade(x, 0.0004, 0.04));
  };
  // the blade set down on the ice (as he reaches the puck at centre): a small flat tick with a scrape in it
  M.ice = () => {
    rs(61);
    const x = buf(0.09);
    burst(x, 0, 0.06, 'bp', 3400, 1, 0.012, 0.8, 2400);
    modes(x, [[2400, 0.4, 0.006], [1150, 0.4, 0.01]]);
    return norm(fade(x, 0.0005, 0.02), 0.7);
  };

  // ------------------------------------------------------------------ the crowd
  // Voices: each a buzzing tone with its own pitch, drift and syllables, put through vowel shapes, over a bed of breath and hall.
  // kind: 'amb' murmur (a loop), 'roar' (goal), 'groan' (save or miss, "ohh" falling), 'ooh' (the goalie bites: rising)
  // v: 'A' a full modern building, 'B' a few hundred in an old barn (single voices, hand claps, feet on wood), 'C' arcade: short, bright, stylised
  const VOW = {
    a: [[760, 5, 1], [1180, 6, 0.75], [2600, 8, 0.3]],
    o: [[480, 5, 1], [860, 6, 0.6], [2500, 8, 0.15]],
    e: [[530, 5, 1], [1750, 7, 0.6], [2500, 8, 0.3]],
    u: [[370, 5, 1], [760, 6, 0.45], [2300, 8, 0.1]],
  };
  const LEN = { amb: 4, roar: 3.4, groan: 1.7, ooh: 1.0 };
  function crowd(kind, v) {
    rs({ amb: 100, roar: 200, groan: 300, ooh: 400 }[kind] + v.charCodeAt(0));
    const loop = kind == 'amb',
      len = LEN[kind] * (v == 'C' && !loop ? 0.75 : 1),
      tot = len + (loop ? 0.6 : 0),
      nv = v == 'A' ? 26 : v == 'B' ? 11 : 12,
      // loudness over time
      E =
        kind == 'roar'
          ? (t) => smooth(0, v == 'C' ? 0.12 : 0.3, t) * (0.55 + 0.45 * Math.exp(-Math.max(0, t - 0.5) / 0.9)) * (1 - smooth(len * 0.55, len, t))
          : kind == 'groan'
            ? (t) => smooth(0, 0.12, t) * Math.exp(-Math.max(0, t - 0.2) / (v == 'C' ? 0.3 : 0.5))
            : kind == 'ooh'
              ? (t) => smooth(0, 0.5, t) * (0.25 + 0.75 * smooth(0.1, 0.5, t)) * Math.exp(-Math.max(0, t - 0.52) / 0.16)
              : () => 1,
      // pitch over time
      P =
        kind == 'roar'
          ? (t) => 1 + 0.22 * smooth(0, 0.35, t) - 0.1 * smooth(0.6, len, t)
          : kind == 'groan'
            ? (t) => 1.12 - 0.34 * smooth(0.05, 1.1, t)
            : kind == 'ooh'
              ? (t) => 0.92 + 0.3 * smooth(0.05, 0.55, t)
              : () => 1,
      vows = kind == 'roar' ? ['a', 'e', 'a'] : kind == 'groan' ? ['o', 'u', 'o'] : kind == 'ooh' ? ['u', 'o', 'o'] : ['a', 'o', 'e'],
      out = buf(tot),
      n = out.length;
    for (let g = 0; g < 3; g++) {
      const grp = buf(tot);
      for (let k = g; k < nv; k += 3) {
        const f0 = (k % 2 ? rr(105, 165) : rr(185, 275)) * (kind == 'roar' ? 1.25 : 1),
          vr = rr(4.5, 6.5),
          vp = rnd() * 6,
          amp = rr(0.6, 1),
          late = loop ? 0 : rr(0, kind == 'roar' ? 0.22 : 0.1); // nobody starts together
        let ph = rnd(),
          dr = 0,
          sy = loop ? rnd() : 1,
          syTo = sy,
          syN = 0,
          e = 0,
          de = 0,
          w = 0,
          dw = 0;
        for (let i = 0; i < n; i++) {
          if ((i & 63) == 0) {
            // loudness and pitch are worked out 375 times a second and run straight between: the same to the ear, a third of the work
            const t = Math.max(0, i / SR - late),
              t1 = Math.max(0, (i + 64) / SR - late);
            dr += (rnd() - 0.5) * 0.012 - dr * 0.02; // the pitch wanders
            if (loop && --syN < 0) {
              syN = (rr(0.08, 0.3) * SR) >> 6; // murmur: talk comes in syllables
              syTo = rnd() < 0.45 ? 0 : rr(0.4, 1);
            }
            e = E(t) * amp;
            de = (E(t1) * amp - e) / 64;
            w = (f0 * P(t) * (1 + dr + 0.012 * Math.sin(PI2 * vr * t + vp))) / SR;
            dw = ((f0 * P(t1) * (1 + dr + 0.012 * Math.sin(PI2 * vr * t1 + vp))) / SR - w) / 64;
          }
          sy += (syTo - sy) * 0.0016;
          ph += w;
          w += dw;
          e += de;
          if (ph >= 1) ph -= 1;
          grp[i] += (2 * ph - 1) * sy * e;
        }
      }
      // vowel shape for this third of the voices
      for (const [f, q, a] of VOW[vows[g]]) add(out, bq(grp.slice(), 'bp', f * (v == 'C' ? 1.12 : 1), q), 0, a);
    }
    // breath: the part of a shout that is not a note
    const br = v == 'A' ? 1.5 : v == 'B' ? 0.5 : 1.1,
      b = noise(tot);
    bq(b, 'bp', kind == 'groan' ? 650 : kind == 'ooh' ? 800 : 1150, 0.6);
    bq(b, 'lp', kind == 'roar' ? 4200 : 2600, 0.7);
    const sl = bq(noise(tot), 'lp', 3, 0.7), // it breathes
      sm = peak(sl) || 1;
    let vs = 0;
    for (let i = 0; i < n; i++) vs = Math.max(vs, Math.abs(out[i]));
    for (let i = 0; i < n; i++) out[i] = out[i] / (vs || 1) + b[i] * br * 0.5 * E(i / SR) * (loop ? 0.6 + (0.4 * sl[i]) / sm : 1);
    if (kind == 'roar') {
      // a few whistles through the fingers (A), hand claps and feet on the wooden floor (B)
      const w = v == 'A' ? 5 : v == 'B' ? 2 : 0;
      for (let k = 0; k < w; k++) {
        const t0 = rr(0.3, len * 0.6),
          f = rr(2100, 3000),
          d = rr(0.25, 0.5);
        let ph = 0;
        for (let i = 0, m = N(d); i < m; i++) {
          const u = i / m;
          ph += (PI2 * f * (0.85 + 0.25 * u)) / SR;
          out[N(t0) + i] += Math.sin(ph) * 0.05 * Math.sin(Math.PI * u);
        }
      }
      if (v == 'A') for (let t = 0.35; t < len * 0.85; t += rr(0.008, 0.03)) burst(out, t, 0.016, 'bp', rr(1000, 2400), 1.5, 0.003, 0.06 * (1 - t / len)); // thousands of hands: a wash
      if (v == 'B')
        for (let t = 0.25; t < len * 0.8; t += rr(0.03, 0.09)) {
          burst(out, t, 0.02, 'bp', rr(1100, 2100), 1.5, 0.004, 0.2 * (1 - t / len));
          if (rnd() < 0.3) modes(out, [[rr(330, 420), 0.25 * (1 - t / len), 0.03]], t);
        }
    }
    bq(out, 'hp', 220, 0.7);
    let y = v == 'A' ? rev(out, 0.4, 1.5, 0, 0.5) : v == 'B' ? rev(out, 0.22, 0.5) : out;
    if (v == 'C') {
      bq(y, 'hp', 420, 0.7);
      drive(y, 2.2); // arcade: squashed and bright
    }
    if (loop) y = xloop(y, len, 0.6);
    else fade(y, 0.01, kind == 'roar' ? 0.6 : 0.25);
    return norm(y, loop ? 0.5 : 0.9);
  }
  for (const v of 'AB') for (const k of ['amb', 'roar', 'groan', 'ooh']) M[k + v] = () => crowd(k, v);

  // ------------------------------------------------------------------ one voice in the crowd
  // Now and then somebody yells. No words and no recording: a buzzing voice whose pitch climbs and falls as a shout does, through three moving
  // vowel shapes, with a hiss or a knock where a consonant would be, then put far away (dulled, echoing round the building).
  const FV = { e: [530, 1850, 2500], i: [310, 2200, 2900], u: [360, 820, 2300], o: [520, 920, 2500], a: [790, 1220, 2600], n: [280, 1100, 2300] };
  const pw = (P, t) => {
    if (t <= P[0][0]) return P[0][1];
    for (let k = 1; k < P.length; k++) if (t < P[k][0]) return mix(P[k - 1][1], P[k][1], (t - P[k - 1][0]) / (P[k][0] - P[k - 1][0]));
    return P[P.length - 1][1];
  };
  // pts: [time, vowel, loudness]; f0: [time, Hz]; cons(x): adds the consonants
  const yell = (sd, len, pts, f0, cons) => () => {
    rs(sd);
    const src = buf(len),
      n = src.length;
    let ph = 0,
      jit = 0,
      lp = 0;
    for (let i = 0; i < n; i++) {
      const t = i / SR;
      if ((i & 127) == 0) jit += (rnd() - 0.5) * 0.02 - jit * 0.3; // a real voice is never steady
      ph += (pw(f0, t) * (1 + jit + 0.01 * Math.sin(PI2 * 5.3 * t))) / SR;
      if (ph >= 1) ph -= 1;
      // the throat opens slowly and snaps shut once a cycle; what leaves the mouth is the change in that flow, which is what makes a shout bright
      const g = ph < 0.62 ? 0.5 - 0.5 * Math.cos((Math.PI * ph) / 0.62) : ph < 0.74 ? Math.cos((Math.PI * 0.5 * (ph - 0.62)) / 0.12) : 0;
      src[i] = (g - lp) * 9 + (rnd() - 0.5) * 0.1; // and some breath
      lp = g;
    }
    const out = buf(len),
      A = pts.map(([t, , a]) => [t, a]);
    for (let k = 0; k < 3; k++) {
      const F = pts.map(([t, v]) => [t, FV[v][k]]);
      add(out, bq(src.slice(), 'bp', (t) => pw(F, t), [5, 7, 8][k]), 0, [1, 0.8, 0.4][k]);
    }
    env(out, (t) => pw(A, t));
    const m = peak(out) || 1;
    for (let i = 0; i < n; i++) out[i] /= m;
    if (cons) cons(out);
    // far away, in a big hard room
    bq(out, 'hp', 320, 0.7);
    bq(out, 'lp', 3000, 0.7);
    const far = buf(len + 0.2);
    add(far, out, 0, 0.6);
    add(far, bq(out.slice(), 'lp', 1800, 0.7), 0.11, 0.3); // off the far glass
    return norm(fade(rev(far, 0.42, 1.5, 0.5, 0.5), 0.004, 0.3), 0.8);
  };
  // "heyyy": breath, then an open vowel closing, the pitch thrown up and let fall
  M.yell1 = yell(91, 0.8, [[0, 'e', 0], [0.07, 'e', 0.3], [0.14, 'e', 1], [0.4, 'e', 1], [0.6, 'i', 0.7], [0.8, 'i', 0]], [[0, 250], [0.15, 345], [0.45, 330], [0.8, 235]], (x) => burst(x, 0, 0.09, 'bp', 1700, 1.2, 0.03, 0.35, 0, 0.02));
  // "wooo": high, in the head voice, rising
  M.yell2 = yell(92, 0.6, [[0, 'u', 0], [0.06, 'u', 1], [0.4, 'u', 0.9], [0.6, 'o', 0]], [[0, 440], [0.2, 590], [0.45, 610], [0.6, 520]]);
  // "c'monnn": a knock, two quick vowels, and a hum that hangs
  M.yell3 = yell(93, 0.85, [[0, 'o', 0], [0.04, 'o', 0.9], [0.14, 'a', 1], [0.3, 'o', 1], [0.42, 'n', 0.45], [0.7, 'n', 0.3], [0.85, 'n', 0]], [[0, 240], [0.14, 300], [0.35, 285], [0.85, 215]], (x) => burst(x, 0, 0.04, 'bp', 1500, 1.5, 0.008, 0.6));
  // "shoooot": a long hiss, a long vowel, a stop
  M.yell4 = yell(94, 0.85, [[0, 'u', 0], [0.15, 'u', 0], [0.2, 'u', 1], [0.6, 'u', 0.9], [0.68, 'u', 0], [0.85, 'u', 0]], [[0, 290], [0.3, 335], [0.68, 290]], (x) => {
    add(x, env(bq(noise(0.2), 'bp', 2500, 1.2), (t) => Math.sin((Math.PI * Math.min(t, 0.19)) / 0.19) ** 0.6), 0, 0.5);
    burst(x, 0.73, 0.03, 'hp', 3000, 0.7, 0.006, 0.4);
  });

  // the end glass (a shot over the net): a flat knock and a short rattle. A: glass. W: wooden boards and wire.
  const boards = (sd, f, rat) => () => {
    rs(sd);
    const x = buf(0.32);
    modes(x, [[f, 1, 0.045], [f * 1.6, 0.6, 0.03], [f * 2.7, 0.35, 0.016], [f * 4.1, 0.15, 0.008]]);
    burst(x, 0, 0.03, 'bp', 1800, 0.8, 0.006, 0.7);
    for (let k = 1; k < 5; k++) burst(x, 0.03 + k * 0.021, 0.02, 'bp', rat, 2, 0.004, 0.22 / k); // it rattles in its frame
    return norm(fade(rev(x, 0.15, 0.9), 0.0004, 0.06), 0.85);
  };
  M.boardsA = boards(58, 520, 2600);
  M.boardsW = boards(59, 400, 1500);

  // ------------------------------------------------------------------ which buffers an event starts
  // A kit says, for one look in one set, which made sound plays each part. The listening page mixes them freely; the game uses SETS.
  // cv, sv, tv: how loud the crowd, the skates and the stick are against the usual
  const KIT = (o) => Object.assign({ tap: 'tapA', stride: 'strideA', stop: 'stopA', shot: 'shotA', save: 'A', post: 'postA', mesh: 'meshA', boards: 'boardsA', crowd: 'A', cv: 1, sv: 1, tv: 1, yell: 1, horn: 0.85 }, o);
  const OLD = { tap: 'tapW', shot: 'shotC', save: 'C', post: 'postC', boards: 'boardsW', crowd: 'B', horn: 0 }; // Vintage: wood stick, old pipe posts, leather pads, a small barn crowd
  const SETS = {
    1: { name: 'Natural', note: 'The best guess at everything.', modern: KIT({}), vintage: KIT({ ...OLD, cv: 0.85 }) },
    2: { name: 'Closer to the ice', note: 'The same sounds with the crowd further back, the skates and stick closer, and nobody yelling.', modern: KIT({ cv: 0.6, sv: 1.5, tv: 1.3, yell: 0 }), vintage: KIT({ ...OLD, cv: 0.5, sv: 1.5, tv: 1.3, yell: 0 }) },
    3: { name: 'The other choices', note: 'The B sounds where there is one (shot, post, strides) and a louder crowd.', modern: KIT({ shot: 'shotB', post: 'postB', stride: 'strideB', cv: 1.25 }), vintage: KIT({ ...OLD, stride: 'strideB', cv: 1.1 }) },
  };
  const ALWAYS = ['land', 'edge', 'drag', 'whip', 'back', 'poke', 'bottle', 'clat', 'ice', 'yell1', 'yell2', 'yell3', 'yell4'];
  const kitBuffers = (k) => [k.tap, k.stride, k.stop, k.shot, 'glove' + k.save, 'blocker' + k.save, 'pad' + k.save, k.post, k.mesh, k.boards, 'amb' + k.crowd, 'roar' + k.crowd, 'groan' + k.crowd, 'ooh' + k.crowd];
  const setBuffers = (s) => [...new Set([...ALWAYS, ...kitBuffers(s.modern), ...kitBuffers(s.vintage)])];
  // the dry knocks (a shot, a save) are short and mostly peak: pressed against a soft ceiling they come out of a small speaker several dB fuller at the same peak
  const PUNCH = { shotA: 3, shotB: 2.4, shotC: 2.6, back: 2, gloveA: 2.4, gloveC: 2.6, padA: 2.4, padC: 2.6, blockerA: 2.4, blockerC: 2.4, poke: 1.8 };
  const make = (name) => {
    const x = M[name](),
      k = PUNCH[name];
    if (k) for (let i = 0, m = 0.9 / Math.tanh(k); i < x.length; i++) x[i] = Math.tanh((x[i] / 0.9) * k) * m;
    for (let i = 0; i < x.length; i++) x[i] = x[i] > 1 ? 1 : x[i] < -1 ? -1 : x[i] == x[i] ? x[i] : 0; // never past full scale, never a NaN
    return x;
  };
  const SYN = { SR, M, LEAD, SETS, KIT, LEN, make, setBuffers, kitBuffers };

  // ------------------------------------------------------------------ the mixer (game and listening page)
  // Everything it plays is a buffer made beforehand. A sound is one source and one gain into one of five fixed positions from left to right;
  // at most eight at a time, the oldest making way. Loops (crowd, blades, music) have gains of their own.
  function Mixer(ctx) {
    const B = {},
      out = ctx.createGain(),
      comp = ctx.createWaveShaper(),
      bus = [],
      V = [],
      MAXV = 8;
    // a limiter at the very end, so a goal (horn, roar and a shot's tail at once) cannot clip
    out.gain.value = 0.75; // headroom: a goal (roar, horn, puck in the net) then peaks at about full scale before the limiter, not over it
    // (This was a compressor. A compressor remembers, and on an iPhone one that has been put to sleep and woken, or fed one bad sample, can stay silent for
    // good: everything through it is gone, while the music, which does not pass through it, plays on. The owner heard exactly that: stings but no rink.
    // A shaping curve has no memory, so it cannot get stuck: straight up to 0.7 of full, then bending over so nothing leaves above 0.98.)
    {
      const n = 1025,
        c = new Float32Array(n);
      for (let i = 0; i < n; i++) {
        const x = (i / (n - 1)) * 2 - 1,
          a = Math.abs(x);
        c[i] = Math.sign(x) * (a < 0.7 ? a : 0.7 + 0.28 * Math.tanh((a - 0.7) / 0.28));
      }
      comp.curve = c;
    }
    out.connect(comp);
    comp.connect(ctx.destination);
    for (let i = 0; i < 5; i++) {
      if (ctx.createStereoPanner) {
        const p = ctx.createStereoPanner();
        p.pan.value = (i - 2) * 0.25;
        p.connect(out);
        bus.push(p);
      } else bus.push(out);
    }
    const put = (name, x) => {
      const b = ctx.createBuffer(1, x.length, SR);
      b.copyToChannel ? b.copyToChannel(x, 0) : b.getChannelData(0).set(x);
      B[name] = b;
      return b;
    };
    let vi = 0;
    // name, loudness, left-right (-1..1), speed (1 = as made), seconds from now. Returns the source (or nothing if that sound isn't loaded).
    const play = (name, g = 1, pan = 0, rate = 1, dl = 0) => {
      const b = B[name];
      if (!b) return;
      const now = ctx.currentTime,
        ld = (LEAD[name] || 0) / rate;
      let when = now + dl - ld,
        off = 0;
      if (when < now) ((off = (now - when) * rate), (when = now)); // no room for the run-up: come in part-way through it
      if (V.length >= MAXV) {
        // the oldest makes way: faded in a few milliseconds, never cut
        let i = V.findIndex((e) => e.s.buffer.duration < 1); // a short one if there is one: a roar or a horn still going is not cut for a stick tap
        const o = V.splice(i < 0 ? 0 : i, 1)[0];
        o.v.gain.setTargetAtTime(0, now, 0.006);
        try {
          o.s.stop(now + 0.04);
        } catch (e) {}
      }
      const s = ctx.createBufferSource(),
        v = ctx.createGain(),
        e = { s, v };
      s.buffer = b;
      s.playbackRate.value = rate;
      v.gain.value = g * (GAIN[name] || 1);
      s.connect(v);
      v.connect(bus[clamp(Math.round(pan * 4) + 2, 0, 4)]);
      s.onended = () => {
        const i = V.indexOf(e);
        if (i >= 0) V.splice(i, 1);
        v.disconnect();
      };
      V.push(e);
      s.start(when, off);
      return s;
    };
    // a loop with a gain of its own, silent until told otherwise. Changing what it plays (a look switch) fades the old one
    // out over a few hundredths of a second and brings the new one in from its beginning: never a cut.
    const loop = () => {
      let cur = '',
        s = null,
        v = null,
        g = 0;
      return {
        get name() {
          return cur;
        },
        set(n, from) {
          if (n == cur) return;
          const now = ctx.currentTime;
          if (s) {
            const os = s,
              ov = v;
            ov.gain.cancelScheduledValues(now);
            ov.gain.setTargetAtTime(0, now, 0.05);
            os.stop(now + 0.4);
            os.onended = () => ov.disconnect();
            s = v = null;
          }
          cur = n;
          if (!B[n]) return;
          s = ctx.createBufferSource();
          v = ctx.createGain();
          s.buffer = B[n];
          s.loop = true;
          v.gain.value = from == null ? g * (GAIN[n] || 1) : from;
          s.connect(v);
          v.connect(out);
          s.start();
        },
        to(level, tau) {
          g = level;
          if (v) v.gain.setTargetAtTime(level * (GAIN[cur] || 1), ctx.currentTime, tau);
        },
      };
    };
    // everything quiet (the listening page, between two things it plays)
    const hush = () => {
      const now = ctx.currentTime;
      for (const o of V.splice(0)) {
        o.v.gain.setTargetAtTime(0, now, 0.01);
        try {
          o.s.stop(now + 0.06);
        } catch (e) {}
      }
    };
    return { B, put, play, loop, out, V, hush };
  }
  // How loud each made sound plays. Not set by ear (nobody has heard these yet): each is measured as a phone's speaker would give it and levelled
  // to a target for its kind (a shot loudest, strides and taps well under it): soundgains.py writes this line.
  const GAIN = {ambA:  0.661,  ambB:  0.71,  back:  0.7,  blockerA:  0.761,  blockerC:  0.864,  boardsA:  1.002,  boardsW:  1.176,  bottle:  0.795,  clat:  0.635,  drag:  0.324,  edge:  0.317,  gloveA:  0.783,  gloveC:  0.944,  groanA:  0.726,  groanB:  0.813,  ice:  0.604,  land:  0.391,  meshA:  0.831,  oohA:  0.698,  oohB:  0.665,  padA:  0.867,  padC:  1.046,  poke:  0.625,  postA:  0.922,  postB:  1.088,  postC:  1.113,  roarA:  0.706,  roarB:  0.658,  shotA:  1.111,  shotB:  1.111,  shotC:  0.952,  stopA:  0.601,  strideA:  0.162,  strideB:  0.135,  tapA:  0.445,  tapW:  0.371,  whip:  0.376,  yell1:  0.269,  yell2:  0.27,  yell3:  0.245,  yell4:  0.477};
  let vs = 7;
  const vr = (a) => 1 + a * (((vs = (vs * 16807) % 2147483647) / 2147483647) * 2 - 1); // a little difference each time, from dice of its own
  // One event: starts what it should, `dl` seconds from now. k: the kit; pan: where it is on screen (-1..1); a: how hard.
  // Returns nothing; anything unknown is ignored.
  function fire(Mx, k, n, a, pan, dl = 0) {
    const P = Mx.play,
      cv = k.cv,
      sv = k.sv,
      tv = k.tv,
      // a goal is the net and the crowd, nothing else of ours: the owner's music plays there
      goal = (d) => {
        P(k.mesh, 1, pan, vr(0.05), d);
        P('roar' + k.crowd, cv, 0, 1, d + 0.03);
        if (k.horn) P('horn', k.horn, 0, 1, d + 0.02); // the goal horn: the owner's recording, in the present-day rink only (nothing plays if it isn't loaded)
      },
      sad = (d, g = 1) => P('groan' + k.crowd, cv * g, 0, vr(0.04), d + 0.06);
    switch (n) {
      case 'tap':
        return void P(k.tap, tv * clamp(0.3 + a * 0.3, 0.3, 1.3), pan, vr(0.07), dl);
      case 'pick':
        return (P('ice', tv, pan, vr(0.05), Math.max(0, dl - 0.08)), void P(k.tap, tv * 1.2, pan, 0.88, dl)); // the blade comes down on the ice, then takes the puck
      case 'land':
        return void P('land', clamp(0.25 + a * 0.3, 0.2, 1), pan, vr(0.08), dl);
      case 'stride':
        return void P(k.stride, sv * a, pan, vr(0.1), dl);
      case 'drag':
        return void P('drag', tv, pan, vr(0.05), dl);
      case 'fake':
        return void P(k.shot, 0.5, pan, vr(0.04) * 0.97, dl); // the owner: like the shot, a bit softer (it was a whoosh of its own)
      case 'shot':
        return void P(k.shot, mix(0.7, 1, a), pan, mix(0.94, 1.06, a), dl); // a hard high one is louder and a touch sharper
      case 'back':
        return void P('back', mix(0.8, 1, a), pan, vr(0.04), dl);
      case 'stop':
        return void P(k.stop, sv * mix(0.8, 1, a), pan, mix(0.96, 1.1, a), dl);
      case 'glove':
        return (P('glove' + k.save, 1, pan, vr(0.04), dl), sad(dl));
      case 'blocker':
        return (P('blocker' + k.save, 1, pan, vr(0.04), dl), sad(dl));
      case 'pad':
        return (P('pad' + k.save, 1, pan, vr(0.04), dl), sad(dl));
      case 'chest':
        return (P('pad' + k.save, 0.8, pan, 0.86, dl), sad(dl));
      case 'poke':
        return (P('poke', 1, pan, vr(0.05), dl), sad(dl, 0.7));
      case 'post':
        return (P(k.post, 1, pan, 1, dl), sad(dl + 0.1));
      case 'bar':
        return (P(k.post, 1, pan, 0.84, dl), sad(dl + 0.1)); // the crossbar is the longer pipe: lower
      case 'postin':
        return (P(k.post, 0.8, pan, 1, dl), goal(dl + 0.06));
      case 'barin':
        return (P(k.post, 0.8, pan, 0.84, dl), goal(dl + 0.06));
      case 'side':
        return (P(k.mesh, 0.6, pan, 1.3, dl), sad(dl, 0.8));
      case 'high':
        return (P(k.boards, 1, pan, vr(0.05), dl + 0.15), sad(dl, 0.7)); // over the net and into the end glass
      case 'wide':
        return void sad(dl, 0.7);
      case 'around':
      case 'bottle':
      case 'top':
      case 'dangle':
      case 'snipe':
      case 'wrong':
      case 'clean':
        return goal(dl);
      case 'pop':
        return void P('bottle', 1, pan, 1, dl);
      case 'clat':
        return void P('clat', 1, pan, 1, dl);
      case 'bite':
        return void P('ooh' + k.crowd, cv, 0, vr(0.04), dl);
      case 'yell':
        return void P('yell' + a, cv * (k.crowd == 'B' ? 1.3 : 1), pan, vr(0.03), dl); // a: which of the four. In a small barn he is nearer
    }
  }
  Object.assign(SYN, { Mixer, fire, GAIN });

  if (typeof module != 'undefined' && module.exports) return void (module.exports = SYN);
  // ------------------------------------------------------------------ as a worker: make what is asked for and hand it back
  if (typeof document == 'undefined') {
    G.onmessage = (e) => {
      const t = performance.now();
      for (const name of e.data) {
        const x = make(name);
        G.postMessage({ name, x }, [x.buffer]);
      }
      G.postMessage({ done: true, ms: Math.round(performance.now() - t) });
    };
    G.postMessage({ hello: true }); // up and running
    return;
  }
  G.DANGLESYN = SYN;
  const word = /\bsound-(\d)\b/.exec(location.hash) || [0, '1']; // (the usual set unless a test link names another)
  if (!word || G.DANGLE_AUDITION) return; // (the listening page brings this file in for the synthesiser and mixer only)

  // ------------------------------------------------------------------ the game side
  const set = SETS[word[1]] || SETS[1],
    AC = G.AudioContext || G.webkitAudioContext,
    E = (G.DANGLESND = { set: +word[1], ms: 0, bytes: 0, how: '', log: G.SNDLOG || null, rink: () => null, ready: Promise.resolve() });
  if (!AC) return;
  // One AudioContext for the whole page: the music player's if it has made one (DANGLE.audio), otherwise ours, left there for it to use.
  // It is made when the buffers are ready, behind the loader; until then the made sounds wait as plain arrays.
  let ctx = null,
    Mx = null;
  const wait = {},
    t0 = performance.now(),
    names = setBuffers(set).filter((n) => !(G.DANGLEREAL || []).includes(n)), // not the ones a recorded clip stands in for (rink.js)
    src = document.currentScript && document.currentScript.src,
    rinks = [],
    LOG = E.log;
  const took = (x, name) => {
    wait[name] = x;
    E.bytes += x.length * 4;
  };
  // on the page itself, a sound at a time with a breath between (used when a worker is not allowed)
  const here = async (left) => {
    E.how = 'page';
    let last = performance.now();
    for (const name of left) {
      const t = performance.now();
      took(make(name), name);
      E.work = (E.work || 0) + performance.now() - t;
      E.longest = Math.max(E.longest || 0, performance.now() - t);
      if (performance.now() - last > 30) {
        await new Promise((r) => setTimeout(r, 0)); // a breath, so the loader keeps turning
        last = performance.now();
      }
    }
  };
  // E.up: the worker is running (or there will be none). The page holds the rink's build for it, a few hundredths of a second, so that the making
  // runs beside the build on another core instead of after it.
  let isUp;
  E.up = new Promise((r) => (isUp = r));
  setTimeout(isUp, 400);
  const worker = () =>
    new Promise((ok, no) => {
      if (/\bsoundpage\b/.test(location.hash) || !G.Worker || !src) return (isUp(), no());
      let w;
      try {
        w = new Worker(src);
      } catch (e) {
        return (isUp(), no());
      }
      const stop = () => (isUp(), w.terminate(), no()),
        tm = setTimeout(stop, 6000); // (a worker that is refused says so at once; this is only for one that never answers at all)
      w.onerror = stop;
      w.onmessage = (e) => {
        clearTimeout(tm);
        if (e.data.hello) return void (isUp(), (E.hello = Math.round(performance.now() - t0)));
        if (e.data.done) {
          w.terminate();
          E.how = 'worker';
          E.work = e.data.ms; // how long the making itself took, on its own thread
          return ok();
        }
        took(e.data.x, e.data.name);
      };
      w.postMessage(names);
    });
  let crowdL, edgeL, silent;
  E.ready = worker()
    .catch(() => here(names.filter((n) => !wait[n])))
    .catch(() => {})
    .then(() => {
      try {
        const D = G.DANGLE || {};
        E.shared = !!D.audio; // someone (the music) had made one already
        ctx = D.audio || new AC();
        D.audio = ctx;
        E.ctx = ctx;
        E.mixer = Mx = Mixer(ctx);
        D.audioOut = Mx.out; // anything joined here goes through the same limiter
        for (const n in wait) (Mx.put(n, wait[n]), delete wait[n]);
        crowdL = Mx.loop();
        edgeL = Mx.loop();
        silent = ctx.createBuffer(1, 1, SR);
      } catch (e) {
        ctx = null;
      }
      E.ms = Math.round(performance.now() - t0);
    });

  // ---- loops and the clock that looks after them (five times a second, never per frame)
  let running = false, // the phone has let sound start
    live = null, // the rink on show
    pendGo = 0,
    strideSrc = [];
  const kit = (r) => set[r.host.era] || set.modern,
    panOf = (S) => clamp((S.px - S.bx) * 0.3, -0.5, 0.5);
  // a rush has begun (a tap, a look or hand switched between shots): the blade meets the puck when the picture says so
  const begin = (r, S) => {
    if (r.run == S.run) return;
    r.run = S.run;
    r.wait = false;
    if (!(S.pre > 0)) return;
    const k = kit(r);
    LOG && LOG.push([performance.now(), r.host.era, 'pick', S.pre]);
    // somebody yells once every two or three rushes, somewhere on the way to the blue line (never near a result)
    if (k.yell && --r.yn <= 0) {
      r.yn = vr(1) > 1 ? 3 : 2;
      r.yat = 23 + vr(1) * 2; // how far out he is when it comes: 23 to 27 m from the goal line, never the same place
    }
    fire(Mx, k, 'pick', 0, 0, S.pre);
  };
  const tick = () => {
    if (!running || !ctx || document.hidden || (G.DANGLE || 0).soundOff) return;
    live = null;
    for (const r of rinks) if (r.host.on) live = r;
    const r = live;
    if (!r) return;
    const S = r.S,
      k = kit(r),
      now = ctx.currentTime,
      st = r.aux();
    if (st != st) return; // the run-through out of sight
    crowdL.set('amb' + k.crowd);
    edgeL.set('edge');
    const home = !S.user || S.mode != 'play',
      play = !home && !S.wait;
    if (!home) begin(r, S);
    // the building: a murmur that swells as you close in, holds through the result, and settles between shots
    const close = 1 - clamp((S.bz - 4) / 24, 0, 1),
      c = home ? 0.3 : S.wait ? 0.42 : S.phase == 'skate' ? mix(0.4, 1, close * close) : 0.8;
    crowdL.to(k.cv * c, 0.4);
    // blades: a hiss that follows the carve
    edgeL.to(play && S.phase == 'skate' && !(S.pre > 0) ? k.sv * clamp(S.v / 9, 0, 1) * (0.1 + 0.9 * clamp(Math.abs(S.lat) / 6.5, 0, 1)) : 0, 0.08);
    // the one voice: before the blue line, so it is over before anything can be decided (a shot is not taken until the puck is across)
    if (r.yat && play && S.phase == 'skate' && !(S.pre > 0) && S.bz < r.yat && S.bz > 21) {
      r.yat = 0;
      r.yk = (r.yk % 4) + 1 + (vr(1) > 1.5 ? 1 : 0); // not the same shout twice running
      r.yk = ((r.yk - 1) % 4) + 1;
      LOG && LOG.push([performance.now(), r.host.era, 'yell', r.yk, S.bz]);
      fire(Mx, k, 'yell', r.yk, vr(1) > 1 ? 0.5 : -0.5, 0.02);
    } else if (r.yat && S.bz <= 21) r.yat = 0;
    // strides: the next push of each leg is put on the audio clock ahead of time, from where the legs are now
    // (a new push only starts well out from the goalie, as in skate(): STR.g0, g1. Nearer in the legs have gone quiet and so do the scrapes)
    const push = S.go * smooth(12.4, 13.4, S.bz - r.gl.z);
    if (play && S.phase == 'skate' && push > 0.06) {
      const w = mix(7.4, 5.7, smooth(3, 8, S.v)); // how fast the legs turn (as in skate())
      for (let leg = 0; leg < 2; leg++) {
        const c0 = (((st / PI2 + leg * 0.5) % 1) + 1) % 1,
          dt = ((((0.27 - c0) % 1) + 1) % 1) * (PI2 / w); // until this leg starts to push
        if (dt < 0.2 && now + dt > r.sn[leg] + 0.3) {
          r.sn[leg] = now + dt;
          LOG && LOG.push([performance.now() + dt * 1000, r.host.era, 'stride', leg]);
          fire(Mx, k, 'stride', push, (leg ? -0.2 : 0.2) * S.hand, dt);
          strideSrc[leg] = Mx.V[Mx.V.length - 1];
        }
      }
    }
  };
  E.kit = () => live && kit(live);
  E.crowd = (v, tau) => live && crowdL && crowdL.to(kit(live).cv * v, tau);
  // what the game calls
  E.rink = (host, S, gl, aux) => {
    const r = { host, S, gl, aux, run: -1, wait: false, sn: [0, 0], tap: 0, yn: 2, yat: 0, yk: 0 };
    rinks.push(r);
    const call = (n, a, b) => {
      const st = aux();
      if (!host.on || !S.user || st != st) return; // only the rink on show, only a real rush
      if ((G.DANGLE || 0).soundOff) return; // the Sound switch is off: nothing is even lined up
      LOG && LOG.push([performance.now(), host.era, n, a, S.t]);
      if (n == 'go') {
        if (!running) pendGo = performance.now();
        else begin(r, S);
        return;
      }
      if (!running || !ctx || (G.DANGLE || 0).soundOff) return;
      const k = kit(r);
      if (n == 'tap') {
        const t = ctx.currentTime;
        if (t - r.tap < 0.03) return;
        r.tap = t;
      } else if (n == 'shot' || n == 'back') {
        // (a, b) = how high, and how long the wind-up is: it sounds as the puck leaves
        for (const e of strideSrc) if (e) e.v.gain.setTargetAtTime(0, ctx.currentTime, 0.01); // no stride after he has stopped pushing
        return void fire(Mx, k, n, clamp(a, 0, 1), panOf(S), b || 0);
      }
      fire(Mx, k, n, a || 0, panOf(S), 0);
    };
    if (!G.SNDTIME) return call;
    // for the checks only (soundcost.py): how long each call holds the game up
    return (n, a, b) => {
      const t = performance.now();
      call(n, a, b);
      G.SNDTIME.push([n, performance.now() - t, host.era]);
    };
  };
  // ---- the first tap lets sound start (a phone will not play anything before one). Every later tap only checks.
  const unlock = () => {
    if (!ctx || (G.DANGLE || 0).soundOff) return; // the Sound switch is off
    if (ctx.state == 'running') {
      // already going (the music woke it, or a browser that lets a page play straight away)
      if (!running) {
        running = true;
        E.unlocked = E.unlocked || Math.round(performance.now());
        tick();
      }
      return;
    }
    const s = ctx.createBufferSource();
    s.buffer = silent;
    s.connect(ctx.destination);
    s.start(0);
    const p = ctx.resume();
    if (p && p.then)
      p.then(() => {
        if (running || ctx.state != 'running') return;
        running = true;
        E.unlocked = Math.round(performance.now());
        tick();
        // the tap that let sound start may also have started the rush: what it missed is caught up
        if (performance.now() - pendGo < 900 && live) begin(live, live.S);
      }).catch(() => {});
  };
  for (const t of ['touchend', 'pointerup', 'click', 'keydown', 'mousedown', 'pointerdown']) G.addEventListener(t, unlock, true);
  // belt and braces: if the phone's sound is going and this side has not noticed (woken by the music, or back from behind another app), notice now and not
  // only at the next touch
  setInterval(() => {
    if (!running && ctx && ctx.state == 'running' && !document.hidden && !(G.DANGLE || 0).soundOff) {
      running = true;
      E.unlocked = E.unlocked || Math.round(performance.now());
      E.healed = (E.healed || 0) + 1;
    }
    tick();
  }, 200);
  // out of sight, out of hearing
  document.addEventListener('visibilitychange', () => {
    if (!ctx) return;
    if (document.hidden) ((running = false), ctx.suspend && ctx.suspend());
    else if (E.unlocked && !(G.DANGLE || 0).soundOff) {
      const p = ctx.resume();
      p && p.then && p.then(() => (running = ctx.state == 'running')).catch(() => {});
    }
  });
  E.state = () => ({ running, healed: E.healed || 0, how: E.how, unlocked: E.unlocked || 0, state: ctx && ctx.state, voices: Mx ? Mx.V.length : 0, crowd: crowdL ? crowdL.name : '', live: live && live.host.era, kit: live && kit(live) });
})(typeof window != 'undefined' ? window : typeof self != 'undefined' ? self : globalThis);
