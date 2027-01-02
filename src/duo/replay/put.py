# The replay after a goal and after a save he holds: put into the built game (called by build.py once both rinks and the page are written, before the build gets its name).
# What is recorded, how it is cut and from where it is seen: RP below. The skater himself: replay/body.js (made in /home/claude/replay, see READY.txt there).
import re,shutil,subprocess
RP=r'''
  // ---------- replays ----------
  // While you come in and shoot, where everything of his, the puck and the net stands is noted frame by frame (numbers only). Once it is over, that is shown again, slower, from another
  // place; of you only the legs, the stick and the gloves are ever in the picture (there is no more of you than that). It lies over the wait for the next shot: a tap is the same tap as ever, and cuts it short.
  const RP = { on: false, K: 320, last: -1, ph: '', n: 0, clock: 0, hit: -1, off: -1, kind: '', L: null, wait: 0, ran: 0, count: 0, cam: V(), look: V() };
  const netKid = (o) => { for (let p = o; p; p = p.parent) if (p === net) return true; return false; };
  function rpList() {
    const L = [],
      A = [],
      X = [], // (placed by hand: their whole matrix is kept)
      J = [], // (his pads, gloves and arms are one shape each, moved by numbers of their own)
      had = new Set(),
      not = new Set([sleeves, crowd, stands, cam, halo, TR, trM, snowM, skidM, bank, crumb, ...plumes]),
      walk = (o, own) => {
        if (not.has(o)) return;
        const mine = own || o === net || o === G || o === suit || o === rig || o === lower;
        if (o.matrixAutoUpdate) L.push(o);
        else if (mine && o !== net && !netKid(o)) X.push(o);
        if (o.pose) J.push(o);
        if (mine && o.geometry)
          for (const n of ['position', 'normal']) {
            const a = o.geometry.attributes[n];
            if (a && a.isBufferAttribute && !had.has(a) && a.array instanceof Float32Array) had.add(a), A.push({ a, v: a.version, s: [], at: new Int16Array(RP.K).fill(-1), was: null });
          }
        for (const c of o.children) walk(c, mine);
      };
    walk(scene, false);
    RP.L = L;
    RP.J = J;
    RP.X = X;
    RP.E = new Float32Array(RP.K * X.length * 16);
    RP.A = A;
    RP.D = new Float32Array(RP.K * L.length * 10);
    RP.B = new Uint8Array(RP.K * L.length);
    RP.T = new Float64Array(RP.K);
    RP.M = new Float32Array(RP.K);
    RP.F = new Float32Array(RP.K);
    RP.now = { x: new Float32Array(X.length * 16), d: new Float32Array(L.length * 10), b: new Uint8Array(L.length) };
  }
  const rpKeep = (D, B, o0, b0) => {
    for (let i = 0, k = o0; i < RP.L.length; i++, k += 10) {
      const { position: p, quaternion: q, scale: s, visible } = RP.L[i];
      D[k] = p.x; D[k + 1] = p.y; D[k + 2] = p.z;
      D[k + 3] = q.x; D[k + 4] = q.y; D[k + 5] = q.z; D[k + 6] = q.w;
      D[k + 7] = s.x; D[k + 8] = s.y; D[k + 9] = s.z;
      B[b0 + i] = visible ? 1 : 0;
    }
  };
  const rpKeepX = (E, o0) => {
    for (let i = 0; i < RP.X.length; i++) RP.X[i].matrix.toArray(E, o0 + i * 16);
  };
  // what was heard in the rush, and when: the replay gives it back at its own pace (each look from the side brings back what belongs to it)
  const HEARD = [];
  host.heard = (n, a, w) => {
    if (!S.user || RP.on || n == 'go') return;
    HEARD.push({ t: RP.clock + (n == 'shot' || n == 'back' ? w || 0 : 0), n, a: a || 0 });
    if (HEARD.length > 90) HEARD.shift();
  };
  function rpHear(a, b, v) {
    const f = window.DANGLE?.rps;
    if (!f) return;
    f('pace', v);
    for (const e of HEARD) if (e.t > a && e.t <= b) f('ev', v, e);
    if (RP.hit > a && RP.hit <= b) f('hit', v, RP.kind);
  }
  function rpNote(dt) {
    RP.clock += dt;
    if (RP.no) return; // (a device that showed it cannot do it: see rpFrame)
    if (trying || !S.user || S.mode != 'play' || S.wait || S.bz - gl.z > 27 || (RP.hit >= 0 && RP.clock - RP.hit > 0.95)) return;
    if (!RP.L) rpList();
    // some 60 looks a second are kept, whatever the screen does (one that draws 120 filled the store in two seconds, and the dangles before that were gone); always the ones where something begins
    if (RP.n && RP.clock - RP.last < 0.0125 && S.phase == RP.ph) return;
    RP.last = RP.clock;
    RP.ph = S.phase;
    const i = RP.n % RP.K,
      N = RP.L.length;
    rpKeep(RP.D, RP.B, i * N * 10, i * N);
    rpKeepX(RP.E, i * RP.X.length * 16);
    for (const e of RP.A) {
      if (e.a.version != e.v || !e.was) {
        // (this shape has changed since the last look: a copy of it, into a slot of its own)
        e.v = e.a.version;
        if (i || e.v0 !== e.v || !e.s[0]) (e.s[i] ||= new Float32Array(e.a.array.length)).set(e.a.array);
        if (!i) e.v0 = e.v;
        e.at[i] = i;
        e.was = true;
      } else e.at[i] = RP.n ? e.at[(RP.n - 1) % RP.K] : -1;
    }
    RP.T[i] = RP.clock;
    RP.M[i] = S.lamp;
    RP.F[i] = S.fk > 0 ? FAKE - S.fk + 1.001 + Math.round(clamp(S.fa || 0, -1, 1)) + (gl.bite > 0 ? 3 : 0) : 0; // (a fake shot: how far into it, and the side it is thrown at, 3 more once the goalie goes for it; 0: none)
    RP.n++;
    if (RP.off < 0 && S.phase == 'shot' && S.shot && !(S.shot.w > 0)) RP.off = RP.clock;
    // as the shot goes: how late he is on it, and is it going where a move has left him open? (RP.sf: the rush this was noted for)
    if (S.phase == 'shot' && RP.hit < 0 && !RP.sf) { RP.sf = 1; RP.sl = gl.late; RP.so = gl.bite > 0 && gl.dir * gl.sx < 0; }
    else if (S.phase == 'skate') RP.sf = 0;
    if (RP.hit < 0 && (S.phase == 'goal' || S.phase == 'save' || S.phase == 'miss')) {
      RP.hit = RP.clock;
      RP.kind = S.phase;
      RP.side = Math.sign(outX(S.px, S.pz)) || 1;
      // one of the best saves: beaten on paper (late on a shot that was placed, or sold the other way), and he still got across to it
      const far = Math.abs(S.px - gl.x);
      RP.best = S.phase == 'save' && !!RP.sf && ((RP.sl > 0.6 && (far > 0.4 || (gl.caught && far > 0.25))) || (RP.so && far > 0.6));
    }
  }
  const rpJoin = () => {
    for (const o of [G, suit, rig, lower]) o.updateMatrixWorld(true);
    for (const o of RP.J) o.pose();
  };
  const rpSame = (a, b) => { for (let i = 0; i < a.length; i++) if (a[i] !== b[i]) return false; return true; };
  const rpQ = [new T.Quaternion(), new T.Quaternion()];
  function rpShow(t) {
    const first = Math.max(0, RP.n - RP.K);
    let j = first;
    while (j < RP.n - 2 && RP.T[(j + 1) % RP.K] <= t) j++;
    const a = j % RP.K,
      b = (j + 1) % RP.K,
      u = clamp((t - RP.T[a]) / Math.max(1e-4, RP.T[b] - RP.T[a]), 0, 1),
      N = RP.L.length,
      D = RP.D;
    for (let i = 0, k = a * N * 10, l = b * N * 10; i < N; i++, k += 10, l += 10) {
      const o = RP.L[i];
      o.position.set(mix(D[k], D[l], u), mix(D[k + 1], D[l + 1], u), mix(D[k + 2], D[l + 2], u));
      o.quaternion.copy(rpQ[0].set(D[k + 3], D[k + 4], D[k + 5], D[k + 6]).slerp(rpQ[1].set(D[l + 3], D[l + 4], D[l + 5], D[l + 6]), u));
      o.scale.set(mix(D[k + 7], D[l + 7], u), mix(D[k + 8], D[l + 8], u), mix(D[k + 9], D[l + 9], u));
      o.visible = !!RP.B[a * N + i];
    }
    {
      const n = RP.X.length * 16,
        E = RP.E;
      for (let i = 0; i < RP.X.length; i++) {
        const m = RP.X[i].matrix.elements;
        for (let k = 0, p = a * n + i * 16, q = b * n + i * 16; k < 16; k++, p++, q++) m[k] = E[p] + (E[q] - E[p]) * u;
        RP.X[i].matrixWorldNeedsUpdate = true;
      }
    }
    rpJoin();
    for (const e of RP.A) {
      const p = e.s[e.at[a]],
        q = e.s[e.at[b]] || p;
      if (!p || (p === q && e.last === p)) continue;
      const r = e.a.array;
      if (p === q && rpSame(r, p)) { e.last = p; continue; }
      if (p === q) r.set(p);
      else for (let i = 0; i < r.length; i++) r[i] = p[i] + (q[i] - p[i]) * u;
      e.last = p === q ? p : null;
      e.a.needsUpdate = true;
    }
    return mix(RP.M[a], RP.M[b], u);
  }
  // the rest of him: made at the first replay, set after everything else has been put in its place (body.js)
  // ---- made ready ahead. What a replay needs besides the game (the man, the other half of the building, their paints, pictures and shapes) used to be made when the first replay began: 7 MB and up to ten shader programs in
  // one picture. It is one job now, in steps of a few thousandths of a second: rpWork does as many as fit in the time it is given. It runs while the opening screen stands (also for the rink behind it), and what is
  // still missing is made up in the wait after a shot, before the replay (rpFrame); the replay comes when it is done. A step that gives 1 ends the turn: the next one needs a picture in between, or is long by itself.
  const rpAll = (g) => {
    let r;
    while (!(r = g.next()).done);
    return r.value;
  };
  const rpMake = () => (RP.body ||= window.DANGLEBODYBY ? rpAll((RP.manJob ||= DANGLEBODYBY(T, '@@ERA@@', rpKit()))) : DANGLEBODY(T, '@@ERA@@', rpKit()));
  const rpKit = () => ({ lit, ink, legInk, LU, jersey, canvasTex: rpTex, col: { INK, RED, DKRED, CREAM, GOLD, PANT } });
  // a painted picture that goes over to the graphics side in strips of half a megabyte: an empty one of its size first, then it is painted, then strip after strip, the smaller copies of it last
  function rpTex(w, h, f) {
    const t = new T.FramebufferTexture(w, h);
    t.minFilter = T.LinearMipmapLinearFilter;
    t.magFilter = T.LinearFilter;
    t.colorSpace = T.SRGBColorSpace;
    t.anisotropy = Math.min(8, R.capabilities.getMaxAnisotropy());
    (RP.texJobs ||= []).push(
      (function* () {
        const a = document.createElement('canvas'),
          b = document.createElement('canvas'),
          n = Math.max(1, Math.round((w * h) / 131072)),
          q = h / n,
          at = new T.Vector2();
        a.width = b.width = w;
        a.height = h;
        b.height = q;
        f(a.getContext('2d', { willReadFrequently: true }), w, h);
        yield 1;
        const x = b.getContext('2d', { willReadFrequently: true }),
          s = new T.Texture(b);
        x.globalCompositeOperation = 'copy';
        for (let i = 0; i < n; i++) {
          x.drawImage(a, 0, h - (i + 1) * q, w, q, 0, 0, w, q);
          t.generateMipmaps = i == n - 1;
          R.copyTextureToTexture(at.set(0, i * q), s, t);
          t.generateMipmaps = false;
          yield 1;
        }
        a.width = a.height = b.width = b.height = 0;
      })(),
    );
    return t;
  }
  // a paint's program: asked for now, looked at again until the browser says it is there (where it can say so; else it is there at once)
  function* rpProg(o, to = null) {
    const m = o.material,
      two = m.transparent && m.side === T.DoubleSide && !m.forceSinglePass; // (a clear paint seen from both sides is two programs: one after the other, too)
    for (const side of two ? [T.BackSide, T.FrontSide] : [m.side]) {
      const was = R.getRenderTarget();
      if (two) (m.side = side), (m.needsUpdate = true);
      R.setRenderTarget(to);
      R.compile(o, cam, scene);
      window.DANGLEBUSY = performance.now() + 1000; // (the pace judge: a program being made is not the picture's fault)
      R.setRenderTarget(was);
      if (two) (m.side = T.DoubleSide), (m.needsUpdate = true);
      yield 1;
      const t = performance.now();
      while (performance.now() - t < 4000 && R.properties.get(m).currentProgram?.isReady?.() === false) yield 1;
    }
  }
  // Drawn once where nobody sees it, a kilometre under the ice, in an ordinary picture: its points are handed over (at most about a megabyte at a time) and the graphics side has met paint and shape together.
  // Behind the other rink nothing is drawn: there it is a picture of its own with nothing else in it, on the eight dots this rink has left.
  function* rpOnce(L) {
    const had = (RP.had ||= new WeakSet()),
      show = function* (o, g, m) {
        const q = o.isPoints ? new T.Points(g, m) : new T.Mesh(g, m);
        q.position.y = -1000;
        q.frustumCulled = false;
        q.receiveShadow = o.receiveShadow;
        q.castShadow = g === o.geometry && o.castShadow;
        q.customDepthMaterial = o.customDepthMaterial;
        q.layers.set(1);
        q.onAfterRender = () => (q.visible = false);
        scene.add(q);
        if (!host.on) {
          const L_ = scene.children.filter((c) => c.visible && !c.isLight && c !== q),
            k = cam.layers.mask;
          for (const c of L_) c.visible = false;
          cam.layers.enable(1);
          R.setRenderTarget(null);
          R.shadowMap.needsUpdate = q.castShadow;
          R.render(scene, cam);
          cam.layers.mask = k;
          for (const c of L_) c.visible = true;
          if (q.castShadow && sun.shadow.map) (sun.shadow.map.dispose(), (sun.shadow.map = null));
        }
        for (let n = 0; q.visible && n < 90; n++) yield 1;
        q.visible = false;
        scene.remove(q);
      };
    for (const o of L) {
      const g = o.geometry,
        all = Object.entries(g.attributes);
      let part = [],
        size = 0;
      const send = function* () {
        if (!part.length) return;
        const p = new T.BufferGeometry();
        for (const [k, a] of part) (p.setAttribute(k, a), had.add(a));
        p.setDrawRange(0, 0);
        part = [];
        size = 0;
        yield* show(o, p, o.material);
      };
      if (all.reduce((n, [, a]) => n + (had.has(a) || !a.array ? 0 : a.array.byteLength), 0) > 9e5)
        for (const e of all) {
          const a = e[1];
          if (had.has(a) || !a.array) continue;
          if (size + a.array.byteLength > 7e5) yield* send();
          part.push(e);
          size += a.array.byteLength;
        }
      yield* send();
      for (const [, a] of all) had.add(a);
      yield* show(o, g, o.material);
    }
  }
  const rpGood = (m) => {
    const p = R.properties.get(m).currentProgram, g = R.getContext();
    return !!p && !!g.getProgramParameter(p.program, g.LINK_STATUS);
  };
  function* rpStore() {
    if (!RP.L) rpList();
    yield 1;
    for (const e of RP.A) {
      const n = e.a.array.length;
      if (e.s[0]) continue; // (a rush came first)
      if (e.a.version > 12) {
        // (it has changed all through the run-through behind the loading screen: it will in play)
        const all = new Float32Array(n * RP.K);
        for (let i = 0; i < RP.K; i++) e.s[i] = all.subarray(i * n, i * n + n);
      } else e.s[0] = new Float32Array(n);
      e.s[0].set(e.a.array);
      e.v0 = e.a.version;
      yield;
    }
    yield 1;
  }
  function* rpJob() {
    while (!window.DANGLEBODY) yield 1; // (body.js comes in its own time)
    if (!RP.far) yield* (RP.farJob ||= rpFarBy());
    yield 1;
    if (!RP.body) RP.body = window.DANGLEBODYBY ? yield* (RP.manJob ||= DANGLEBODYBY(T, '@@ERA@@', rpKit())) : DANGLEBODY(T, '@@ERA@@', rpKit());
    yield 1;
    for (const j of RP.texJobs || []) yield* j;
    const B = RP.body,
      like = (o, m, r) => Object.assign(new T.Mesh(o.geometry, m), { receiveShadow: r });
    if (B.ahead) B.ahead(rpArgs(1));
    yield 1;
    const L = [];
    rpMats();
    if (RP.mats) L.push(like(ice, RP.mats[1], false), like(shade, RP.mats[3], true));
    rpTrail(0);
    B.group.traverse((o) => o.material && o.geometry && L.push(o));
    for (const o of [...lower.children, mitts]) if (o.pose) for (const c of o.children) L.push(like(c, c.material, true));
    L.push(RP.tr);
    for (const o of L) yield* rpProg(o);
    if (RP.mats && !(rpGood(RP.mats[1]) && rpGood(RP.mats[3]))) L.splice(0, 2), (RP.mats = null); // (this driver did not take them: the plain ones then)
    for (const o of L)
      if (o.customDepthMaterial && !o.customDepthMaterial.uniforms) {
        const d = o.customDepthMaterial;
        d.side = T.BackSide; // (as the shadow pass sets it)
        const q = sun.shadow.map || new T.WebGLRenderTarget(1, 1);
        yield* rpProg(new T.Mesh(o.geometry, d), q);
      }
    yield* rpOnce(L);
    // (of the building only the lists of triangles are new)
    for (const o of [...RP.far.children, ...RP.nearG.map((e) => ({ isMesh: 1, geometry: e[2] }))]) if (o.isMesh && !o.isInstancedMesh && o.geometry.index) for (const [, a] of Object.entries(o.geometry.attributes)) RP.had.add(a);
    yield* rpOnce([...RP.far.children.filter((o) => o.isMesh && !o.isInstancedMesh && o !== RP.farIce), ...RP.nearG.map((e) => new T.Mesh(e[2], e[0].material))]);
    RP.ready = true;
  }
  // does some of it; true when there is nothing left to do
  RP.thumb = -1e9;
  for (const k of ['pointerdown', 'pointerup', 'keydown']) addEventListener(k, () => (RP.thumb = performance.now()), { capture: true, passive: true });
  function rpWork(ms) {
    if (RP.ready) return true;
    const t = performance.now(),
      j = (RP.job ||= rpJob());
    try {
      for (;;) {
        const r = j.next();
        if (r.done) return (RP.ready = true);
        if (r.value === 1 || performance.now() - t > ms) return false;
      }
    } catch (e) {
      RP.ready = true; // (then it is all made when it is needed, as it used to be)
      console.warn(e);
      return true;
    }
  }
  // A made-up rush: one pose carried up the ice, a puck that goes from side to side and into the net. Nothing of it is ever seen. Read through once in a quiet moment, it has the browser translate all that works out his
  // moves, so that the first real replay does not pay for it (half of its work, and the longest stretches).
  const rpMade = () => {
    const P = [0,0,[0.455,0.126,1.168,0.787,0.897,-0.403,-0.872,0.875,0.245,-0.014,0.791,0.064],[0.118,0.456,1.169,0.75,0.915,-0.433,-1.006,0.736,-0.186,0.011,0.845,0.154],[-0.774,0.117,1.08,0.991,0.619,0.643,0.445,-1.175,0.446,-0.213,0.647,-0.129],[-1.053,-0.198,0.794,0.627,0.636,0.99,0.526,-1.155,0.409,-0.24,0.633,-0.019],[0.673,0.793,-0.36,0.129,0.317,0.94,0.859,-0.678,0.111,0.51,0.475,0.308],[0.113,1.063,-0.259,0.418,0.173,0.892,0.993,-0.21,-0.425,0.107,0.552,0.343],[1.1,-0.154,0.274,0.136,1.03,0.034,-0.263,0,1.058,0.419,0,0.0],[0.977,-0.492,-0.334,0.424,0.939,-0.145,0.352,0,1.032,-0.062,0,0.22],[0.566,0.013,-0.824,-0.026,1,-0.002,0.824,0.022,0.566,1.202,0.004,-1.008],0,[-0.686,0.219,-0.694,0.194,0.974,0.115,-0.701,0.055,0.711,1.022,0.054,-0.842]],
      S_ = [];
    for (let i = 0; i < 200; i++) {
      const t = i / 54, z = Math.max(3.4, 26 - 7.2 * t), k = clamp((t - 2.9) / 0.35, 0, 1), w = Math.sin(t * 5.2) * 0.55 - 0.5;
      S_.push({ t, m: P.map((a, n) => {
        if (!a) return [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1];
        const g = n == 10, x = a[9] + (n == 10 || n == 12 ? w : 0), y = a[10] + (g ? 0.5 * k : 0), q = a[11] + z;
        return [a[0], a[1], a[2], 0, a[3], a[4], a[5], 0, a[6], a[7], a[8], 0, g ? mix(x, 0.5, k) : x, y, g ? mix(q, -0.5, k) : q, 1];
      }) });
    }
    return { S_, names: ['gear', 'lower', 'th', 'tc', 'lh', 'lc', 'cR', 'cL', 'aR', 'aL', 'puck', 'gl', 'blade'], gk: S_.filter((_, i) => i % 2 == 0).map((s) => [s.t, 0, 1.2]), fakes: [], first: 0, off: 2.9, hit: 3.25, kind: 'goal', side: -1, hand: -1, joy: 0, lead: 0.4, soft: false, THIGH: 0.5, net: [0, 0, 0] };
  };
  async function rpAhead() {
    if (still || !host.idle || LITE[1]) return; // (no replays)
    if (SLOW.light) {
      if (typeof slimmed == 'undefined' || !slimmed) return; // (without apply_engine.py's note of when the lighter shapes are done: as before, at the first shot)
      await slimmed;
    }
    while (!RP.ready && !RP.no) {
      await host.idle();
      if (!window.DANGLEBODY) {
        await new Promise((r) => setTimeout(r, 500));
        continue;
      }
      if (host.on && S.user && !(S.wait && RP.done)) continue;
      RP.going = true; // (the rink behind waits for this second)
      rpWork(host.soon && host.soon() ? 2.5 : 6);
    }
    RP.going = false;
    if (RP.no || !RP.body || !RP.body.bake) return;
    const o = () => new T.Object3D(),
      g = rpMade(),
      leg = (s) => ({ s, a: o(), b: o(), c: o() }),
      x = { raw: g, rec: { n: 200, K: 999, hit: g.hit, off: g.off, kind: g.kind, T: g.S_.map((q) => q.t) }, legs: [leg(1), leg(-1)], lower: o(), gear: o(), gTop: { h: o(), c: o() }, gLow: { h: o(), c: o() }, hand: -1, THIGH: 0.5 };
    while (!window.DANGLEDRY) {
      await host.idle();
      if (!host.on || (S.user && !(S.wait && RP.done))) continue;
      if (RP.count) break; // (he has seen a real one by now)
      try {
        if (RP.body.bake(x, 6)) break;
      } catch (e) {
        break; // (it was only for practice)
      }
    }
    window.DANGLEDRY = 1;
  }
  function rpBody(t) {
    if (!window.DANGLEBODY) return;
    const B = rpMake();
    if (!B.group.parent) world.add(B.group);
    const x = rpArgs(),
      o = B.read(x);
    o.t = t;
    o.speed = 7;
    o.mood = t < RP.off - 0.12 ? 'dangle' : t < RP.hit + 0.12 ? 'shot' : RP.kind == 'goal' ? 'goal' : 'miss';
    o.look = (RP.eye ||= V());
    if (t < RP.off - 0.25 || t > RP.off + 0.05) puck.getWorldPosition(o.look);
    else net.getWorldPosition(o.look).y = 0.7;
    B.pose(o);
    B.aim(x);
  }
  // where it is watched from: a goal from behind the net or from the corner of the crease by turns, a save from in front of him
  function rpEye(k) {
    const m = RP.side;
    if (RP.view == 6) {
      const g = G.getWorldPosition(RP.p2 ||= V()),
        p = puck.getWorldPosition(RP.p1 ||= V());
      // from the corner the puck goes to: him, the puck on its way and the whole net side by side; then it closes in on the net with the puck
      const w = 0.25 * smooth(RP.off + 0.05, RP.hit + 0.10, RP.t), // (wide until it is in: him, the puck and the net together)
        a = legs[0].a.getWorldPosition(RP.p3 ||= V()),
        zs = clamp(a.z, 2.2, 6);
      RP.gx = RP.segT < 0.03 ? a.x * 0.4 : mix(RP.gx, mix(a.x * 0.4, clamp(p.x, -0.9, 0.9) * 0.9, w), 0.11);
      RP.cam.set(m * (6.0 - 1.9 * w), 2.0 - 0.3 * w, zs * 0.55 + 2.4 - 0.2 * w);
      RP.look.set(RP.gx, 0.78 - 0.06 * w, mix(zs * 0.74, 0.18, w) + 0.35);
      cam.fov = mix(72, 46, w);
    } else if (RP.view == 7) {
      // the dangle itself: from in front of him and a little to the side, going back with him, on his hands, the blade and the puck
      const p = puck.getWorldPosition(RP.p1 ||= V()),
        a = legs[0].a.getWorldPosition(RP.p2 ||= V()),
        b = legs[1].a.getWorldPosition(RP.p3 ||= V()),
        x = (a.x + b.x) / 2,
        first = RP.segT < 0.03,
        z = rpZ(RP.t); // (where the puck would be if he only skated: its pulls back and forth are seen as such)
      RP.gx = first ? mix(x, p.x, 0.30 - 0.16 * smooth(0.1, 0.55, p.z - z)) : mix(RP.gx, mix(x, p.x, 0.30 - 0.16 * smooth(0.1, 0.55, p.z - z)), 0.30);
      const b7 = rpWay(RP.t, (RP.w1 ||= {})), q7 = rpSide(RP.t, 0.7, 0.7); // (on the side where the puck lies: nothing of him is ever between it and the lens)
      const sm = rpSmall(RP.t); // (small quick work: closer to it, and lower)
      rpRound(b7, q7 + 0.42 * Math.tanh(q7 / 0.3), -mix(3.55 - 0.30 * k, 2.50, sm), q7 < 0 ? -1 : 1, mix(1.72 - 0.25 * k, 1.02, sm)); // (from a little above his hands: the ice is behind his feet, and the way of the puck lies open)
      rpFrameUp(mix(0.60, 0.63, sm), 0, mix(60 - 2 * k, 62, sm), 0.2, mix(0.58, 0.68, sm));
    } else if (RP.view == 8) {
      // the toe drag, in one take: low, out in front of him on the side of the blade, going back as fast as he comes on. The puck lies far out towards the lens, comes home on the toe past his front skate
      // and goes across; the camera follows him, not the puck, so the puck does the moving. It closes in while the time runs slowly
      const d = RP.dg, b = rpWay(RP.t, (RP.w1 ||= {})), u = smooth(d.a - 0.5, d.b - 0.05, RP.t), v = smooth(d.b - 0.16, d.b + 0.22, RP.t), w = smooth(d.b + 0.05, d.b + 0.4, RP.t), q = rpSide(RP.t, 0.16, 0.22);
      rpRound(b, d.s * mix(mix(1.65, 1.22, u), -0.12, v), -mix(mix(3.00, 2.48, u), 3.15, v), d.s, mix(mix(0.90, 0.54, u), 0.86, w));
      rpFrameUp(mix(0.58, 0.62, u), 0, mix(62, 60, u), 0.2, mix(0.70, 0.82, u));
    } else if (RP.view == 12) {
      // a fake shot the goalie has read: low in front of him, a little to the side of the blade, all of him in the picture: the load, the stop, and where he takes it
      const f = RP.fk, b = rpWay(RP.t, (RP.w1 ||= {})), sd = (S.hand > 0 ? -1 : 1) * (f.bh ? -1 : 1), u = smooth(f.t - 0.45, f.t + 0.25, RP.t), w = smooth(f.t + 0.25, f.t + 0.62, RP.t);
      rpRound(b, sd * mix(mix(1.25, 0.95, u), 0.35, w), -mix(mix(3.55, 3.15, u), 3.45, w), sd, mix(mix(0.95, 0.80, u), 1.05, w));
      rpFrameUp(0.60, 0, 58, 0.2, 0.66);
    } else if (RP.view == 9 || RP.view == 11) {
      // the shot, in one take from behind and above him on the side of his stick: puck, blade, all of him, the goalie and the net in one picture, he low in it, the net above. It glides along with him
      // until the puck is gone, then it slows down and turns on to the net; he glides on in the same picture
      const F9 = RP.view == 11, off9 = F9 ? RP.fk.t + 0.10 : RP.off, let9 = F9 ? 1e6 : RP.off, seeG = RP.fk && (F9 || RP.fk.one) ? smooth(RP.fk.t - 0.10, RP.fk.t + 0.16, RP.t) * (1 - smooth(RP.fk.t + 0.50, RP.fk.t + 0.75, RP.t)) : 0; // (11: a fake he falls for; the goalie comes into it as he sells it)
      const o = rpWay(off9, (RP.w5 ||= {})), b = rpWay(RP.t, (RP.w1 ||= {})), m1 = RP.bs || m, r = Math.max(1.2, Math.hypot(o.x, o.z)), nr = smooth(6.5, 2.5, r), d = mix(4.35, 4.9, nr), sc = F9 ? RP.fk.cam : RP.body && RP.body.shotcam && RP.body.shotcam(), H = sc ? sc.H : mix(3.55, 3.35, nr), D9 = sc ? sc.d : d; // (body.js has tried every side and height: from there puck, blade, hands and shaft lie open)
      if (!sc && RP.fiK !== RP.off + RP.hit) { // (so far round him that he and the net stand side by side)
        RP.fiK = RP.off + RP.hit;
        let f = 0.1;
        while (f < 0.85 && Math.atan2(r * Math.sin(f), d + r * Math.cos(f)) < 0.205) f += 0.01;
        RP.fi = f;
      }
      const e = Math.max(0, RP.t - let9), c = rpWay(Math.min(RP.t, let9) + 0.42 * e + 0.145 * (1 - Math.exp(-e / 0.25)), (RP.w2 ||= {})), th = (() => {
          const a0 = Math.atan2(o.x, o.z); let f = sc ? sc.fi : m1 * RP.fi; if (F9 || !RPSEE) return a0 + f;
          const an = (x, z, f) => { const X = x + Math.sin(a0 + f) * D9, Z = z + Math.cos(a0 + f) * D9, v = Math.atan2(RP.g9x - X, Z) - Math.atan2(x - X, Z - z); return Math.atan2(Math.sin(v), Math.cos(v)); };
          if (RP.g9K !== RP.off + RP.hit) (RP.g9K = RP.off + RP.hit), (RP.g9x = net.getWorldPosition(RP.v1 ||= V()).x), (RP.g9 = 0.27); // (so far apart they still fit into a tall picture)
          for (let k = 0; k < 8; k++) { const v = an(c.x, c.z, f), q = Math.abs(v) - RP.g9; if (q < 0.002) break; f += Math.sign(v) * q * (an(c.x, c.z, f + 0.05) > v ? -1 : 1) * 1.1; }
          return a0 + f;
        })(), w = F9 ? 0 : smooth(RP.off - 0.03, RP.hit + 0.10, RP.t), g = rpGoal();
      RP.cam.set(clamp(c.x + Math.sin(th) * D9, -12, 12), H, c.z + Math.cos(th) * D9);
      const A = (RP.v1 ||= V()).set(b.x, 0.72, b.z).sub(RP.cam), B = (RP.v2 ||= V()).set(g.x, g.y, g.z).sub(RP.cam), la = Math.hypot(A.x, A.z), lb = Math.hypot(B.x, B.z),
        aa = Math.atan2(A.x, -A.z), dab = Math.atan2(Math.sin(Math.atan2(B.x, -B.z) - aa), Math.cos(Math.atan2(B.x, -B.z) - aa)), fit = Math.min(1, Math.max(0.40, ((F9 || !RPSEE ? 0.50 : 0.60) - 1.02 / la) / Math.max(0.01, Math.abs(dab)))), /* (never so far over to the goalie that he himself is cut off) */ ab = aa + dab * mix(0.40, 1, Math.max((F9 || !RPSEE ? seeG : 1) * (fit - 0.40) / 0.60, F9 ? 0 : smooth(RP.off - 0.16, Math.max(RP.off + 0.06, Math.min(RP.hit, RP.off + 0.14)), RP.t))), /* (while he loads it is his picture: the net only comes into it as he lets go) */ ma = mix(1.02, 0.66, w) / la, mb = mix(F9 || !RPSEE ? 0.12 : 0.62, 0.75, w) / lb, gp = F9 || !RPSEE ? null : G.getWorldPosition(RP.v4 ||= V()).sub(RP.cam), lg = gp ? Math.hypot(gp.x, gp.z) : 1, ag = gp ? aa + Math.atan2(Math.sin(Math.atan2(gp.x, -gp.z) - aa), Math.cos(Math.atan2(gp.x, -gp.z) - aa)) : 0, mg = (0.62 / lg) * (1 - w), /* (the man in the net himself, pads and all, until the puck is on its way) */ lo = gp ? mix(Math.min(aa - ma, ab - mb, ag - mg), Math.min(aa - ma, ab - mb), w) : Math.min(aa - ma, ab - mb), hi = gp ? mix(Math.max(aa + ma, ab + mb, ag + mg), Math.max(aa + ma, ab + mb), w) : Math.max(aa + ma, ab + mb), // (room for the leg behind him and for the stick; the whole net once the puck is on its way)
        asp = Math.min(1, innerWidth / innerHeight), f0 = F9 ? 51 : mix(58, mix(46, 53, nr), w), need = 114.592 * Math.atan(Math.tan(Math.min(1.2, hi - lo) / 2) / asp), n = need - f0, // (he and the mouth of the net stay in the picture together, however he glides on)
        fw = f0 + (n > 3 ? n : n > -3 ? ((n + 3) * (n + 3)) / 12 : 0), fv = fw > 60 ? 60 + 8 * Math.tanh((fw - 60) / 8) : fw, hw = Math.atan(Math.tan(fv / 114.592) * asp), sl = Math.max(0.004, hw - (hi - lo) / 2), y = (lo + hi) / 2 + sl * Math.tanh((mix(aa, ab, mix(0.34, 0.70, w)) - (lo + hi) / 2) / sl),
        pt = mix(Math.atan2(A.y, la), Math.atan2(B.y, lb), mix(0.50, 0.72, w));
      RP.look.set(RP.cam.x + Math.sin(y) * Math.cos(pt) * 6, RP.cam.y + Math.sin(pt) * 6, RP.cam.z - Math.cos(y) * Math.cos(pt) * 6);
      cam.fov = fv;
    } else if (RP.view == 10) {
      // then him: he comes on, stops and is happy, whole in the picture
      const e = rpWay(RP.body && RP.body.till ? RP.body.till() : RP.hit + 1.3, (RP.w5 ||= {})), b = rpWay(RP.t, (RP.w1 ||= {}));
      if (RP.tnK !== RP.hit + RP.off) {
        RP.tnK = RP.hit + RP.off;
        const p = RP.body && RP.body.spot && RP.body.spot(); // (found by body.js: he turns to it as he stops)
        (RP.tnX = p ? p.x : e.x * 0.8), (RP.tnZ = p ? p.z : e.z - 4.1), (RP.tnD = p ? p.d : 4.2);
      }
      RP.cam.set(RP.tnX, 1.02, RP.tnZ);
      RP.look.set(mix(b.x, e.x, 0.12), mix(0.80, 1.08, smooth(0, 0.45, k)), mix(b.z, e.z, 0.12));
      const near = Math.hypot(b.x - RP.tnX, b.z - RP.tnZ);
      cam.fov = 2 * 57.296 * Math.atan(mix(0.545, 0.53, k) * Math.max(1, 4.25 / Math.max(2.4, near))); // (as he rolls nearer it opens up: all of him stays in it, arms and stick too)
    } else if (RP.view > 2) {
      // the dangle, down by the ice: the skates, the stick and the puck, with him waiting beyond. It rides along; sideways it takes its time, so the puck does the moving
      const p = puck.getWorldPosition(RP.p1 ||= V()),
        a = legs[0].a.getWorldPosition(RP.p2 ||= V()),
        b = legs[1].a.getWorldPosition(RP.p3 ||= V()),
        x = (a.x + b.x) / 2,
        z = p.z + 1.45, // (the feet come and go as he strides: the puck runs even)
        first = RP.segT < 0.03;
      RP.gx = first ? mix(x, p.x, 0.8) : mix(RP.gx, mix(x, p.x, 0.8), 0.25);
      RP.gz = first ? z : mix(RP.gz, z, 0.5);
      if (RP.view == 5) { RP.cam.set(clamp(x + m * (4.5 - 0.5 * k), -11.8, 11.8), 0.95 + 0.15 * k, RP.gz - 0.55); RP.look.set(mix(x, p.x, 0.3), 0.80, RP.gz - 0.42); cam.fov = 56 - 3 * k; }
      else if (RP.view == 3) { RP.cam.set(RP.gx + m * (0.95 - 0.25 * k), 0.34, RP.gz + 1.75); RP.look.set(RP.gx - m * 0.12, 0.36, RP.gz - 1.9); cam.fov = 46; }
      else { // he comes on: from low down in front of him and to the side; it goes back a little slower than he comes, so he grows
        const b = rpWay(RP.t, (RP.w1 ||= {})), q = rpSide(RP.t, 0.2, 0.2), d = mix(5.3, 3.5, k);
        RP.cam.set(clamp(b.x + m * d * 0.62, -11.5, 11.5), mix(0.62, 0.80, k), b.z - d * 0.78);
        rpFrameUp(0.78, 0, mix(46, 50, k), 0.2, 0.80);
      }
    } else if (RP.view == 0) {
      // over the bar from behind the net: the puck comes in under it, he comes on behind the goalie. Once it is in the camera leaves the net and goes over to him, down to his height, as he stops
      const b = rpWay(RP.t, (RP.w1 ||= {})), e = rpWay(RP.hit + 1.3, (RP.w5 ||= {})), l = smooth(RP.off + 0.1, RP.hit + 0.1, RP.t), w = smooth(RP.hit + 0.10, RP.hit + 0.72, RP.t), q = clamp(b.x, -3, 3),
        dx = -0.22 * clamp(e.x, -3, 3) - e.x, dz = -3 - e.z, r = Math.hypot(dx, dz) || 1, f = Math.min(1, 4.1 / r), X = e.x + dx * f, Z = e.z + dz * f, over = smooth(1.7, 1.0, Math.abs(X)) * smooth(-2.0, -1.2, Z) * smooth(1.3, 0.5, Z), y1 = smooth(RP.hit + 0.42, RP.hit + 0.86, RP.t);
      RP.cam.set(mix(-q * 0.22, X, w), mix(mix(2.62, 2.45, l) + 0.75 * smooth(RP.hit + 0.10, RP.hit + 0.42, RP.t), mix(1.05, 2.45, over), y1), mix(-2.95, Z, w));
      RP.look.set(mix(q * mix(0.45, 0.60, l), b.x, w), mix(mix(0.72, 0.80, l), 0.90, w), mix(mix(Math.min(2.2, b.z * 0.35), 1.5, l), b.z, w));
      cam.fov = mix(mix(60, 56, l), 54, w);
    }
    else if (RP.view == 1) { RP.cam.set(-m * (2.9 - 0.3 * k), 0.62 + 0.1 * k, 3.1 - 0.35 * k); RP.look.set(m * 0.12, 0.78, 0.35); cam.fov = 50 - 4 * k; }
    else {
      // a save: from in front of him, and it goes along with the puck and him
      const p = puck.getWorldPosition(RP.p1 ||= V()),
        g = G.getWorldPosition(RP.p2 ||= V()),
        x = clamp(g.x * 0.55 + clamp(p.x, g.x - 1, g.x + 1) * 0.45, -1.5, 1.5);
      RP.gx = RP.ran < 0.03 ? x : mix(RP.gx, x, 0.12);
      RP.cam.set(RP.gx * 0.6 - m * (2.2 - 0.5 * k), 1.05, g.z + 3.7 - 0.5 * k); // (far enough back for all of him, gloves and pads)
      RP.look.set(RP.gx, 0.86, g.z);
      cam.fov = 60 - 4 * k;
    }
    if (innerWidth > innerHeight * 0.75) cam.fov *= 0.86;
    cam.position.copy(RP.cam);
    cam.up.set(0, 1, 0);
    cam.lookAt(RP.look);
    cam.updateProjectionMatrix();
    if (innerHeight > 480 && innerHeight > innerWidth) { cam.projectionMatrix.elements[9] = -0.15; cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert(); } // (the picture sits a little higher: the buttons are under it)
    cam.updateMatrixWorld();
  }
  // the way of the puck over the ice, taken from the recording: for the trail behind it, and to find his best move
  const rpP = (j) => (((j % RP.K) * RP.L.length + RP.pk) * 10),
    rpAt = (t, o) => {
      let j = Math.max(0, RP.n - RP.K);
      while (j < RP.n - 2 && RP.T[(j + 1) % RP.K] <= t) j++;
      const a = rpP(j), b = rpP(j + 1), T0 = RP.T[j % RP.K], u = clamp((t - T0) / Math.max(1e-4, RP.T[(j + 1) % RP.K] - T0), 0, 1), D = RP.D;
      return o.set(mix(D[a], D[b], u), mix(D[a + 1], D[b + 1], u), mix(D[a + 2], D[b + 2], u));
    },
    // (the table under him turns with a rush that swings wide, and the puck is noted on the table: this is where it is in the building)
    rpAtW = (t, o) => {
      rpAt(t, o);
      const i = RP.L.indexOf(puck.parent);
      if (i < 0) return o;
      let j = Math.max(0, RP.n - RP.K);
      while (j < RP.n - 2 && RP.T[(j + 1) % RP.K] <= t) j++;
      const W = (k) => { const p = ((k % RP.K) * RP.L.length + i) * 10 + 3; return 2 * Math.atan2(RP.D[p + 1], RP.D[p + 3]); },
        A = W(j), B = W(j + 1), T0 = RP.T[j % RP.K], u = clamp((t - T0) / Math.max(1e-4, RP.T[(j + 1) % RP.K] - T0), 0, 1), a = A + Math.atan2(Math.sin(B - A), Math.cos(B - A)) * u, c = Math.cos(a), n = Math.sin(a), x = o.x, z = o.z;
      o.x = x * c + z * n; o.z = z * c - x * n;
      return o;
    },
    rpZ = (t) => { const a = rpAt(Math.min(t + 0.45, RP.off), (RP.q1 ||= V())).z, b = rpAt(t - 0.45, (RP.q2 ||= V())).z; return (a + b) / 2 + (t + 0.45 > RP.off ? (a - b) / 0.9 * (t + 0.45 - RP.off) / 2 : 0); };
  // how far a spot is inside the boards (m, under 0: behind them), and a place for the camera beside him that never ends up in the net: near it, it comes round him to the side instead
  const rpIn = (x, z) => { const a = Math.abs(x); return a > 5.5 && z < 4.15 ? 7.5 - Math.hypot(a - 5.5, 4.15 - z) : Math.min(13 - a, z + 3.35); },
    rpRound = (b, ox, oz, sd, y, lim = 1.75) => { const d = Math.hypot(ox, oz), s = 0.35 * Math.log(1 + Math.exp(Math.min(40, (lim - b.z - oz) / 0.35))), A = Math.atan2(ox, -oz) + sd * Math.acos(clamp(1 - s / d, -0.3, 1)); return RP.cam.set(clamp(b.x + Math.sin(A) * d, -12, 12), y, b.z - Math.cos(A) * d); };
  const rpWay = (t, o) => { if (RP.body && RP.body.way) return RP.body.way(t, o); const a = legs[0].a.getWorldPosition((RP.w3 ||= V())), b = legs[1].a.getWorldPosition((RP.w4 ||= V())); o.x = (a.x + b.x) / 2; o.z = (a.z + b.z) / 2; return o; };
  // how far to the side of him the puck lies, averaged over a moment (what comes is known here, so a camera never has to run after it)
  const rpSide = (t, a, b) => { let s = 0, m = 0; for (let k = 0; k <= 8; k++) { const h = t - a + ((a + b) * k) / 8, w = 1 - Math.abs(k - 4) / 5; s += w * (rpAtW(Math.min(h, RP.off), (RP.q1 ||= V())).x - rpWay(Math.min(h, RP.off), (RP.w2 ||= {})).x); m += w; } return s / m; };
  // the place in the net (or on the goalie) the puck goes to
  const rpGoal = () => { const p = rpP(RP.n - 1), o = (RP.v3 ||= V()); if (RP.goK !== RP.hit) { RP.goK = RP.hit; rpAtW(RP.hit, o); RP.goX = o.x; RP.goY = o.y; RP.goZ = o.z; } return o.set(mix(0, RP.goX, 0.45), 0.62, RP.kind == 'goal' ? -0.1 : Math.max(0, RP.goZ * 0.7)); };
  const rpFrameUp = (y, z, fov, lead = 0.2, wide = 0.56) => {
    let mx = 0, mz = 0, px = 0, pz = 0, m = 0;
    for (let k = 0; k <= 8; k++) {
      const h = RP.t - lead + (k * lead) / 4, w = 1 - Math.abs(k - 4) / 5, a = rpWay(h, (RP.w2 ||= {}));
      mx += w * a.x; mz += w * a.z;
      const q = rpAtW(Math.min(h, RP.off), (RP.q1 ||= V()));
      px += w * q.x; pz += w * q.z; m += w;
    }
    const c = RP.cam, dx = mx / m - c.x, dz = mz / m - c.z, ex = px / m - c.x, ez = pz / m - c.z, dm = Math.hypot(dx, dz), dp = Math.hypot(ex, ez), am = Math.atan2(dx, -dz), ap = am + Math.atan2(Math.sin(Math.atan2(ex, -ez) - am), Math.cos(Math.atan2(ex, -ez) - am)),
      lo = Math.min(am - wide / dm, ap - 0.25 / dp), hi = Math.max(am + wide / dm, ap + 0.25 / dp), mid = (lo + hi) / 2, need = 1.5 + (2 * Math.atan(Math.tan((hi - lo) / 2) / Math.min(1, innerWidth / innerHeight))) * 57.296;
    RP.look.set(c.x + Math.sin(mid) * dm, y, c.z - Math.cos(mid) * dm + z);
    const w = need - fov; // (wide enough for the two of them; from one to the other without a corner)
    cam.fov = Math.min(84, fov + (w > 3 ? w : w > -3 ? ((w + 3) * (w + 3)) / 12 : 0));
  };
  // His moves, found in the way of the puck: not by how wide they are but by how quickly it changes its way, forward and back as well as from side to side. A drag of a hand's width counts as much as one of a
  // metre, and one that comes right before the shot a little more. [from, to, how big (m)]: the stretch where he works it, one move after another
  const rpBest = (...a) => rpAll(rpBestBy(...a));
  function* rpBestBy(t0, off, max = 2.7) {
    const dt = 1 / 60, n = Math.floor((off - 0.04 - t0) / dt), F = () => new Float32Array(n);
    if (n < 40) return null;
    const soft = (a, s, on) => { // (on: past the ends as if it went on straight)
        const r = Math.ceil((s * 3) / dt), o = F(), k = [];
        for (let i = 0; i <= r; i++) k.push(Math.exp(-0.5 * ((i * dt) / s) ** 2));
        for (let i = 0; i < n; i++) { let v = 0, w = 0; for (let j = -r; j <= r; j++) { const g = k[Math.abs(j)]; const q = i + j; v += g * (q < 0 ? (on ? 2 * a[0] - a[Math.min(n - 1, -q)] : a[0]) : q >= n ? (on ? 2 * a[n - 1] - a[Math.max(0, 2 * n - 2 - q)] : a[n - 1]) : a[q]); w += g; } o[i] = v / w; }
        return o;
      },
      rate = (a) => a.map((_, i) => (a[Math.min(n - 1, i + 1)] - a[Math.max(0, i - 1)]) / dt / (i && i < n - 1 ? 2 : 1)),
      px = F(), pz = F(), l = F(), f = F();
    for (let i = 0; i < n; i++) { const p = rpAtW(t0 + i * dt, (RP.q1 ||= V())); px[i] = p.x; pz[i] = p.z; if (i % 60 == 59) yield; }
    yield;
    const sx = soft(px, 0.3, 1), sz = (yield, soft(pz, 0.3, 1)), vx = (yield, soft(rate(sx), 0.1, 1)), vz = (yield, soft(rate(sz), 0.1, 1));
    yield;
    for (let i = 0; i < n; i++) { const a = Math.hypot(vx[i], vz[i]) || 1, X = px[i] - sx[i], Z = pz[i] - sz[i]; l[i] = (X * vz[i] - Z * vx[i]) / a; f[i] = (X * vx[i] + Z * vz[i]) / a; } // (beside the way he skates, along it)
    yield;
    const L = soft(l, 0.02, 1), G_ = soft(f, 0.02, 1), al = (yield, soft(rate(soft(rate(L), 0.02)), 0.03)), af = (yield, soft(rate(soft(rate(G_), 0.02)), 0.03)), q0 = L.map((_, i) => (i < 5 ? 0 : Math.tanh(Math.hypot(al[i], af[i] * 1.2) / 28))),
      q = soft(q0.map((_, i) => { let m = 0; for (let j = Math.max(0, i - 5); j <= Math.min(n - 1, i + 5); j++) m = Math.max(m, q0[j]); return m; }), 0.04), Q_ = new Float64Array(n + 1);
    for (let i = 0; i < n; i++) Q_[i + 1] = Q_[i] + (q[i] - 0.42) * (1 + 0.45 * (i / n) ** 2) * dt;
    yield;
    const sz_ = F(), w = Math.round(0.34 / dt);
    for (let i = 0; i < n; i++) { let a = 9, b = -9, c = 9, d = -9; for (let j = Math.max(0, i - w); j <= Math.min(n - 1, i + w); j++) { a = Math.min(a, L[j]); b = Math.max(b, L[j]); c = Math.min(c, G_[j]); d = Math.max(d, G_[j]); } sz_[i] = (1 - smooth(0.40, 0.95, Math.max(b - a, (d - c) * 0.8))) * smooth(0.30, 0.60, q[i]); if (i % 60 == 59) yield; }
    yield;
    const act = { t0, dt, q: soft(q, 0.07), s: (yield, soft(sz_, 0.2)) };
    yield;
    RP.act = act; // (how busy the puck is, moment by moment: the time runs slower there. And how small the work: the camera goes in closer)
    let b = null, bs = 0.03;
    for (let i = 0; i < n; i++) for (let j = i + 30; j <= Math.min(n, i + Math.round(max / dt)); j++) if (Q_[j] - Q_[i] > bs) (bs = Q_[j] - Q_[i]), (b = [i, j - 1]);
    yield;
    if (!b) return null;
    let lo = 9, hi = -9, fl = 9, fh = -9;
    for (let i = b[0]; i <= b[1]; i++) { lo = Math.min(lo, L[i]); hi = Math.max(hi, L[i]); fl = Math.min(fl, G_[i]); fh = Math.max(fh, G_[i]); }
    return [t0 + b[0] * dt, t0 + b[1] * dt, Math.max(hi - lo, (fh - fl) * 0.8)];
  }
  const rpBusy = (t) => { const a = RP.act; if (!a) return 0; const i = clamp(Math.round((t - a.t0) / a.dt), 0, a.q.length - 1); return smooth(0.32, 0.72, a.q[i]); },
    rpSmall = (t) => { const a = RP.act; if (!a) return 0; const k = clamp((t - a.t0) / a.dt, 0, a.s.length - 1.001), i = Math.floor(k); return clamp(mix(a.s[i], a.s[i + 1], k - i) * 1.5, 0, 1); };
  function rpTrail(on) {
    const N = 40;
    if (!RP.tr) {
      const g = new T.BufferGeometry(), ix = [];
      g.setAttribute('position', new T.BufferAttribute(new Float32Array(N * 6), 3));
      g.setAttribute('color', new T.BufferAttribute(new Float32Array(N * 8), 4));
      for (let i = 0; i < N - 1; i++) { const a = i * 2; ix.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
      g.setIndex(ix);
      RP.tr = new T.Mesh(g, new T.MeshBasicMaterial({ vertexColors: true, transparent: true, depthWrite: false, side: T.DoubleSide, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }));
      RP.tr.frustumCulled = false;
      RP.tr.renderOrder = 3;
      (puck.parent || scene).add(RP.tr);
      RP.trC = new T.Color('@@ERA@@' == 'vintage' ? '#a08050' : '#6f9fcc'); // (soft, near the ice's own colour: "the yellow puck trail on the replay is too much")
    }
    RP.tr.visible = on > 0.01;
    if (!(on > 0.01)) return;
    const P = RP.tr.geometry.attributes.position, C = RP.tr.geometry.attributes.color, L = 0.62, e = Math.min(RP.t, RP.off), c = RP.trC;
    const q = [];
    for (let i = 0; i < N; i++) { const p = rpAt(Math.max(RP.seg[0].from - 0.4, e - (L * i) / (N - 1)), (RP.q1 ||= V())); q.push([p.x, p.z]); }
    for (let i = 0; i < N; i++) {
      const a = q[Math.max(0, i - 1)], b = q[Math.min(N - 1, i + 1)], dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz) || 1, u = i / (N - 1), w = (0.026 * (1 - u) + 0.005) * (0.4 + 0.6 * smooth(0, 0.04, u));
      P.setXYZ(i * 2, q[i][0] - (dz / l) * w, 0.014, q[i][1] + (dx / l) * w);
      P.setXYZ(i * 2 + 1, q[i][0] + (dz / l) * w, 0.014, q[i][1] - (dx / l) * w);
      const o = on * 0.62 * (1 - u) * (1 - u * 0.4);
      C.setXYZW(i * 2, c.r, c.g, c.b, o);
      C.setXYZW(i * 2 + 1, c.r, c.g, c.b, o);
    }
    P.needsUpdate = C.needsUpdate = true;
  }
  // The other half of the building. In play you only ever look at the goal, so nothing stands behind the red line; a replay looks back that way. It is this half once more, turned round
  // the middle of the red line: the same points and paints (only the lists of triangles are new), so it costs nothing until a replay looks at it, and little then.
  const FZ = 52.5; // twice the red line: 27 on this side meets 25.5 on that one
  const rpFar = () => RP.far || rpAll((RP.farJob ||= rpFarBy()));
  function* rpFarBy() {
    const F = new T.Group();
    RP.nearG = [];
    const cutG = function* (g, m, far) {
        // which triangles stand on which side; the sky (a dome of 60 m round the goal) goes: past the red line it would hang in front of the stands
        const p = g.attributes.position.array, I = g.index ? g.index.array : null, n = I ? I.length : p.length / 3, out = [], v = V();
        for (let i = 0; i < n; i += 3) {
          if (i % 9000 == 8997) yield;
          let zc = 0, y = 0, zm = -99, zl = 99, r = 0;
          for (let k = 0; k < 3; k++) {
            const a = (I ? I[i + k] : i + k) * 3;
            v.set(p[a], p[a + 1], p[a + 2]).applyMatrix4(m);
            zc += v.z / 3; y += v.y / 3; zm = Math.max(zm, v.z); zl = Math.min(zl, v.z); r = Math.max(r, v.length());
          }
          if (r > 55 || (y > 9 ? zc > FZ / 2 : far ? zm > 25.7 : zl > 26.8)) continue;
          for (let k = 0; k < 3; k++) out.push(I ? I[i + k] : i + k);
        }
        if (!out.length) return null;
        const h = new T.BufferGeometry();
        for (const k in g.attributes) h.setAttribute(k, g.attributes[k]);
        yield;
        h.setIndex(out);
        yield;
        h.computeBoundingSphere();
        yield;
        return h;
      },
      put = (o, g, m) => {
        const q = new T.Mesh(g, o.material);
        q.matrixAutoUpdate = false;
        q.matrix.copy(m);
        q.renderOrder = o.renderOrder;
        F.add(q);
      },
      W = world.matrixWorld.clone().invert(),
      take = function* (o) {
        if (!o.isMesh || o.isInstancedMesh) return;
        const m = W.clone().multiply(o.matrixWorld), a = yield* cutG(o.geometry, m, true), b = yield* cutG(o.geometry, m, false);
        if (a) put(o, a, m);
        if (b) RP.nearG.push([o, o.geometry, b]);
      };
    world.updateMatrixWorld(true);
    for (const o of [...world.children, ...stands.children]) {
      if (o.isPoints && o.parent === stands) {
        const q = new T.Points(o.geometry, o.material);
        q.renderOrder = o.renderOrder;
        q.frustumCulled = false;
        F.add(q);
      } else for (const c of o.isMesh ? [o] : o.isGroup && ![net, G, suit, rig, lower, stands, crowd, sleeves].includes(o) && o.children.length == 1 ? o.children : []) {
        if (!c.isMesh || c.children.length || c.material === lampM) continue;
        yield;
        c.geometry.computeBoundingBox();
        const b = c.geometry.boundingBox;
        if (b.max.z > 30 && b.max.x - b.min.x > 20) yield* take(c); // (the boards, the glass, the ads, the lights along them, the building)
      }
    }
    for (const o of crowd.children)
      if (o.isInstancedMesh) {
        const q = new T.InstancedMesh(o.geometry, o.material, 1);
        q.count = o.instanceMatrix.count; // (all of them: the block here shows only those in view just now)
        q.seats = o.seats && o.seats.map((v, i) => (i % 3 == 0 ? -v : i % 3 == 2 ? FZ - v : v)); // (the same people, turned round to the far end)
        q.instanceMatrix = o.instanceMatrix;
        q.instanceColor = o.instanceColor;
        q.boundingSphere = o.boundingSphere;
        q.renderOrder = o.renderOrder;
        F.add(q);
      }
    net.traverse((o) => { if (o.isMesh && !(o.material.isShaderMaterial) && Math.abs(o.geometry.boundingBox ? 0 : (o.geometry.computeBoundingBox(), 0)) == 0 && o.geometry.boundingBox.max.x - o.geometry.boundingBox.min.x > 1.8) put(o, o.geometry, W.clone().multiply(o.matrixWorld)); });
    {
      const q = new T.Mesh(ice.geometry, ice.material);
      q.position.y = 0.002;
      q.renderOrder = 4;
      F.add(q);
    }
    RP.farIce = F.children[F.children.length - 1];
    F.rotation.y = Math.PI;
    F.position.z = FZ;
    F.visible = false;
    world.add(F);
    crowds.push(F);
    F.updateMatrixWorld(true);
    RP.far = F;
  }
  // The ice and the shadow of a replay. Its cameras come far closer to the ice than your own eyes do: the painted lines are read smoothly between their dots there, and a shadow is sharp where he touches
  // the ice and goes soft and pale the higher the part of him that throws it. Both are changed over under the closed stripe (rpPaints), made and compiled while the puck lies in the net (rpMats): play never sees them.
  // The soft ice and shade are the two heaviest paints of the whole game (29 looks at the shadow's picture for a dot, at places worked out on the way). Plain ones instead, the very ones of play, for a slow device and where
  // the shell asks for gentleness (DANGLEGENTLE: chips known to give up, or the graphics have stopped once). They are not even made there. (#plain: everywhere)
  const rpPlain = () => SLOW.l > 2 || !!window.DANGLEGENTLE || !!window.DANGLESAFE || /\bplain\b/.test(location.hash);
  function rpMats() {
    if (RP.mats || rpPlain()) return;
    const i0 = ice.material, s0 = shade.material, U_ = (RP.uF = { value: V(0, -99, 0) }),
      i1 = new T.MeshBasicMaterial({ map: i0.map }), s1 = new T.ShadowMaterial({ color: s0.color, opacity: 1 });
    i1.onBeforeCompile = (q) => {
      i0.onBeforeCompile(q);
      q.uniforms.uF = U_;
      q.fragmentShader = 'uniform vec3 uF;\n' + q.fragmentShader
        .replace('#include <map_fragment>', `{vec2 z_=vec2(textureSize(map,0)),s_=vMapUv*z_-.5;float m_=max(fwidth(s_.x),fwidth(s_.y));vec4 c_=texture2D(map,vMapUv);
if(m_<.9){vec2 i=floor(s_),f=s_-i,a=f*(f*(3.-f)-3.)+1.,b=f*f*(3.*f-6.)+4.,d=f*f*f,c=6.-a-b-d,g=a+b,h=c+d,u=(i+b/g-.5)/z_,v=(i+d/h+1.5)/z_;
vec4 k=(g.y*(g.x*texture2D(map,u)+h.x*texture2D(map,vec2(v.x,u.y)))+h.y*(g.x*texture2D(map,vec2(u.x,v.y))+h.x*texture2D(map,v)))/36.;k=clamp(k+(k-texture2D(map,vMapUv,3.))*.35,0.,1.);c_=mix(k,c_,smoothstep(.55,.9,m_));}diffuseColor*=c_;}`)
        .replace('keep-.12*uR', 'keep-.19*uR')
        .replace('#include <opaque_fragment>', `{vec2 d=vW-uF.xy;outgoingLight*=mix(vec3(1.),vec3(.56,.66,.84),exp(-dot(d,d)/.30)*.42*uF.z);}\n#include <opaque_fragment>`); // (the ice under him gets less of the light)
    };
    i1.customProgramCacheKey = () => 'ice-replay';
    s1.onBeforeCompile = (q) => {
      s0.onBeforeCompile(q);
      q.fragmentShader = q.fragmentShader.replace('( 1.0 - getShadowMask() )', 'soft_()').replace('#include <shadowmask_pars_fragment>', `
float soft_(){vec4 q=vDirectionalShadowCoord[0];vec3 c=q.xyz/q.w;if(c.x<=0.||c.x>=1.||c.y<=0.||c.y>=1.)return 0.;const vec2 M=vec2(1./6.,1./10.);float b=0.,n=0.,z=c.z-.0012;
for(int i=0;i<11;i++){float a=float(i)*2.39996,r=sqrt(float(i)/11.)*.21,d=unpackRGBAToDepth(texture2D(directionalShadowMap[0],c.xy+vec2(cos(a),sin(a))*r*M));if(d<z){b+=z-d;n+=1.;}}
if(n<.5)return 0.;float h=b/n*15.,w=clamp(h*.095,.012,.150),t=6.2832*fract(52.9829189*fract(dot(floor(gl_FragCoord.xy),vec2(.06711056,.00583715)))),s=0.;
for(int i=0;i<18;i++){float a=float(i)*2.39996+t,r=sqrt((float(i)+.5)/18.)*w,d=unpackRGBAToDepth(texture2D(directionalShadowMap[0],c.xy+vec2(cos(a),sin(a))*r*M));s+=step(d,z);}
vec2 e_=min(c.xy,1.-c.xy);return s/18.*mix(.60,.40,smoothstep(.15,1.6,h))*smoothstep(0.,.09,min(e_.x,e_.y*1.6));}`); // (toward the edge of the box it is drawn in it fades: never a straight cut)
    };
    s1.customProgramCacheKey = () => 'shade-replay';
    RP.mats = [i0, i1, s0, s1];
  }
  const rpPaints = (on) => {
    if (!RP.mats) return;
    const [i0, i1, s0, s1] = RP.mats, m = on && !RP.soft ? i1 : i0; // (a slow device keeps the plain ones)
    for (const o of [ice, ice.children[0], RP.farIce]) if (o) o.material = m;
    shade.material = on && !RP.soft ? s1 : s0;
  };
  // his shadow goes with him: in play the box it is drawn in follows your eyes, and after the shot, when he glides on past the net, it was left behind
  function rpSun() {
    const w = rpWay(RP.t, (RP.w6 ||= {})), hs = S.hand < 0 ? -1 : 1, at = sun.target.position.set(w.x - clamp(w.x, -1.1, 1.1), 0, Math.max(w.z - 2.6, Math.min(1.0, w.z))), M = (sunMs[hs] ??= new T.Matrix4().lookAt(V(-1.6 * hs, 8, 1.8), V(0, 0, 0), sun.up)),
      u = tv(0, 0, 0).setFromMatrixColumn(M, 0), v = tv(0, 0, 0).setFromMatrixColumn(M, 1), a = at.dot(u), b = at.dot(v), tx = 6 / 1024, ty = 10 / 2048;
    shade.position.set(at.x, 0, at.z);
    shade.rotation.y = 0;
    at.addScaledVector(u, Math.round(a / tx) * tx - a).addScaledVector(v, Math.round(b / ty) * ty - b);
    sun.position.copy(at).add(tv(-1.6 * hs, 8, 1.8));
    sun.target.updateMatrixWorld();
    if (RP.uF) RP.uF.value.set(w.x, w.z, RP.hid ? 0 : 1);
  }
  // what is shown: the lead-in ends where the move begins
  const rpArgs = (early) => ({ legs, lower, gTop, gLow, gear, mitts, THIGH, hand: S.hand, rec: RP, puck, net, blade, goalie: G, lead: early ? 0 : rpPlan(), joy: RP.joy, soft: SLOW.l > 2 });
  function rpPlan(ms) {
    const k = RP.n + ':' + RP.hit;
    if (RP.planK === k) return RP.lead;
    if (RP.planJ !== k) (RP.planJ = k), (RP.planning = rpPlanBy(k));
    const t = performance.now();
    while (!RP.planning.next().done) if (ms && performance.now() - t > ms) return null;
    RP.planJ = '';
    return RP.lead;
  }
  function* rpPlanBy(k) {
    RP.act = null;
    // how he is happy this time: read off the rush, but never the same twice running (on either rink)
    if (RP.kind == 'goal' && RP.joyK !== RP.hit) { let j = Math.abs(Math.floor(RP.hit * 997)) % 3; if (j === window.DANGLEJOY) j = (j + 1) % 3; window.DANGLEJOY = RP.joy = j; RP.joyK = RP.hit; } // (chosen once for each goal)
    RP.pk = RP.L.indexOf(puck);
    const t0 = RP.T[Math.max(0, RP.n - RP.K) % RP.K], off = RP.off > 0 ? RP.off : RP.hit - 0.3;
    yield;
    RP.bm = yield* rpBestBy(Math.max(t0 + 0.05, off - 3.6), off);
    RP.lead = RP.bm ? RP.bm[0] : off - 1.55;
    RP.act0 = RP.act;
    RP.planK = k;
  }
  // how much sooner the replay goes over to the picture with the goalie in it, in seconds of the rush (0: the cut as it was up to 0.60). Tried: 0.25, 0.35, 0.45, 0.7
  const RPSEE = 0.35;
  function rpStart() {
    rpFar();
    rpMats();
    for (const e of RP.nearG) e[0].geometry = e[2];
    const N = RP.now;
    rpKeep(N.d, N.b, 0, 0);
    rpKeepX(N.x, 0);
    N.a = RP.A.map((e, i) => { const o = N.a && N.a[i], r = e.a.array; return o && o.length == r.length ? (o.set(r), o) : r.slice(); });
    N.p = cam.position.clone();
    N.q = cam.quaternion.clone();
    N.f = cam.fov;
    N.tr = TR.material.opacity;
    N.h = halo.material.opacity;
    N.l = S.lamp;
    TR.material.opacity = halo.material.opacity = 0;
    RP.on = true;
    // a device that already needs most of the savings (SLOW) shows it softer: down to half as many dots, never under 0.8 (his tablet, 800 dots wide, plays at that). Play gets its own sharpness back at the end, both under the closed stripe
    RP.soft = SLOW.l > 2;
    RP.fr = RP.at = RP.fn = 0;
    if (RP.soft) R.setPixelRatio(Math.min(Q.dpr, Math.max(0.8, Q.dpr * 0.72))), size();
    // cut like on television: the move, the goal from behind the net, and once more from the side (the last two change places every other time)
    const t0 = RP.T[Math.max(0, RP.n - RP.K) % RP.K],
      t1 = RP.T[(RP.n - 1) % RP.K],
      h = RP.hit,
      off = RP.off > 0 ? RP.off : h - 0.3,
      seg = [],
      add = (view, from, to, v, slow) => (to = Math.min(to, view == 10 ? 1e9 : t1)) > (from = Math.max(from, t0)) + 0.08 && seg.push({ view, from, to, v, slow });
    RP.count++;
    // the move from down on the ice, then from the side with him and the goalie both in it, then the shot from out in front, a little above: the whole mouth of the net, and what he did
    RP.pk = RP.L.indexOf(puck);
    RP.off = off;
    // was there a toe drag? Then it is the replay's own moment: from the wide carry that sells it to the push out of it, slowly where the puck is on its way home (body.js has read it from the blade)
    const dg = (RP.dg = window.DANGLEBODY && rpMake().bake(rpArgs()) && RP.body.drag ? RP.body.drag() : null);
    // from well up the ice and nothing left out in between: the way in (4), his moves one after another in one go (7, a drag from close by: 8), the shot until the puck is in the mesh in one take (9), then him (10)
    const s0 = off - 0.60, end = RP.body && RP.body.till ? RP.body.till() : h + 1.3, bm = RP.bm, A = Math.max(t0 + 0.02, off - 3.9), drag = dg && dg.a - 0.55 > t0,
      s9 = (() => { // (where the shot takes over: in the calmest moment before it, never in the middle of a touch)
        if (RPSEE) { // (a beat where one move is over and the next has not begun: never with the puck half way across)
          const P = (RP.body && RP.body.track && RP.body.track.pull) || [], m0 = drag ? Math.max(Math.min(dg.b, off - 0.62), off - 0.47 - RPSEE) : off - 0.47 - RPSEE; let b = 9, r = m0;
          for (let t = Math.max(t0 + 0.3, m0 - (drag ? 0.02 : 0.40)); t <= Math.min(off - 0.36, m0 + 0.16); t += 0.02) { let c = Math.abs(t - m0) * (t > m0 ? 1.4 : 0.7) + 0.25 * rpBusy(t); for (const p of P) c += 0.9 * smooth(p.a - 0.02, p.a + 0.05, t) * (1 - smooth(p.b - 0.05, p.b + 0.02, t)); if (c < b) (b = c), (r = t); }
          return r;
        }
        let b = 9, r = s0;
        for (let t = Math.max(s0 - 0.04, drag ? Math.min(dg.b - 0.04, off - 0.50) : 0); t <= off - (drag ? 0.49 : 0.33); t += 0.02) { const c = rpBusy(t) + 0.6 * ((t - s0) / 0.28); if (c < b) (b = c), (r = t); }
        return r;
      })(),
      e7 = drag ? dg.a - 0.54 : s9, pre = drag ? rpBest(A, dg.a - 0.40, 2.2) : bm;
    if (drag) RP.act = RP.act0; // (how busy he is, over the whole of it again)
    RP.bs = RP.body && RP.body.side ? RP.body.side() : RP.side;
    const a7 = pre && pre[0] < e7 - 0.45 ? (pre[0] - 0.06 - A > 0.5 ? pre[0] - 0.06 : A) : e7;
    if (a7 > A + 0.3) add(4, A, a7, 1.12, 1.12); /* (a little quicker on the way in: the time goes to the finish) */
    if (a7 < e7) add(7, a7, e7, 0.9, 0.9);
    if (drag) add(8, e7 - 0.02, Math.max(dg.b + (RPSEE ? 0 : 0.05), s9), 0.78, 0.78);
    // a fake shot is a moment of its own. When the goalie goes for it, it is seen from behind him with the goalie in the picture, and in one go with the shot if that comes soon; otherwise from low in front, where the load shows best
    RP.fk = null;
    const fks = RP.body && RP.body.fakes ? RP.body.fakes().filter((f) => f.t - 0.5 > t0 && f.t < off - 0.36 && !(drag && f.t > dg.a - 0.45)) : [], fk = fks.filter((f) => f.bite).pop() || fks.pop();
    let s9_ = s9;
    if (fk) {
      const a = fk.t - 0.50, b = fk.t + 0.62, q = seg.splice(0);
      RP.fk = fk;
      if (fk.one && !drag) s9_ = a; // (one take, from the load of the fake to the net)
      else if (!drag) s9_ = clamp(fk.t + 0.42, s9, Math.max(s9, off - 0.34)); // (not before he has stopped and taken it back)
      for (const g of q) {
        if (g.to <= a + 0.05 || g.from >= b || g.view == 8) { seg.push(g); continue; }
        if (a - g.from > 0.45) seg.push({ ...g, to: a });
        if (!(fk.one && !drag) && !seg.some((e) => e.fk)) seg.push({ view: fk.cam ? 11 : 12, from: Math.max(t0, Math.min(a, a - g.from > 0.45 ? a : g.from)), to: Math.min(s9_, Math.max(b, s9_ - b < 0.45 && !drag ? s9_ : b)), v: 0.9, slow: 0.9, fk: 1 });
        if (!(fk.one && !drag) && g.to - b > 0.45) seg.push({ ...g, from: b });
      }
      for (let i = 1; i < seg.length; i++) if (seg[i].from < seg[i - 1].to - 0.03) seg[i].from = seg[i - 1].to;
      for (let i = seg.length - 1; i > 0; i--) if (seg[i].to - seg[i].from < 0.1) seg.splice(i, 1);
    }
    // the shot's picture lasts as long as he and the net fit into it together; then it is his turn
    let e9 = h + (RP.kind == 'goal' ? mix(0.32, 0.46, smooth(3.5, 6, rpWay(off, {}).z)) : 0.30);
    const sc = RP.body && RP.body.shotcam && RP.body.shotcam();
    if (sc) {
      const o = rpWay(off, {}), d = sc.d, th = Math.atan2(o.x, o.z) + sc.fi, half = Math.atan(Math.tan(0.59) * Math.min(1, innerWidth / innerHeight));
      for (let t = h + 0.10; t < e9; t += 0.02) {
        const e = t - off, c = rpWay(off + 0.42 * e + 0.145 * (1 - Math.exp(-e / 0.25)), {}), b = rpWay(t, {}), x = c.x + Math.sin(th) * d, z = c.z + Math.cos(th) * d, g = rpGoal(), a = Math.atan2(b.x - x, z - b.z) - Math.atan2(g.x - x, z - g.z);
        if (Math.abs(Math.atan2(Math.sin(a), Math.cos(a))) + 0.55 / Math.hypot(b.x - x, b.z - z) + 0.35 / Math.hypot(g.x - x, g.z - z) > 2 * half) { e9 = t; break; }
      }
    }
    add(9, s9_, e9, 0.84, 0.34);
    if (RP.kind == 'goal') add(10, clamp(e9 - 0.04, h + 0.18, h + 0.32), end, 0.84, 0.84);
    else add(2, h - 0.24, h + 0.5, 0.5, 0.26);
    RP.seg = seg;
    RP.si = 0;
    RP.segT = 0;
    RP.t = seg[0].from;
    RP.view = seg[0].view;
    RP.ran = 0;
    RP.p0 = RP.p9 = null;
    for (const e of RP.A) e.last = null;
    rpPaints(true);
    root.classList.add('rp');
    window.DANGLE?.rps?.('on', 0, RP.kind);
  }
  function rpStop() {
    RP.wait = 0;
    if (RP.cutT) clearTimeout(RP.cutT), (RP.cutT = 0), rpOpen();
    if (!RP.on) return;
    RP.on = false;
    if (RP.soft) (RP.soft = false), R.setPixelRatio(Q.dpr), size();
    if (RP.tr) RP.tr.visible = false;
    RP.done = true;
    RP.far.visible = false;
    rpPaints(false);
    for (const e of RP.nearG) e[0].geometry = e[1];
    const N = RP.now,
      D = N.d;
    for (let i = 0, k = 0; i < RP.L.length; i++, k += 10) {
      const o = RP.L[i];
      o.position.set(D[k], D[k + 1], D[k + 2]);
      o.quaternion.set(D[k + 3], D[k + 4], D[k + 5], D[k + 6]);
      o.scale.set(D[k + 7], D[k + 8], D[k + 9]);
      o.visible = !!N.b[i];
    }
    RP.X.forEach((o, i) => { o.matrix.fromArray(N.x, i * 16); o.matrixWorldNeedsUpdate = true; });
    rpJoin();
    RP.A.forEach((e, i) => { if (!rpSame(e.a.array, N.a[i])) { e.a.array.set(N.a[i]); e.a.needsUpdate = true; } e.v = e.a.version; });
    cam.position.copy(N.p);
    cam.quaternion.copy(N.q);
    cam.fov = N.f;
    cam.updateProjectionMatrix();
    cam.updateMatrixWorld();
    TR.material.opacity = N.tr;
    halo.material.opacity = N.h;
    S.lamp = N.l;
    rig.visible = lower.visible = sleeves.visible = true;
    LU.uLeg.value = 0.5;
    if (RP.body) RP.body.group.visible = false, RP.body.end();
    root.classList.remove('rp');
    window.DANGLE?.rps?.('off');
  }
  // the stripe that crosses the screen: whatever is under it changes while it covers everything
  // (there: it runs back, right to left, and says so; back again: forward, left to right, the name alone. It waits, closed, until the first new picture is drawn)
  // Whatever happens while it is closed or closing (a tap that starts the next rush, a flip, a page put away), it opens again: rpOpen is the one way out, asked for by the cut itself and by
  // rpStop when it calls a cut off, and a clock of its own (0.9 s) sees to it if neither came.
  const rpOpen = () => {
    const w = $('rpw'),
      n = RP.wn;
    clearTimeout(RP.wT);
    if (!w.className) return;
    const go = () => {
      if (n != RP.wn || !w.className) return;
      w.className = 'in out ' + RP.wk;
      clearTimeout(RP.wT);
      RP.wT = setTimeout(() => n == RP.wn && (w.className = ''), 420);
    };
    RP.wT = setTimeout(() => {
      requestAnimationFrame(() => requestAnimationFrame(go));
      RP.wT = setTimeout(go, 300); // (no pictures are drawn on a page out of sight)
    }, 16);
  };
  const rpWipe = (then) => {
    const w = $('rpw'),
      calm = matchMedia('(prefers-reduced-motion:reduce)').matches,
      n = (RP.wn = (RP.wn || 0) + 1);
    RP.wk = (RP.on ? 'f' : 'r') + (RP.kind == 'goal' ? '' : ' s');
    clearTimeout(RP.wT);
    clearTimeout(RP.cutT);
    w.className = '';
    void w.offsetWidth;
    if (!calm) w.className = 'in ' + RP.wk;
    RP.cutT = setTimeout(() => {
      RP.cutT = 0;
      try {
        if (host.on && S.wait) then();
      } finally {
        rpOpen();
      }
    }, calm ? 0 : 235);
    setTimeout(() => n == RP.wn && w.className && !/out/.test(w.className) && rpOpen(), 900);
    window.DANGLE?.rps?.('wipe', !RP.on, RP.kind);
  };
  // one frame of the wait: is it time, is one running? (true: this frame is taken care of)
  function rpFrame(dt) {
    if (!RP.on) {
      // he is worked out a little at a time while the puck lies in the net, so the replay starts without a hitch
      if (S.wait && !RP.done && RP.hit >= 0 && RP.n > 20 && !still && window.DANGLEBODY && (RP.kind == 'goal' || RP.best) && RP.wait > 0.03) {
        const ms = clamp(dt * 360, 2.5, 10);
        if (performance.now() - RP.thumb < 400) RP.set = false;
        else if (!rpWork(ms)) RP.set = false, RP.wait > 3.2 && (RP.done = true); // (not ready by then: no replay of this one, never the rest in one lump)
        else if (RP.planK !== RP.n + ':' + RP.hit) (RP.set = false), rpPlan(ms);
        else RP.set = !rpMake().bake || RP.body.bake(rpArgs(), ms);
      }
      if (S.wait && !RP.done && RP.hit >= 0 && RP.n > 20 && !RP.cutT && !still && (RP.kind == 'goal' || RP.best) && (RP.wait += dt) > (RP.kind == 'goal' ? 0.88 : 0.76) + (RP.set || !window.DANGLEBODY ? 0 : window.DANGLEGENTLE && !RP.ready ? 99 : 1.6)) { RP.done = true; rpWipe(rpStart); }
      return false;
    }
    RP.ran += dt;
    if (RP.soft) {
      // still under some 11 pictures a second: then it is no pleasure, and this visit has no more of them
      const now = performance.now();
      if (RP.at && RP.ran > 1 && now - RP.at < 1000 && ++RP.fn > 8) RP.fr = RP.fr ? RP.fr * 0.93 + (now - RP.at) * 0.07 : now - RP.at;
      RP.at = now;
      if (RP.fn > 40 && RP.fr > 90 && !RP.cutT) (RP.slowN = (RP.slowN | 0) + 1) > 2 && (RP.no = true), rpWipe(rpStop);
    }
    Q.n = Math.min(Q.n, -20); // (frames of a replay say nothing about how sharp play can be)
    let q = RP.seg[RP.si];
    if (RP.t >= q.to && RP.si < RP.seg.length - 1) {
      q = RP.seg[++RP.si];
      RP.t = q.from;
      RP.view = q.view;
      RP.segT = 0;
      RP.v = q.v;
    }
    const near = RP.t - RP.hit,
      fv = RP.fk ? RP.t - RP.fk.t : 9, slowF = (v) => (fv > -0.5 && fv < 0.7 ? mix(mix(v, 0.50, smooth(-0.40, -0.16, fv) * (1 - smooth(0.42, 0.62, fv))), 0.20, smooth(0.02, 0.09, fv) * (1 - smooth(0.25, 0.33, fv))) : v), // (the load is seen, what he sells and where he stops even more)
      v = slowF(q.view == 7 ? mix(1.06, mix(0.58, 0.42, rpSmall(RP.t)), rpBusy(RP.t)) : q.view == 8 ? mix(mix(q.v, 0.36, smooth(RP.dg.a - 0.20, RP.dg.a + 0.03, RP.t) * (1 - smooth(RP.dg.b - 0.10, RP.dg.b + 0.12, RP.t))), 1, RP.dg.h1 ? smooth(RP.dg.h0 - 0.05, RP.dg.h0 + 0.20, RP.t) * (1 - smooth(RP.dg.h1 - 0.22, RP.dg.h1, RP.t)) : 0) /* (held: the time he waits runs at its own speed) */ : q.view == 9 ? mix(mix(RPSEE && RP.t < RP.off - 0.20 ? mix(1, 0.62, rpBusy(RP.t) * (1 - smooth(RP.off - 0.40, RP.off - 0.24, RP.t))) * q.v : q.v, 0.50, smooth(RP.off + 0.04, RP.off + 0.14, RP.t) * (1 - smooth(RP.off + 0.26, RP.off + 0.40, RP.t))), 0.22, smooth(RP.off - 0.20, RP.off - 0.11, RP.t) * (1 - smooth(RP.off + 0.05, RP.off + 0.14, RP.t))) /* (the load at speed, the release slowly, the finish has a moment to be seen) */ : near > -0.1 && near < 0.14 ? q.slow : q.view == 0 && near > 0.14 ? mix(q.v, 0.72, smooth(0.2, 0.45, near)) : q.v); // (once it is in, on to his stop: a little quicker)
    RP.v = RP.ran == dt ? v : mix(RP.v, v, 1 - Math.exp(-dt * 14));
    RP.segT += dt;
    const t9 = RP.t;
    RP.t = Math.min(q.to, RP.t + dt * RP.v * 1.17);
    rpHear(t9, RP.t, RP.v); // (all of it a touch quicker: "like 5%", and again to make up for the longer way in)
    const l = rpShow(RP.t),
      f = l > 0 ? smooth(0, 0.35, (1 - l) / 0.45) * smooth(0, 0.55, l) : 0;
    rig.visible = lower.visible = true;
    LU.uLeg.value = 0;
    farInk.uniforms.k.value = ink.uniforms.k.value * 0.55; // (the goalie's outline: as fine as the skater's; play sets its own again)
    rpBody(RP.t);
    if (RP.body) RP.body.group.visible = true;
    sleeves.visible = false;
    rpTrail((RP.view == 7 || RP.view == 8 ? 1 : 0) * (1 - smooth(0, 0.10, RP.t - RP.off)));
    {
      // the way the puck went stays in the air for a moment: from the stick to where it is now
      const p = puck.getWorldPosition(RP.p1 ||= V()),
        fly = smooth(RP.off + 0.01, RP.off + 0.05, RP.t) * (1 - smooth(RP.hit - 0.02, RP.hit + 0.05, RP.t));
      (RP.p9 ||= V()).copy(p);
      if (fly > 0) rpAt(Math.max(RP.off, RP.t - 0.040), (RP.p0 ||= V()));
      else (RP.p0 ||= V()).copy(p);
      const d = (RP.pd ||= V()).copy(RP.p9).sub(RP.p0),
        l = d.length();
      if (RP.view == 9) puck.scale.multiplyScalar(1 + 0.95 * smooth(RP.off, RP.off + 0.10, RP.t) * smooth(5, 13, cam.position.distanceTo(p))); // (far away it is drawn a little larger: it has to be followed)
      TR.material.opacity = l > 0.05 ? fly * 0.5 : 0;
      if (l > 0.05) {
        TR.material.color.set('@@ERA@@' == 'vintage' ? '#c9b48c' : '#a9c8e6');
        TR.position.copy(RP.p0);
        TR.quaternion.setFromUnitVectors(Y, d.divideScalar(l));
        TR.scale.set(0.030, l, 0.030);
        TR.updateMatrix();
      }
    }
    rpEye(clamp((RP.t - q.from) / (q.to - q.from), 0, 1));
    {
      // he never skates into the camera: that close he is left out of the picture, and stays out until the next cut (his feet come and go with every stride: measured to one of them, he flashed)
      const c = cam.position,
        a = legs[0].a.getWorldPosition(RP.p3 ||= V()),
        e = legs[1].a.getWorldPosition(RP.p4 ||= V());
      if (RP.segT < 0.03) RP.hid = false;
      if (RP.view == 2) RP.hid = true; // (the close-up of the save: the goalie's alone. The camera stands in the shooter's way there)
      if (Math.hypot(c.x - (a.x + e.x) / 2, c.z - (a.z + e.z) / 2) < 1.2) RP.hid = true;
      if (RP.hid) {
        rig.visible = lower.visible = false;
        if (RP.body) RP.body.group.visible = false;
      }
    }
    lampM.color.copy(lampOff).lerp(lampOn, f);
    glow.material.opacity = f * 0.6;
    lights(S.t + RP.ran, f * 0.55, l > 0 ? (1 - l) / 0.45 : -1);
    LU.uNear.value = 1 - smooth(5, 19, Math.hypot(cam.position.x, cam.position.z));
    rpSun();
    aimLights();
    if (RP.body) RP.body.view(cam);
    cheer(S.t + RP.ran, RP.kind == 'goal' ? 0.3 : 0.08);
    paintF = f;
    paint();
    if (RP.si == RP.seg.length - 1 && RP.t >= q.to && !RP.cutT) rpWipe(rpStop);
    return true;
  }
'''

