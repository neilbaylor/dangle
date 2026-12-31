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
        (e.s[i] ||= new Float32Array(e.a.array.length)).set(e.a.array);
        e.at[i] = i;
        e.was = true;
      } else e.at[i] = RP.n ? e.at[(RP.n - 1) % RP.K] : -1;
    }
    RP.T[i] = RP.clock;
    RP.M[i] = S.lamp;
    RP.n++;
    if (RP.off < 0 && S.phase == 'shot' && S.shot && !(S.shot.w > 0)) RP.off = RP.clock;
    if (RP.hit < 0 && (S.phase == 'goal' || S.phase == 'save' || S.phase == 'miss')) {
      RP.hit = RP.clock;
      RP.kind = S.phase;
      RP.side = Math.sign(outX(S.px, S.pz)) || 1;
      RP.caught = !!(gl.caught || S.shot?.hold);
    }
  }
  const rpJoin = () => {
    for (const o of [G, suit, rig, lower]) o.updateMatrixWorld(true);
    for (const o of RP.J) o.pose();
  };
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
      if (p === q) r.set(p);
      else for (let i = 0; i < r.length; i++) r[i] = p[i] + (q[i] - p[i]) * u;
      e.last = p === q ? p : null;
      e.a.needsUpdate = true;
    }
    return mix(RP.M[a], RP.M[b], u);
  }
  // the rest of him: made at the first replay, set after everything else has been put in its place (body.js)
  const rpMake = () => (RP.body ||= DANGLEBODY(T, '@@ERA@@', { lit, ink, legInk, LU, jersey, canvasTex, col: { INK, RED, DKRED, CREAM, GOLD, PANT } }));
  function rpBody(t) {
    if (!window.DANGLEBODY) return;
    const B = rpMake();
    if (!B.group.parent) world.add(B.group);
    const x = { legs, lower, gTop, gLow, gear, mitts, THIGH, hand: S.hand, rec: RP, puck, net, blade, goalie: G },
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
      RP.cam.set(clamp(RP.gx + m * (1.35 - 0.3 * k), -11, 11), 2.75 - 0.15 * k, z - 2.35 + 0.15 * k); // (from above: the ice is behind him, and the way of the puck lies open)
      RP.look.set(RP.gx, 0.42, z + 0.92);
      cam.fov = 66 - 3 * k;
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
      if (RP.view == 5) { RP.cam.set(clamp(x * 0.6 + m * (6.3 - 0.6 * k), -11.5, 11.5), 1.3 + 0.2 * k, RP.gz + 0.05); RP.look.set(mix(x, p.x, 0.3), 0.84, RP.gz - 0.35); cam.fov = 54 - 3 * k; }
      else if (RP.view == 3) { RP.cam.set(RP.gx + m * (0.95 - 0.25 * k), 0.34, RP.gz + 1.75); RP.look.set(RP.gx - m * 0.12, 0.36, RP.gz - 1.9); cam.fov = 46; }
      else { RP.cam.set(clamp(RP.gx * 0.7 + m * (5.1 - 0.3 * k), -11, 11), 1.0, RP.gz - 2.1 + 0.6 * k); RP.look.set(mix(RP.gx, x, 0.72), 0.78, RP.gz - 0.45); cam.fov = 48 - 3 * k; } // from in front, but well to the side: the boards and the people are behind him
    } else if (RP.view == 0) { const a = legs[0].a.getWorldPosition(RP.p3 ||= V()); RP.gx = RP.segT < 0.03 ? a.x : mix(RP.gx, a.x, 0.1); { const q = clamp(RP.gx, -3, 3); RP.cam.set(-q * 0.22, 2.72 - 0.1 * k, -3.05 + 0.15 * k); RP.look.set(q * (0.42 + 0.16 * k), 0.60 + 0.14 * k, 1.25 + 0.5 * k); cam.fov = 66 - 14 * k; { const b = legs[1].a.getWorldPosition(RP.p4 ||= V()), w = smooth(0.10, 0.50, RP.t - RP.hit); RP.look.lerp(b.add(a).multiplyScalar(0.5).setY(0.95), w); } } /* over the bar from behind the net: the puck comes in under it, he comes on behind the goalie */ }
    else if (RP.view == 1) { RP.cam.set(-m * (2.9 - 0.3 * k), 0.62 + 0.1 * k, 3.1 - 0.35 * k); RP.look.set(m * 0.12, 0.78, 0.35); cam.fov = 50 - 4 * k; }
    else {
      // a save: from in front of him, and it goes along with the puck and him
      const p = puck.getWorldPosition(RP.p1 ||= V()),
        g = G.getWorldPosition(RP.p2 ||= V()),
        x = clamp(g.x * 0.55 + clamp(p.x, g.x - 1, g.x + 1) * 0.45, -1.5, 1.5);
      RP.gx = RP.ran < 0.03 ? x : mix(RP.gx, x, 0.12);
      RP.cam.set(RP.gx * 0.6 - m * (2.3 - 0.6 * k), 1.0, g.z + 3.3 - 0.6 * k);
      RP.look.set(RP.gx, 0.86, g.z);
      cam.fov = 47 - 3 * k;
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
    rpZ = (t) => { const a = rpAt(Math.min(t + 0.45, RP.off), (RP.q1 ||= V())).z, b = rpAt(t - 0.45, (RP.q2 ||= V())).z; return (a + b) / 2 + (t + 0.45 > RP.off ? (a - b) / 0.9 * (t + 0.45 - RP.off) / 2 : 0); };
  function rpBest(t0, off) {
    // one second of it: where the puck goes the furthest from the straight way he skates
    const st = 1 / 30, P = [];
    for (let t = t0; t <= off - 0.08; t += st) { const p = rpAt(t, (RP.q1 ||= V())); P.push([t, p.x, p.z]); }
    const W = 32;
    if (P.length < W + 2) return null;
    let best = null, bs = -1;
    for (let i = 0; i + W < P.length; i += 2) {
      const a = P[i], b = P[i + W];
      let lo = 9, hi = -9, zl = 9, zh = -9, s = 0;
      for (let k = 0; k <= W; k++) {
        const c = P[i + k], u = k / W, dx = c[1] - mix(a[1], b[1], u), dz = c[2] - mix(a[2], b[2], u);
        lo = Math.min(lo, dx); hi = Math.max(hi, dx); zl = Math.min(zl, dz); zh = Math.max(zh, dz);
        if (k) s += Math.abs(c[1] - P[i + k - 1][1]);
      }
      const q = (hi - lo) + 1.3 * (zh - zl) + 0.35 * s + 0.12 * (i / P.length);
      if (q > bs) (bs = q), (best = [a[0], b[0]]);
    }
    return best;
  }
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
    const P = RP.tr.geometry.attributes.position, C = RP.tr.geometry.attributes.color, L = 0.7, e = Math.min(RP.t, RP.off), c = RP.trC;
    const q = [];
    for (let i = 0; i < N; i++) { const p = rpAt(Math.max(RP.seg[0].from - 0.4, e - (L * i) / (N - 1)), (RP.q1 ||= V())); q.push([p.x, p.z]); }
    for (let i = 0; i < N; i++) {
      const a = q[Math.max(0, i - 1)], b = q[Math.min(N - 1, i + 1)], dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz) || 1, u = i / (N - 1), w = (0.03 * (1 - u) + 0.006) * (0.4 + 0.6 * smooth(0, 0.04, u));
      P.setXYZ(i * 2, q[i][0] - (dz / l) * w, 0.014, q[i][1] + (dx / l) * w);
      P.setXYZ(i * 2 + 1, q[i][0] + (dz / l) * w, 0.014, q[i][1] - (dx / l) * w);
      const o = on * 0.68 * (1 - u) * (1 - u * 0.4);
      C.setXYZW(i * 2, c.r, c.g, c.b, o);
      C.setXYZW(i * 2 + 1, c.r, c.g, c.b, o);
    }
    P.needsUpdate = C.needsUpdate = true;
  }
  // The other half of the building. In play you only ever look at the goal, so nothing stands behind the red line; a replay looks back that way. It is this half once more, turned round
  // the middle of the red line: the same points and paints (only the lists of triangles are new), so it costs nothing until a replay looks at it, and little then.
  const FZ = 52.5; // twice the red line: 27 on this side meets 25.5 on that one
  function rpFar() {
    if (RP.far) return;
    const F = (RP.far = new T.Group());
    RP.nearG = [];
    const cutG = (g, m, far) => {
        // which triangles stand on which side; the sky (a dome of 60 m round the goal) goes: past the red line it would hang in front of the stands
        const p = g.attributes.position.array, I = g.index ? g.index.array : null, n = I ? I.length : p.length / 3, out = [], v = V();
        for (let i = 0; i < n; i += 3) {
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
        h.setIndex(out);
        h.computeBoundingSphere();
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
      take = (o) => {
        if (!o.isMesh || o.isInstancedMesh) return;
        const m = W.clone().multiply(o.matrixWorld), a = cutG(o.geometry, m, true), b = cutG(o.geometry, m, false);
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
        c.geometry.computeBoundingBox();
        const b = c.geometry.boundingBox;
        if (b.max.z > 30 && b.max.x - b.min.x > 20) take(c); // (the boards, the glass, the ads, the lights along them, the building)
      }
    }
    for (const o of crowd.children)
      if (o.isInstancedMesh) {
        const q = new T.InstancedMesh(o.geometry, o.material, 1);
        q.count = o.count;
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
    F.rotation.y = Math.PI;
    F.position.z = FZ;
    F.visible = false;
    world.add(F);
    F.updateMatrixWorld(true);
  }
  function rpStart() {
    rpFar();
    for (const e of RP.nearG) e[0].geometry = e[2];
    const N = RP.now;
    rpKeep(N.d, N.b, 0, 0);
    rpKeepX(N.x, 0);
    N.a = RP.A.map((e) => e.a.array.slice());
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
      add = (view, from, to, v, slow) => (to = Math.min(to, view ? t1 : t1 + 0.42)) > (from = Math.max(from, t0)) + 0.08 && seg.push({ view, from, to, v, slow });
    RP.count++;
    // the move from down on the ice, then from the side with him and the goalie both in it, then the shot from out in front, a little above: the whole mouth of the net, and what he did
    RP.pk = RP.L.indexOf(puck);
    RP.off = off;
    // from well up the ice, and nothing left out in between: the way in, then his best move and all that follows it in one go, then the shot
    const bm = rpBest(Math.max(t0 + 0.05, off - 3.6), off),
      s5 = off - 0.75;
    if (bm) {
      const a = bm[0] - off + 3.9 > 0.65 && bm[0] - t0 > 0.45 ? bm[0] - 0.05 : off - 3.9, // (too short a way in would only be one more cut)
        b = Math.max(bm[1] + 0.05, s5),
        v = mix(0.66, 0.88, smooth(1.1, 2.4, b - a));
      if (a > off - 3.8) add(4, off - 3.9, a, 1.12, 1.12);
      add(7, a, b, v, v);
      add(5, Math.min(b, off - 0.3), off + 0.02, 0.80, 0.80);
    } else {
      add(4, off - 2.9, s5, 1.08, 1.08);
      add(5, s5, off + 0.02, 0.80, 0.80);
    }
    if (RP.kind == 'goal') { add(6, Math.min(off - 0.06, h - 0.3), h + 0.12, 0.5, 0.3); add(0, h - 0.24, h + 1.30, 0.42, 0.26); } // (from the side until it is in, then once more from behind the net, with him coming at you)
    else add(2, Math.min(off - 0.2, h - 0.45), h + 0.5, 0.58, 0.28);
    RP.seg = seg;
    RP.si = 0;
    RP.segT = 0;
    RP.t = seg[0].from;
    RP.view = seg[0].view;
    RP.ran = 0;
    RP.p0 = RP.p9 = null;
    for (const e of RP.A) e.last = null;
    root.classList.add('rp');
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
    RP.A.forEach((e, i) => { e.a.array.set(N.a[i]); e.a.needsUpdate = true; e.v = e.a.version; });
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
  };
  // one frame of the wait: is it time, is one running? (true: this frame is taken care of)
  function rpFrame(dt) {
    if (!RP.on) {
      // he is worked out a little at a time while the puck lies in the net, so the replay starts without a hitch
      if (S.wait && !RP.done && RP.hit >= 0 && RP.n > 20 && !still && window.DANGLEBODY && (RP.kind == 'goal' || (RP.kind == 'save' && RP.caught)) && RP.wait > 0.03) !RP.far ? rpFar() : rpMake().bake({ legs, lower, gTop, gLow, gear, THIGH, hand: S.hand, rec: RP, puck, net, blade, goalie: G }, 9);
      if (S.wait && !RP.done && RP.hit >= 0 && RP.n > 20 && !RP.cutT && !still && (RP.kind == 'goal' || (RP.kind == 'save' && RP.caught)) && (RP.wait += dt) > (RP.kind == 'goal' ? 0.88 : 0.76)) { RP.done = true; rpWipe(rpStart); }
      return false;
    }
    RP.ran += dt;
    if (RP.soft) {
      // still under some 11 pictures a second: then it is no pleasure, and this visit has no more of them
      const now = performance.now();
      if (RP.at && now - RP.at < 1000 && ++RP.fn > 8) RP.fr = RP.fr ? RP.fr * 0.93 + (now - RP.at) * 0.07 : now - RP.at;
      RP.at = now;
      if (RP.fn > 40 && RP.fr > 90 && !RP.cutT) (RP.no = true), rpWipe(rpStop);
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
      v = near > -0.1 && near < 0.14 ? q.slow : q.view == 0 && near > 0.14 ? mix(q.v, 0.72, smooth(0.2, 0.45, near)) : q.v; // (once it is in, on to his stop: a little quicker)
    RP.v = RP.ran == dt ? v : mix(RP.v, v, 1 - Math.exp(-dt * 14));
    RP.segT += dt;
    RP.t = Math.min(q.to, RP.t + dt * RP.v * 1.17); // (all of it a touch quicker: "like 5%", and again to make up for the longer way in)
    const l = rpShow(RP.t),
      f = l > 0 ? smooth(0, 0.35, (1 - l) / 0.45) * smooth(0, 0.55, l) : 0;
    rig.visible = lower.visible = true;
    LU.uLeg.value = 0;
    farInk.uniforms.k.value = ink.uniforms.k.value * 0.55; // (the goalie's outline: as fine as the skater's; play sets its own again)
    rpBody(RP.t);
    if (RP.body) RP.body.group.visible = true;
    sleeves.visible = false;
    rpTrail(RP.view == 7 || RP.view == 5 || RP.view == 4 ? 1 : 1 - smooth(0, 0.25, RP.t - RP.off));
    {
      // the way the puck went stays in the air for a moment: from the stick to where it is now
      const p = puck.getWorldPosition(RP.p1 ||= V()),
        fly = RP.view > 4 ? smooth(RP.off - 0.01, RP.off + 0.03, RP.t) * (1 - smooth(RP.hit + 0.18, RP.hit + 0.5, RP.t)) : 0;
      if (RP.t <= RP.off + 0.01 || !RP.p0) (RP.p0 ||= V()).copy(p);
      if (RP.t <= RP.hit + 0.02) (RP.p9 ||= V()).copy(p);
      const d = (RP.pd ||= V()).copy(RP.p9).sub(RP.p0),
        l = d.length();
      TR.material.opacity = l > 0.05 ? fly * 0.7 : 0;
      if (l > 0.05) {
        TR.material.color.set(RP.t > RP.hit ? (RP.kind == 'goal' ? '#ffb02e' : '#8fd0ff') : '#ffffff');
        TR.position.copy(RP.p0);
        TR.quaternion.setFromUnitVectors(Y, d.divideScalar(l));
        TR.scale.set(0.035, l, 0.035);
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
    sub("    step(dt);\n    poseGear(dt);\n    poseCam();\n    draw();\n  }\n","    step(dt);\n    poseGear(dt);\n    poseCam();\n    draw();\n    rpNote(dt);\n  }\n")
    sub("  function reset() {\n    SLOW.ice","  function reset() {\n    if (RP.L) rpStop();\n    RP.n = RP.wait = 0;\n    RP.hit = RP.off = -1;\n    RP.done = false;\n    for (const e of RP.A || []) e.was = null;\n    SLOW.ice")
    sub("  function takeOver() {\n","  function takeOver() {\n    if (RP.on) rpStop();\n")
    sub("  host.rest = () => {\n","  host.rest = () => {\n    if (RP.on) rpStop();\n")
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
