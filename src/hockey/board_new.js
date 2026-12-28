  // ---------- scoreboard over the goal end: one picture, one mesh. The digits only change which part of the picture they show ----------
  const board = (() => {
    const W = 2048,
      H = 1024,
      Q = [],
      quad = (p, uv, c, k = 1) => Q.push([p, uv, new T.Color(c).multiplyScalar(k)]), // corners run bottom left, bottom right, top right, top left
      BL = [1580, 440, 1, 1], // a white patch, for plain painted parts
      face = (x0, x1, y0, y1, z, uv, c, k) => quad([[x0, y0, z], [x1, y0, z], [x1, y1, z], [x0, y1, z]], uv, c, k),
      block = (x0, x1, y0, y1, z0, z1, c, k = 1) => {
        face(x0, x1, y0, y1, z1, BL, c, k);
        quad([[x0, y0, z0], [x1, y0, z0], [x1, y0, z1], [x0, y0, z1]], BL, c, k * 0.42);
        quad([[x0, y1, z1], [x1, y1, z1], [x1, y1, z0], [x0, y1, z0]], BL, c, k * 0.7);
        quad([[x0, y0, z0], [x0, y0, z1], [x0, y1, z1], [x0, y1, z0]], BL, c, k * 0.62);
        quad([[x1, y0, z1], [x1, y0, z0], [x1, y1, z0], [x1, y1, z1]], BL, c, k * 0.62);
        quad([[x1, y0, z0], [x0, y0, z0], [x0, y1, z0], [x1, y1, z0]], BL, c, k * 0.5);
      },
      disc = (cx, cy, r, z, c, k = 1, uv) => {
        // uv: middle and radius of the round picture to show
        const n = 56;
        for (let i = 0; i < n; i++) {
          const a = (6.28319 * i) / n,
            b = (6.28319 * (i + 1)) / n,
            at = (t, m) => [cx + Math.cos(t) * r * m, cy + Math.sin(t) * r * m, z],
            ut = (t, m) => (uv ? [uv[0] + Math.cos(t) * uv[2] * m, uv[1] - Math.sin(t) * uv[2] * m] : [BL[0], BL[1]]);
          quad([at(0, 0), at(a, 1), at(b, 1), at(0, 0)], [ut(0, 0), ut(a, 1), ut(b, 1), ut(0, 0)], c, k);
        }
      };
    // ----- the look of it: a big owl crest with the score either side
    const steel = '#4a6c8e',
      spots = { goals: [-2.3, -0.2, 0.74, 1.02], shots: [2.3, -0.2, 0.74, 1.02], pips: [-0.64, 0.32, -1.72, 0.26], clock: null },
      art = (x) => {
        x.fillStyle = '#0a131c';
        x.fillRect(0, 0, 1536, 600);
        x.textAlign = 'center';
        x.textBaseline = 'middle';
        for (const [cx, l, c] of [
          [250, 'GOALS', '#ffb02e'],
          [1286, 'SHOTS', '#8fd0ff'],
        ]) {
          x.fillStyle = '#050a10';
          x.fillRect(cx - 250, 0, 500, 600);
          x.fillStyle = c;
          x.fillRect(cx - 250, 0, 500, 128);
          x.fillStyle = '#0a131c';
          x.font = '800 92px system-ui,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif';
          x.fillText(l, cx, 70);
        }
        for (let i = 0; i < 4; i++) x.drawImage(owlArt, 518, 50, 500, 500); // laid on a few times, which fills in the skate marks
        x.fillStyle = '#fff';
        x.fillRect(1550, 410, 60, 60);
        // lit segments, with the dark ones just showing behind
        const seg = ['abcdef', 'bc', 'abged', 'abgcd', 'fgbc', 'afgcd', 'afgedc', 'abc', 'abcdefg', 'abcdfg'],
          bar = { a: [0, 0, 1, 0], b: [1, 0, 1, 1], c: [1, 1, 1, 2], d: [0, 2, 1, 2], e: [0, 1, 0, 2], f: [0, 0, 0, 1], g: [0, 1, 1, 1] };
        [
          ['#ffb02e', '#ffe2a0'],
          ['#8fd0ff', '#e2f4ff'],
        ].forEach(([c, hi], r) => {
          const y0 = 612 + r * 204;
          x.fillStyle = '#050a10';
          x.fillRect(0, y0, 1480, 200);
          for (let n = 0; n < 10; n++)
            for (const k of 'abcdefg') {
              const on = seg[n].includes(k),
                [ax, ay, bx, by] = bar[k],
                X = n * 148 + 34,
                Y = y0 + 24,
                sx = 80,
                sy = 74,
                dx = (bx - ax) * sx,
                dy = (by - ay) * sy,
                l = Math.hypot(dx, dy),
                ux = dx / l,
                uy = dy / l,
                lean = (v) => -(v - 1) * 7;
              x.lineCap = 'round';
              for (const [w, s] of on
                ? [
                    [23, c],
                    [9, hi],
                  ]
                : [[20, 'rgba(120,150,180,.09)']]) {
                x.lineWidth = w;
                x.strokeStyle = s;
                x.beginPath();
                x.moveTo(X + ax * sx + ux * 14 + lean(ay), Y + ay * sy + uy * 14);
                x.lineTo(X + bx * sx - ux * 14 + lean(by), Y + by * sy - uy * 14);
                x.stroke();
              }
            }
        });
        // the last five: to come, saved, scored
        [
          ['#1b2c3c', 34],
          ['#5f7892', 58],
          ['#ffb02e', 66],
        ].forEach(([c, r], i) => {
          const X = 1500 + i * 180;
          x.fillStyle = '#0a131c';
          x.fillRect(X, 612, 170, 170);
          x.beginPath();
          x.arc(X + 85, 697, r, 0, 7);
          if (i == 1) {
            x.lineWidth = 20;
            x.strokeStyle = c;
            x.stroke();
          } else {
            x.fillStyle = c;
            x.fill();
          }
          if (i == 2) {
            x.fillStyle = '#ffe9b8';
            x.beginPath();
            x.arc(X + 85, 697, 32, 0, 7);
            x.fill();
          }
        });
      },
      body = () => {
        for (const s of [-1, 1]) {
          block(s * 2.3 - 1.12, s * 2.3 + 1.12, -0.98, 0.98, -0.9, -0.1, steel);
          face(s * 2.3 - 1.04, s * 2.3 + 1.04, -0.9, 0.9, -0.06, s < 0 ? [0, 0, 500, 600] : [1036, 0, 500, 600], '#fff');
          block(s * 2.5 - 0.035, s * 2.5 + 0.035, 0.98, 8, -0.535, -0.465, '#2b435b');
        }
        for (let i = 0; i < 40; i++) {
          // the crest is a drum, not a disc
          const a = (i / 40) * 6.28319,
            b = ((i + 1) / 40) * 6.28319,
            at = (t, z) => [Math.cos(t) * 1.62, Math.sin(t) * 1.62, z];
          quad([at(a, -0.55), at(b, -0.55), at(b, 0.02), at(a, 0.02)], BL, steel, 0.5 + 0.25 * Math.sin((a + b) / 2));
        }
        disc(0, 0, 1.62, 0.02, steel);
        disc(0, 0, 1.53, 0.03, '#ffb02e');
        disc(0, 0, 1.45, 0.045, '#fff', 1, [768, 300, 241]);
        block(-0.84, 0.84, -1.92, -1.5, -0.6, -0.04, '#0a131c');
        block(-0.88, 0.88, -1.96, -1.9, -0.6, 0, '#ffb02e', 0.9);
        block(-0.035, 0.035, 1.5, 8, -0.535, -0.465, '#2b435b');
      };
    // ----- end of the look
    const t = canvasTex(W, H, art);
    body();
    const fixed = Q.length;
    for (let i = 0; i < 11; i++) face(0, 0, 0, 0, 0.03, BL, '#fff'); // four digits, five lights, two clock hands
    const P = new Float32Array(Q.length * 12),
      U = new Float32Array(Q.length * 8),
      C = [],
      I = [],
      put = (i, p, uv) => {
        for (let k = 0; k < 4; k++) {
          P.set(p[k], i * 12 + k * 3);
          const [u, v] = Array.isArray(uv[0]) ? uv[k] : [uv[0] + (k == 1 || k == 2 ? uv[2] : 0), uv[1] + (k < 2 ? uv[3] : 0)];
          U[i * 8 + k * 2] = u / W;
          U[i * 8 + k * 2 + 1] = 1 - v / H;
        }
      };
    Q.forEach(([p, uv, c], i) => {
      put(i, p, uv);
      for (let k = 0; k < 4; k++) C.push(c.r, c.g, c.b);
      I.push(i * 4, i * 4 + 1, i * 4 + 2, i * 4, i * 4 + 2, i * 4 + 3);
    });
    const g = new T.BufferGeometry(),
      pa = new T.BufferAttribute(P, 3),
      ua = new T.BufferAttribute(U, 2);
    g.setAttribute('position', pa);
    g.setAttribute('uv', ua);
    g.setAttribute('color', new T.Float32BufferAttribute(C, 3));
    g.setIndex(I);
    const m = new T.Mesh(g, new T.MeshBasicMaterial({ map: t, vertexColors: true, side: T.DoubleSide, forceSinglePass: true }));
    m.position.set(0, 7.95, -10.2);
    m.scale.setScalar(0.79);
    m.rotation.x = 0.13;
    g.boundingSphere = new T.Sphere(V(0, 1, 0), 9);
    stands.add(m);
    let was = -1,
      seen = 0,
      mins = 0;
    const box = (cx, cy, w, h, z = 0.03) => [[cx - w / 2, cy - h / 2, z], [cx + w / 2, cy - h / 2, z], [cx + w / 2, cy + h / 2, z], [cx - w / 2, cy + h / 2, z]];
    return {
      t,
      show(goals, shots, last) {
        if (spots.clock && !(seen++ % 200)) mins = new Date().getMinutes();
        let key = (goals * 1000 + shots) * 60 + mins;
        for (const q of last) key = key * 3 + (q ? 2 : 1);
        if (key == was) return;
        was = key;
        let i = fixed;
        for (const [n, r, [cx, cy, w, h]] of [
          [goals % 100, 0, spots.goals],
          [shots % 100, 1, spots.shots],
        ]) {
          const d = n > 9 ? [(n / 10) | 0, n % 10] : [n];
          for (let k = 0; k < 2; k++) put(i++, k < d.length ? box(cx + (k - (d.length - 1) / 2) * w, cy, w, h) : box(cx, cy, 0, 0), k < d.length ? [d[k] * 148 + 1, 613 + r * 204, 146, 196] : BL);
        }
        const [x0, dx, y, s] = spots.pips;
        for (let k = 0; k < 5; k++) put(i++, box(x0 + k * dx, y, s, s, 0.03), [1500 + (k < last.length ? (last[k] ? 2 : 1) : 0) * 180 + 2, 614, 166, 166]);
        if (spots.clock) {
          // the clock keeps real time
          const [cx, cy, R] = spots.clock,
            now = new Date(),
            M = now.getMinutes() / 60;
          for (const [a, l, w] of [
            [((now.getHours() % 12) + M) / 12, 0.52, 0.075],
            [M, 0.8, 0.05],
          ]) {
            const s = Math.sin(a * 6.28319),
              c = Math.cos(a * 6.28319),
              at = (u, v) => [cx + s * u + c * v, cy + c * u - s * v, 0.05];
            put(i++, [at(-0.12 * R, -w * R), at(-0.12 * R, w * R), at(l * R, w * R * 0.5), at(l * R, -w * R * 0.5)], [BL[0] + 80, BL[1], 1, 1]);
          }
        }
        pa.needsUpdate = ua.needsUpdate = true;
      },
    };
  })();