O=__import__('sys').argv[1]
for era in ('modern','vintage'):
    BODY_ERA=era
    p=O+era+'/game.js';s=open(p).read()
    def sub(a,b,n=1):
        global s
        assert s.count(a)==n,(era,a[:60],s.count(a));s=s.replace(a,b)
    sub("    const rows = iceU.uR.value ? mirrorRows() : 0;\n","    paintF = f;\n    paint();\n  }\n  let paintF = 0;\n  function paint() {\n    const rows = iceU.uR.value ? mirrorRows() : 0;\n")
    sub("      const own = mirrorMisses(rows) ? ownAll : ownHands;\n","      if (RP.far) RP.far.visible = false;\n      const own = mirrorMisses(rows) ? ownAll : ownHands;\n")
    sub("ice.visible = shade.visible = snowM.visible = crowd.visible = stands.visible = true;\n","ice.visible = shade.visible = snowM.visible = crowd.visible = stands.visible = true;\n    if (RP.far) RP.far.visible = RP.on;\n")
    sub("float gd=max(-dw.z,.6),gu=cameraPosition.x+dw.x/gd*(cameraPosition.z+9.)","float bk=step(0.,dw.z),gd=max(abs(dw.z),.6),gu=cameraPosition.x+dw.x/gd*mix(cameraPosition.z+9.,61.5-cameraPosition.z,bk)")
    sub("*smoothstep(.5,3.,-dw.z)*","*smoothstep(.5,3.,abs(dw.z))*")
    sub("    glow.visible = f > 0;\n","    glow.visible = paintF > 0;\n")
    sub("    trM.visible = S.mode == 'play' && S.user;\n    R.shadowMap.needsUpdate = true;\n    R.render(scene, cam);\n  }\n","    trM.visible = S.mode == 'play' && S.user && !RP.on;\n    if (RP.on) snowM.visible = skidM.visible = bank.visible = crumb.visible = false;\n    R.shadowMap.needsUpdate = true;\n    R.render(scene, cam);\n  }\n"+RP.replace('@@ERA@@',era))
    i=s.index("  function frame(dt) {\n    S.dt = dt;\n");s=s[:i]+"  function frame(dt) {\n    if (rpFrame(dt)) return;\n    S.dt = dt;\n"+s[i+len("  function frame(dt) {\n    S.dt = dt;\n"):]
    sub("    draw();\n    S.bx = bx_;\n","    draw();\n    rpNote(dt);\n    S.bx = bx_;\n")
    sub("  function reset() {\n    SLOW.ice","  function reset() {\n    if (RP.L) rpStop();\n    RP.n = RP.wait = 0;\n    RP.hit = RP.off = -1;\n    RP.done = false;\n    for (const e of RP.A || []) e.was = null;\n    SLOW.ice")
    sub("  function takeOver() {\n","  function takeOver() {\n    if (RP.on) rpStop();\n")
    sub("  host.rest = () => {\n","  host.ahead = () => !!RP.going && !RP.ready && !RP.no;\n  if (!still && !LITE[1]) rpAll(rpStore());\n  rpAhead();\n  host.rest = () => {\n    if (RP.on) rpStop();\n")
    sub("e=d+.5*max(0.,(modelMatrix","e=d+uLeg*max(0.,(modelMatrix")
    sub("        const i = q.vertexShader.lastIndexOf('}');\n","        q.uniforms.uLeg = LU.uLeg;\n        q.vertexShader = 'uniform float uLeg;\\n' + q.vertexShader;\n        const i = q.vertexShader.lastIndexOf('}');\n")
    sub("  const LU = {","  const LU = { uLeg: { value: 0.5 },")
    open(p,'w').write(s)
    print(era,subprocess.run(['node','--check',p],capture_output=True,text=True).stderr[:500])

