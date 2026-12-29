# an old moulded fibreglass mask: the horned owl. A hooked beak moulded on the nose, brow feathers swept up into two horns, gold round the eyes
cut("    // the edge of the opening, sitting on the mask","    head.position.set(0, 0.735, 0.07);",hold('mask','''    const Y0 = -0.06,
      Y1 = 0.36,
      W = 2048,
      H = 1024,
      M = 1.42, // how far round the head the shell goes, rad
      row = (T, y) => {
        let i = 1;
        while (i < T.length - 1 && y > T[i][0]) i++;
        const a = T[Math.max(0, i - 2)],
          b = T[i - 1],
          c = T[i],
          d = T[Math.min(T.length - 1, i + 1)],
          t = clamp((y - b[0]) / (c[0] - b[0]), 0, 1),
          m0 = ((c[1] - a[1]) / (c[0] - a[0])) * (c[0] - b[0]),
          m1 = ((d[1] - b[1]) / (d[0] - b[0])) * (c[0] - b[0]);
        return b[1] * (2 * t * t * t - 3 * t * t + 1) + m0 * (t * t * t - 2 * t * t + t) + c[1] * (3 * t * t - 2 * t * t * t) + m1 * (t * t * t - t * t);
      },
      g2 = (x, w) => Math.exp(-(x * x) / (w * w)),
      WID = [[-0.035, 0.05], [-0.01, 0.076], [0.03, 0.099], [0.075, 0.121], [0.12, 0.14], [0.17, 0.145], [0.235, 0.137], [0.285, 0.114], [0.325, 0.07]],
      DEP = [[-0.035, 0.118], [-0.012, 0.156], [0.02, 0.169], [0.05, 0.163], [0.085, 0.165], [0.13, 0.168], [0.17, 0.166], [0.205, 0.172], [0.245, 0.164], [0.285, 0.137], [0.325, 0.084]],
      beak = (y) => 0.0195 * smooth(0.192, 0.15, y) * smooth(0.086, 0.112, y) + 0.004, // its half width
      browY = (a) => 0.187 + 0.42 * a,
      rel = (x, y) => {
        const a = Math.abs(x);
        return (
          0.036 * Math.exp(-Math.sqrt(x * x + 0.000012) / (0.0165 + 0.012 * smooth(0.15, 0.1, y))) * smooth(0.087, 0.105, y) * smooth(0.235, 0.135, y) + // the beak, sharp down its middle, hooked at the end
          0.017 * g2(y - browY(a), 0.014) * smooth(0.13, 0.085, a) - // the brow, down in the middle and up at the sides
          0.007 * g2(a - 0.054, 0.034) * g2(y - 0.158, 0.02) +
          0.013 * g2(a - 0.08, 0.026) * g2(y - 0.116, 0.019) - // cheekbones
          0.008 * g2(a - 0.066, 0.026) * g2(y - 0.066, 0.022) + // hollow under them
          0.009 * g2(x, 0.034) * g2(y - 0.004, 0.02) - // chin
          0.005 * g2(x, 0.05) * g2(y - 0.032, 0.009)
        );
      },
      TOP = (k) => mix(0.322, 0.268, smooth(0.2, 1, k)),
      LOW = (k) => mix(-0.035, 0.034, Math.pow(k, 2.6)),
      eye = (x, y) => {
        // a rounded almond with its top edge cut straight, low at the nose: a scowl
        const u = (x - 0.0525) / 0.0355,
          v = (y - 0.16 - (x - 0.0525) * 0.16) / 0.0215;
        return Math.max(Math.pow(Math.pow(Math.abs(u), 2.3) + Math.pow(Math.abs(v), 2.1), 0.46) - 1, (y - 0.1695 - (x - 0.0525) * 0.4) / 0.021);
      },
      mouth = (x, y) => Math.pow(Math.pow(Math.abs(x) / 0.033, 2.4) + Math.pow(Math.abs(y - 0.056 + x * x * 5) / 0.0066, 2), 0.5) - 1,
      BASE = '#efe2c2',
      EDGE = '#6f4526',
      RIM = '#22160e',
      IRIS = '#dc9a2c',
      HAIR = ['#4b2f1d', '#6a4429', '#2c1a10'],
      DARK = 95,
      face = (th, y) => {
        const w = row(WID, y),
          x = w * Math.sin(th),
          c = Math.max(0, Math.cos(th));
        return [x, y, 0.004 + (row(DEP, y) - 0.004) * Math.pow(c, 0.86) + rel(x, y) * Math.min(1, c * 2.6)];
      },
      at = (x, y) => Math.asin(clamp(x / row(WID, y), -0.999, 0.999)),
      // a place on the shell, `o` metres out from it
      on = (x, y, o = 0) => {
        const t = at(x, y),
          p = V(...face(t, y));
        if (!o) return p;
        const n = V(...face(t + 0.03, y)).sub(p).cross(V(...face(t, y + 0.004)).sub(p)).normalize();
        return p.addScaledVector(n, o);
      },
      // the outline of a hole (f = 0), found by walking out from its middle: [x, y, and the way out]
      ring = (f, cx, cy, n, wide = 1.5) =>
        Array.from({ length: n }, (_, i) => {
          const q = (i / n) * 6.28319,
            h = Math.hypot(Math.cos(q) * wide, Math.sin(q)),
            c = (Math.cos(q) * wide) / h,
            d = Math.sin(q) / h;
          let lo = 0,
            hi = 0.08;
          for (let k = 0; k < 18; k++) {
            const r = (lo + hi) / 2;
            f(cx + c * r, cy + d * r) < 0 ? (lo = r) : (hi = r);
          }
          const x = cx + c * lo,
            y = cy + d * lo,
            e = 0.0012,
            a = f(x + e, y) - f(x - e, y),
            b = f(x, y + e) - f(x, y - e),
            l = Math.hypot(a, b) || 1;
          return [x, y, a / l, b / l];
        }),
      // a moulded lip round a hole: R = [how far out from the edge of the hole, how far off the shell], from the outside in
      lip = (L, R, s = 1, cut = 0) => {
        const P = [],
          I = [],
          n = L.length;
        for (const [d, o] of R)
          for (const [x, y, a, b] of L) {
            const v = on(s * (x + a * d), y + b * d, o);
            P.push(v.x, v.y, v.z);
          }
        for (let k = 0; k < R.length - 1; k++)
          for (let i = 0; i < n; i++) {
            const a = k * n + i,
              b = k * n + ((i + 1) % n);
            s > 0 ? I.push(a, b, a + n, b, b + n, a + n) : I.push(a, a + n, b, b, a + n, b + n);
          }
        const g = new T.BufferGeometry();
        g.setAttribute('position', new T.Float32BufferAttribute(P, 3));
        g.setIndex(I);
        g.computeVertexNormals();
        // small work, smaller than the ink line is wide: facing mostly straight out, so the line doesn't fold over itself in the corners
        for (let i = 0, N = g.attributes.normal; i < N.count; i++) {
          const v = V(N.getX(i), N.getY(i), N.getZ(i)).multiplyScalar(cut ? 0 : 0.26).add(V(0, 0, 0.6)).normalize();
          N.setXYZ(i, v.x, v.y, v.z);
        }
        return g;
      },
      shellG = () => {
        const P = [],
          I = [],
          nu = 80,
          nv = 62;
        for (let j = 0; j <= nv; j++)
          for (let i = 0; i <= nu; i++) {
            const u = (2 * i) / nu - 1, // finer in the middle, where the nose and the eyes are
              k = Math.abs(u);
            P.push(...face(M * u * (0.72 + 0.28 * u * u), mix(LOW(k), TOP(k), j / nv)));
          }
        for (let j = 0; j < nv; j++)
          for (let i = 0; i < nu; i++) {
            const a = j * (nu + 1) + i;
            I.push(a, a + 1, a + nu + 1, a + 1, a + nu + 2, a + nu + 1);
          }
        const g = new T.BufferGeometry();
        g.setAttribute('position', new T.Float32BufferAttribute(P, 3));
        g.setIndex(I);
        g.computeVertexNormals();
        const o = wrapRound(slice(slice(g, (x, y) => eye(Math.abs(x), y))[1], mouth)[1], Y0, Y1),
          p = o.attributes.position,
          C = o.attributes.color,
          U = o.attributes.uv;
        // hollows are darker and ridges paler, worked out from the moulding, so his features still read from the far end of the rink; the picture covers the front half only, twice as fine
        for (let i = 0; i < p.count; i++) {
          const x = p.getX(i),
            y = p.getY(i);
          let s = -rel(x, y);
          for (let k = 0; k < 8; k++) s += rel(x + Math.cos(k * 0.7854) * 0.014, y + Math.sin(k * 0.7854) * 0.014) / 8;
          const v = clamp(1 - s * (s > 0 ? DARK : 14), 0.34, 1.1);
          C.setXYZ(i, Math.pow(v, 0.85), v, Math.pow(v, 1.2));
          U.setX(i, clamp(0.5 + (U.getX(i) - 0.5) * 2, 0.002, 0.998));
        }
        return o;
      },
      tex = canvasTex(W, H, (x) => {
        const INKY = '#22160e',
          Yy = (v) => ((Y1 - v) / (Y1 - Y0)) * H,
          X = (a, b) => {
            const p = face(at(a, b), b);
            return W / 2 + (Math.atan2(p[0], p[2]) / Math.PI) * W;
          },
          // paint in the mask's own metres: a line through points, smooth but for those marked as corners (third number)
          path = (L, s = 1, shut = 1) => {
            const n = L.length;
            x.beginPath();
            for (let i = 0; i < (shut ? n : n - 1); i++) {
              const g = (k) => (shut ? L[(k + n) % n] : L[clamp(k, 0, n - 1)]),
                a = g(i - 1),
                b = g(i),
                c = g(i + 1),
                d = g(i + 2);
              for (let j = i ? 1 : 0; j <= 12; j++) {
                const t = j / 12,
                  v = [0, 1].map((k) => {
                    const m0 = b[2] ? c[k] - b[k] : (c[k] - a[k]) / 2,
                      m1 = c[2] ? c[k] - b[k] : (d[k] - b[k]) / 2;
                    return b[k] * (2 * t * t * t - 3 * t * t + 1) + m0 * (t * t * t - 2 * t * t + t) + c[k] * (3 * t * t - 2 * t * t * t) + m1 * (t * t * t - t * t);
                  });
                x.lineTo(X(s * v[0], v[1]), Yy(v[1]));
              }
            }
            shut && x.closePath();
          },
          fill = (c) => ((x.fillStyle = c), x.fill()),
          line = (c, mm) => {
            x.save();
            x.scale(1.5, 1); // (a millimetre is half as wide again across as it is up)
            x.strokeStyle = c;
            x.lineWidth = mm * 2.44;
            x.stroke();
            x.restore();
          },
          oval = (a, b, rx, ry, r = 0) =>
            Array.from({ length: 12 }, (_, i) => {
              const c = Math.cos(i * 0.5236) * rx,
                d = Math.sin(i * 0.5236) * ry;
              return [a + c * Math.cos(r) - d * Math.sin(r), b + c * Math.sin(r) + d * Math.cos(r)];
            }),
          soft = (a, b, rx, ry, c, k) => {
            // a soft shade: c is 'r,g,b'
            x.save();
            x.translate(X(a, b), Yy(b));
            x.scale(rx * 3700, ry * 2440);
            const g = x.createRadialGradient(0, 0, 0.25, 0, 0, 1);
            g.addColorStop(0, `rgba(${c},${k})`);
            g.addColorStop(1, `rgba(${c},0)`);
            x.fillStyle = g;
            x.fillRect(-1, -1, 2, 2);
            x.restore();
          },
          // a brush stroke or feather: fat in the middle, pointed at the far end
          flick = (a, b, c, d, w, s = 1) => {
            const l = Math.hypot(c - a, d - b),
              n = (-(d - b) / l) * w,
              m = ((c - a) / l) * w;
            path([[a, b], [a + (c - a) * 0.35 + n, b + (d - b) * 0.35 + m], [c, d, 1], [a + (c - a) * 0.35 - n, b + (d - b) * 0.35 - m]], s);
          },
          // an air hole: a long slot cut on the slant
          slot = (a, b, l, w, r, s = 1) => {
            path(oval(a, b, l + 0.0022, w + 0.0022, r), s);
            fill('rgba(70,42,20,.8)');
            path(oval(a + 0.0006, b - 0.0014, l + 0.001, w + 0.001, r), s);
            fill('rgba(255,244,214,.75)');
            path(oval(a, b, l, w, r), s);
            fill('#1a100a');
          };
        let q = 5;
        const rnd = () => (q = (q * 16807) % 2147483647) / 2147483647,
          // knocked back to what is under the paint
          chip = (a, b, r, c) => {
            const k = 6 + ((rnd() * 3) | 0);
            path(Array.from({ length: k }, (_, i) => {
              const t = (i / k) * 6.283,
                e = r * (0.55 + rnd() * 0.75);
              return [a + Math.cos(t) * e * 1.5, b + Math.sin(t) * e * 0.8, 1];
            }));
            fill(c);
          },
          // brushed on by hand: broad dry streaks along the stroke, inside whatever is clipped
          brushed = (c, n, a0, a1, b0, b1, dx, dy) => {
            for (let i = 0; i < n; i++) {
              const a = mix(a0, a1, rnd()),
                b = mix(b0, b1, rnd()),
                k = 0.6 + rnd();
              flick(a, b, a + dx * k, b + dy * k, 0.0008 + rnd() * 0.0012);
              fill(c);
            }
          };
        x.lineJoin = x.lineCap = 'round';
        x.fillStyle = BASE;
        x.fillRect(0, 0, W, H);
        // hand-laid cloth showing faintly through the resin
        x.fillStyle = 'rgba(140,108,60,.055)';
        for (let i = 0; i < 700; i++) x.fillRect(rnd() * W, rnd() * H, 7, 30);
        for (let i = 0; i < 700; i++) x.fillRect(rnd() * W, rnd() * H, 46, 5);
        for (const s of [-1, 1]) soft(s * 0.142, 0.13, 0.03, 0.2, '128,84,38', 0.55);
        soft(0, -0.04, 0.12, 0.06, '128,84,38', 0.5);
        const GRN = '#234a34',
          GRN2 = '#386b4c',
          GLD = '#dca545';
        // gold round the eyes
        for (const s of [-1, 1]) {
          path([[0.006, 0.15], [0.02, 0.131], [0.05, 0.1235], [0.083, 0.133], [0.1, 0.158], [0.108, 0.19], [0.112, 0.225], [0.06, 0.21]], s);
          fill(GLD);
          line(INKY, 3.4);
          soft(s * 0.0525, 0.16, 0.05, 0.036, '96,44,10', 0.75);
          // cheek feathers, big enough to count from the blue line
          for (const [a, b, c, d, w] of [
            [0.113, 0.128, 0.095, 0.1, 0.005],
            [0.093, 0.114, 0.075, 0.086, 0.005],
            [0.115, 0.094, 0.095, 0.064, 0.005],
            [0.093, 0.08, 0.073, 0.051, 0.005],
            [0.105, 0.059, 0.083, 0.031, 0.0048],
          ]) {
            flick(a, b, c, d, w, s);
            fill(GRN);
          }
        }
        // the brow: one shape from the beak out to the tips of both horns
        const R = [[0, 0.163, 1], [0.02, 0.181], [0.052, 0.194], [0.088, 0.214], [0.119, 0.258, 1], [0.102, 0.258, 1], [0.104, 0.28, 1], [0.086, 0.274, 1], [0.08, 0.299, 1], [0.066, 0.268], [0.044, 0.25], [0.018, 0.238], [0, 0.222, 1]],
          brow = R.concat(R.slice(1, -1).reverse().map(([a, b, c]) => [-a, b, c]));
        path(brow);
        line(INKY, 9);
        path(brow);
        line(GLD, 5.6);
        path(brow);
        fill(GRN);
        x.save();
        path(brow);
        x.clip();
        for (const s of [-1, 1])
          for (const [a, b, c, d, w] of [
            [0.012, 0.203, 0.055, 0.226, 0.0042],
            [0.036, 0.206, 0.088, 0.246, 0.0044],
            [0.066, 0.216, 0.11, 0.26, 0.004],
            [0.05, 0.236, 0.092, 0.284, 0.004],
          ]) {
            flick(a, b, c, d, w, s);
            fill(GRN2);
          }
        x.restore();
        // the beak
        const B = [[0, 0.184, 1], [0.0095, 0.16], [0.0185, 0.133], [0.0165, 0.108], [0, 0.0865, 1], [-0.0165, 0.108], [-0.0185, 0.133], [-0.0095, 0.16]];
        path(B);
        line(INKY, 5);
        path(B);
        fill('#c98a2b');
        path([[0, 0.182, 1], [0.0045, 0.15], [0.006, 0.12], [0, 0.092, 1], [-0.006, 0.12], [-0.0045, 0.15]]);
        fill('#f0c263');
        for (const s of [-1, 1]) {
          flick(0.0115, 0.127, 0.0085, 0.117, 0.0018, s);
          fill(INKY);
          slot(0.031, 0.094, 0.0075, 0.0032, 0.85, s);
          slot(0.043, 0.082, 0.0075, 0.0032, 0.85, s);
        }
        // forehead: three small feathers
        flick(0, 0.255, 0, 0.294, 0.0052);
        fill(GRN);
        for (const s of [-1, 1]) {
          flick(0.017, 0.264, 0.032, 0.296, 0.0046, s);
          fill(GRN);
        }
        // knocks
        for (const [a, b, r] of [[0.06, 0.2, 0.003], [-0.085, 0.262, 0.0042], [-0.03, 0.243, 0.0035], [0.1, 0.232, 0.0034], [-0.1, 0.2, 0.0035], [0.012, 0.1, 0.0026], [-0.093, 0.1, 0.003]]) chip(a, b, r, '#e2d3ae');
      });
    head.add(inked(shellG(), artMat(0.42, tex)));
    const p = new Part(),
      SK = '#d8a27a',
      SKD = '#8a5638',
      BRASS = '#d0a24a',
      WHITE = '#fffaf0',
      GAZE = 0.0035, // how far in from the middle his eyes are turned: on the puck
      LEA = '#6f4526',
      // a round patch facing one way, built from rings: [radius, how far out, colour]. Open at the back, so it carries its own dark edge and gets no ink line
      patch = (v, n, R, sx = 1, sy = 1, m = 14) => {
        const z = V(...n).normalize(),
          a = V(0, 1, 0).cross(z).normalize(),
          b = z.clone().cross(a);
        for (let k = 1; k < R.length; k++) {
          const P = [],
            N = [],
            I = [];
          for (const [r, o] of [R[k - 1], R[k]])
            for (let i = 0; i < m; i++) {
              const q = (i / m) * 6.28319,
                u = V(...v).addScaledVector(a, Math.cos(q) * r * sx).addScaledVector(b, Math.sin(q) * r * sy).addScaledVector(z, o),
                t = z.clone().multiplyScalar(1.2).addScaledVector(a, Math.cos(q) * r / R[R.length - 1][0]).addScaledVector(b, Math.sin(q) * r / R[R.length - 1][0]).normalize();
              P.push(u.x, u.y, u.z);
              N.push(t.x, t.y, t.z);
            }
          for (let i = 0; i < m; i++) {
            const c = i,
              d = (i + 1) % m;
            if (R[k - 1][0]) I.push(c, c + m, d);
            I.push(d, c + m, d + m);
          }
          const g = new T.BufferGeometry();
          g.setAttribute('position', new T.Float32BufferAttribute(P, 3));
          g.setAttribute('normal', new T.Float32BufferAttribute(N, 3));
          g.setIndex(I);
          p.add(g, R[k][2]);
        }
      },
      rivet = (x, y, o = 0.001, r = 0.0062) => {
        const v = on(x, y, o),
          n = on(x, y, o + 0.01).sub(v);
        patch([v.x, v.y, v.z], [n.x, n.y, n.z], [[0, r * 0.6, BRASS], [r * 0.45, r * 0.55, '#f0d48c'], [r, 0.0004, BRASS], [r * 1.42, 0.0002, '#22160e']]);
      };
    // the thickness of the shell: a rolled edge right round it
    {
      const L = [],
        e = (u, k) => face(M * u, mix(LOW(Math.abs(u)), TOP(Math.abs(u)), k));
      for (let i = 0; i <= 12; i++) L.push(e(1, i / 12));
      for (let i = 1; i < 12; i++) L.push(e(1 - i / 6, 1));
      for (let i = 12; i >= 0; i--) L.push(e(-1, i / 12));
      for (let i = 1; i <= 22; i++) L.push(e(-1 + i / 11, 0));
      p.add(tube(L, 0.0068, 120), EDGE);
    }
    // and at the holes: a raised lip, then the cut edge going back in, dark
    const EL = ring(eye, 0.0525, 0.16, 40);
    for (const s of [-1, 1]) {
      p.add(lip(EL, [[0.0072, -0.0012], [0.005, 0.0024], [0.0022, 0.0034], [0, 0.0014]], s), RIM);
      p.add(lip(EL, [[0, 0.0014], [-0.0012, -0.004], [-0.0014, -0.013]], s, 1), '#2a190f');
    }
    const ML = ring(mouth, 0, 0.056, 30, 5);
    p.add(lip(ML, [[0.0058, -0.001], [0.0038, 0.002], [0.0016, 0.0028], [0, 0.001]]), '#e2d2ab').add(lip(ML, [[0, 0.001], [-0.001, -0.004], [-0.001, -0.012]], 1, 1), '#2a190f');
    // the man inside: his eyes fill the holes, looking at you from under a shadow
    p.add(ball(0.118, 26, 18), (x, y, z) => (z > 0.02 && y > 0.1 && y < 0.21 ? SKD : z > 0.05 && y < 0.09 ? '#3a2114' : SK), [0, 0.135, 0.002], [0, 0, 0], [0.98, 1.2, 0.94]);
    for (const q of [-1, 1]) {
      const x = q * 0.0515,
        y = 0.1575,
        d = [q * 0.22, 0, 1];
      patch([x, y, 0.121], d, [[0, 0.0128, WHITE], [0.014, 0.0114, WHITE], [0.024, 0.0076, (a, b) => (b > y + 0.009 ? '#8d7655' : WHITE)], [0.0325, -0.002, (a, b) => (b > y + 0.006 ? '#7a6143' : '#e6d8bc')]], 1, 0.74, 28);
      const e = q * GAZE;
      patch([x - e, y + 0.0032, 0.1345], [0, 0, 1], [[0, 0.0012, '#0d0705'], [0.0062, 0.0012, '#0d0705'], [0.0063, 0.0012, IRIS], [0.0118, 0.0006, IRIS], [0.0119, 0.0006, '#2a170c'], [0.0142, 0, '#2a170c']], 1, 1, 20);
      patch([x - e - 0.0045, y + 0.0055, 0.1365], [0, 0, 1], [[0, 0, '#fffaf0'], [0.0026, 0, '#fffaf0']], 1, 1, 8);
      p.add(ball(0.03, 14, 10), SK, [q * 0.142, 0.14, -0.022], [0, q * 0.3, 0], [0.5, 1.3, 0.8]).add(ball(0.017, 10, 8), '#a86f4c', [q * 0.153, 0.144, -0.018], [0, q * 0.3, 0], [0.4, 1.25, 0.8]);
    }
    p.add(ball(0.085, 18, 12), SK, [0, 0.0, -0.005], [0, 0, 0], [1.05, 0.9, 1]);
    // his hair, combed straight back in thick locks, and sideburns
    {
      const lock = (x, z) => Math.abs(Math.sin((x + 0.012 + z * 0.12) * 98));
      p.add(
        warp(new T.SphereGeometry(0.139, 30, 40).rotateZ(Math.PI / 2), (x, y, z) => {
          const k = 0.975 + 0.055 * Math.sqrt(lock(x, z));
          return [x * 1.01 * k, y * 1.1 * k + 0.18, z * 1.02 * k - 0.02];
        }),
        (x, y, z) => (lock(x / 1.02, (z + 0.02) / 1.02) < 0.45 ? HAIR[2] : HAIR[(Math.floor((x + 1.012 + z * 0.12) * 31.2) % 3 ? 0 : 1)]),
      );
      for (const q of [-1, 1]) p.add(box(0.014, 0.078, 0.036, 0.006), HAIR[0], [q * 0.131, 0.108, 0.012], [0, q * 0.2, q * -0.12]);
    }
    // the harness: leather straps from the temples and the jaw to a pad at the back, one over the top, each buckled in brass
    const strap = (L, w = 0.0125, c = LEA) => {
        const k = new T.CatmullRomCurve3(L.map((q) => V(...q))),
          n = 20,
          P = [],
          I = [];
        for (let i = 0; i <= n; i++) {
          const q = k.getPoint(i / n),
            t = k.getTangent(i / n),
            o = q.clone().sub(V(0, 0.16, -0.01)).normalize(),
            s = t.clone().cross(o).normalize();
          for (const [a, b] of [[-w, -0.002], [-w, 0.0055], [w, 0.0055], [w, -0.002]]) {
            const v = q.clone().addScaledVector(s, a).addScaledVector(o, b);
            P.push(v.x, v.y, v.z);
          }
          if (i < n)
            for (let j = 0; j < 4; j++) {
              const a = i * 4 + j,
                b = i * 4 + ((j + 1) % 4);
              I.push(a, b, a + 4, b, b + 4, a + 4);
            }
        }
        const g0 = new T.BufferGeometry();
        g0.setAttribute('position', new T.Float32BufferAttribute(P, 3));
        I.push(0, 3, 2, 0, 2, 1, n * 4, n * 4 + 1, n * 4 + 2, n * 4, n * 4 + 2, n * 4 + 3);
        g0.setIndex(I);
        g0.computeVertexNormals();
        p.add(g0, c);
        return k;
      },
      // a square buckle lying on a strap, t of the way along it
      buckle = (k, t, w = 0.0175) => {
        const q = k.getPoint(t),
          d = k.getTangent(t),
          o = q.clone().sub(V(0, 0.16, -0.01)).normalize(),
          s = d.clone().cross(o).normalize(),
          C = (a, b) => q.clone().addScaledVector(d, a * 0.0135).addScaledVector(s, b * w).addScaledVector(o, 0.008).toArray();
        p.add(tube([C(-1, -1), C(0, -1.06), C(1, -1), C(1.06, 0), C(1, 1), C(0, 1.06), C(-1, 1), C(-1.06, 0), C(-1, -1)], 0.0034, 20), BRASS).add(tube([C(-1, 0), C(0, 0), C(1.1, 0)], 0.0028, 3), BRASS);
      };
    for (const q of [-1, 1]) {
      const a = on(q * 0.1235, 0.236, 0.003),
        b = on(q * 0.112, 0.083, 0.003);
      buckle(strap([[a.x, a.y, a.z], [q * 0.143, 0.236, 0.022], [q * 0.1465, 0.233, -0.03], [q * 0.108, 0.226, -0.112], [q * 0.03, 0.215, -0.166]]), 0.64);
      buckle(strap([[b.x, b.y, b.z], [q * 0.134, 0.082, 0.02], [q * 0.143, 0.088, -0.03], [q * 0.112, 0.118, -0.105], [q * 0.03, 0.172, -0.162]]), 0.64);
      rivet(q * 0.1235, 0.236, 0.0092, 0.0068);
      rivet(q * 0.112, 0.083, 0.0092, 0.0068);
    }
    {
      const y = TOP(0) - 0.012,
        a = on(0, y, 0.004);
      strap([[0, a.y, a.z], [0, 0.343, 0.045], [0, 0.352, -0.01], [0, 0.325, -0.085], [0, 0.262, -0.15], [0, 0.205, -0.178]], 0.0145);
      rivet(0, y + 0.002, 0.0102, 0.0072);
    }
    p.add(box(0.075, 0.07, 0.014, 0.012), LEA, [0, 0.193, -0.17], [0.1, 0, 0]);
    head.add(p.build(true, shiny));
'''))