h=open(O+'index.html').read()
logo=re.search(r'<button id="home"[^>]*>(<svg class="logo".*?</svg>)',h,re.S).group(1)
CSS="""<style>.rp #call,.rp #home,.rp #score{visibility:hidden!important}
#rpt{position:fixed;left:16px;top:calc(18px + var(--sat));display:none;align-items:center;gap:9px;padding:9px 14px 9px 12px;border-radius:9px;background:#14202be6;color:#fff;font:800 17px/1 system-ui,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;letter-spacing:.06em;pointer-events:none;z-index:6}
.rp #rpt{display:flex}#rpt svg{width:17px;height:17px;display:block}
#rpw{--w0:#14202b;--w1:#e9f4fd;--w2:#ffb02e;--w3:#2350b8;--o:178vw;position:fixed;left:-39vw;top:-4vh;width:178vw;height:108vh;pointer-events:none;visibility:hidden;z-index:7}[data-era=vintage] #rpw,.vintage #rpw{--w0:#2b1c13;--w1:#f1e8d2;--w2:#dca545;--w3:#2f5a41}#rpw.s{--w2:#8fd0ff}[data-era=vintage] #rpw.s{--w2:#a8402f}
#rpw.f{--o:-178vw}#rpw.in{visibility:visible}#rpw i,#rpw b{position:absolute;inset:0;transform:translateX(var(--o)) skewX(-14deg);will-change:transform}#rpw i:nth-child(1){background:var(--w1)}#rpw i:nth-child(2){background:var(--w2)}#rpw i:nth-child(3){background:var(--w3)}#rpw b{background:var(--w0);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2.2vh}
#rpw svg.logo{width:62vw;max-width:420px;height:auto;transform:skewX(14deg)}#rpw u{display:flex;align-items:center;gap:10px;text-decoration:none;color:#fff;font:900 clamp(17px,5vw,26px)/1 system-ui,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;letter-spacing:.14em;transform:skewX(14deg)}#rpw u svg{width:1.1em;height:1.1em;fill:var(--w2)}#rpw.f u{display:none}
#rpw.in i,#rpw.in b{animation:rpi .2s cubic-bezier(.22,.7,.25,1) both}#rpw.in i:nth-child(2){animation-delay:.022s}#rpw.in i:nth-child(3){animation-delay:.044s}#rpw.in b{animation-delay:.05s}#rpw.in b{animation-delay:.062s}#rpw.in b>svg{animation:rpl .24s .07s cubic-bezier(.2,1.3,.4,1) both}#rpw.in u{animation:rpu .2s .1s cubic-bezier(.2,.8,.3,1) both}
#rpw.out i,#rpw.out b{animation:rpo .24s cubic-bezier(.5,0,.75,.4) both}#rpw.out b{animation-delay:0s}#rpw.out i:nth-child(3){animation-delay:.032s}#rpw.out i:nth-child(2){animation-delay:.062s}#rpw.out i:nth-child(1){animation-delay:.092s}#rpw.out b>svg,#rpw.out u{animation:none}
@keyframes rpi{from{transform:translateX(var(--o)) skewX(-14deg)}to{transform:translateX(0) skewX(-14deg)}}@keyframes rpo{from{transform:translateX(0) skewX(-14deg)}to{transform:translateX(calc(var(--o)*-1)) skewX(-14deg)}}@keyframes rpl{from{transform:skewX(14deg) translateX(calc(var(--o)*.16)) scale(.82)}to{transform:skewX(14deg)}}@keyframes rpu{from{transform:skewX(14deg) translateX(26vw);opacity:0}to{transform:skewX(14deg);opacity:1}}
@media(prefers-reduced-motion:reduce){#rpw{display:none}}</style>"""
TAG='<div id="rpt"><svg viewBox="0 0 20 20"><path d="M10 3v14L1 10zM19 3v14l-9-7z" fill="#ffb02e"/></svg>REPLAY</div><div id="rpw" aria-hidden="true"><i></i><i></i><i></i><b>'+logo.replace(' role="img" aria-label="Dangle"','')+'<u><svg viewBox="0 0 20 20"><path d="M10 3v14L1 10zM19 3v14l-9-7z"/></svg>REPLAY</u></b></div>'
a='<div id="call" aria-live="polite"></div>';assert h.count(a)==2
h=h.replace(a,a+TAG).replace('</head>',CSS+'</head>',1)
h=h.replace('</body>','<script src="body.js" async fetchpriority="low"></script></body>',1)

open(O+'index.html','w').write(h)
shutil.copy('/home/claude/duo/replay/body.js',O+'body.js')
