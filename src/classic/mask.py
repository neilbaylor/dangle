# an old moulded fibreglass mask, hand-painted in the club's colours: a thin shell shaped to his face, eye holes cut right through with the man behind them,
# punched air holes, a leather harness over his hair
cut("    // the edge of the opening, sitting on the mask","    head.position.set(0, 0.735, 0.07);",hold('mask','''    const Y0 = -0.06,
      Y1 = 0.36,
      W = 2048,
      H = 1024,
      A = (deg) => W / 2 + (deg / 360) * W,
      Yy = (v) => ((Y1 - v) / (Y1 - Y0)) * H,
      // half width and centre depth of the face, from chin to hairline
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
      WID = [[-0.035, 0.05], [-0.01, 0.078], [0.03, 0.101], [0.075, 0.121], [0.125, 0.136], [0.18, 0.143], [0.235, 0.136], [0.285, 0.112], [0.325, 0.066]],
      DEP = [[-0.035, 0.112], [-0.012, 0.15], [0.02, 0.166], [0.05, 0.163], [0.085, 0.168], [0.13, 0.17], [0.17, 0.164], [0.205, 0.172], [0.245, 0.162], [0.285, 0.132], [0.325, 0.078]],
      g2 = (x, w) => Math.exp(-(x * x) / (w * w)),
      face = (th, y) => {
        const w = row(WID, y),
          x = w * Math.sin(th),
          a = Math.abs(x),
          c = Math.max(0, Math.cos(th));
        let z = 0.004 + (row(DEP, y) - 0.004) * Math.pow(c, 0.86);
        z += 0.027 * g2(x, 0.017 + 0.05 * Math.max(0, 0.14 - y)) * smooth(0.083, 0.112, y) * smooth(0.205, 0.13, y); // nose
        z += 0.008 * g2(a - 0.05, 0.05) * g2(y - 0.203, 0.013); // brow
        z -= 0.011 * g2(a - 0.053, 0.034) * g2(y - 0.163, 0.021); // eye sockets
        z += 0.009 * g2(a - 0.074, 0.028) * g2(y - 0.114, 0.022); // cheekbones
        z += 0.006 * g2(x, 0.045) * g2(y - 0.062, 0.02); // mouth
        z -= 0.004 * g2(x, 0.05) * g2(y - 0.027, 0.008); // under the lip
        return [x, y, z];
      },
      eye = (x, y) => {
        // rounded, a little pointed at the outside corner
        const s = Math.sign(x) || 1,
          u = (Math.abs(x) - 0.0525) / 0.0315,
          v = (y - 0.1625 - (Math.abs(x) - 0.0525) * 0.16) / 0.0195;
        return Math.pow(Math.abs(u), 2.2) + Math.pow(Math.abs(v), 2) * (1 + 0.35 * Math.max(0, u)) - 1;
      },
      shellG = () => {
        const P = [],
          I = [],
          nu = 72,
          nv = 64,
          M = 1.42;
        for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) P.push(...face(-M + (2 * M * i) / nu, -0.035 + (0.36 * j) / nv));
        for (let j = 0; j < nv; j++)
          for (let i = 0; i < nu; i++) {
            const a = j * (nu + 1) + i;
            I.push(a, a + 1, a + nu + 1, a + 1, a + nu + 2, a + nu + 1);
          }
        const g = new T.BufferGeometry();
        g.setAttribute('position', new T.Float32BufferAttribute(P, 3));
        g.setIndex(I);
        g.computeVertexNormals();
        return slice(slice(g, eye)[1], (x, y) => Math.pow(Math.abs(x) / 0.03, 2.4) + Math.pow(Math.abs(y - 0.058 - x * x * 3) / 0.0062, 2) - 1)[1];
      },
      tex = canvasTex(W, H, (x) => {
        x.lineJoin = x.lineCap = 'round';
        x.fillStyle = '#efe5cc';
        x.fillRect(0, 0, W, H);
        // hand-laid fibreglass: faint cloth, yellowed low down and round the edge
        x.fillStyle = 'rgba(150,120,70,.07)';
        for (let i = 0; i < 1200; i++) x.fillRect(A(-85) + Math.random() * 970, Math.random() * H, 3, 16);
        for (let i = 0; i < 1200; i++) x.fillRect(A(-85) + Math.random() * 970, Math.random() * H, 16, 3);
        for (const s of [-1, 1]) {
          const g = x.createLinearGradient(A(s * 40), 0, A(s * 82), 0);
          g.addColorStop(0, 'rgba(150,108,56,0)');
          g.addColorStop(1, 'rgba(140,98,50,.5)');
          x.fillStyle = g;
          x.fillRect(s > 0 ? A(40) : A(-90), 0, A(90) - A(40), H);
        }
        {
          const g = x.createLinearGradient(0, Yy(0.05), 0, Yy(-0.035));
          g.addColorStop(0, 'rgba(150,108,56,0)');
          g.addColorStop(1, 'rgba(140,98,50,.42)');
          x.fillStyle = g;
          x.fillRect(0, Yy(0.05), W, 400);
        }
        const deg = (a, b) => {
            // where on the wrap a spot this far from the middle of the face lands
            const w = row(WID, b),
              p = face(Math.asin(clamp(a / w, -1, 1)), b);
            return (Math.atan2(p[0], p[2]) * 180) / Math.PI;
          },
          vent = (a, b, r = 13, sy = 1) => {
            const X = A(deg(a, b)),
              Y = Yy(b);
            x.beginPath();
            x.ellipse(X + 1, Y + 5, r + 5, (r + 5) * sy, 0, 0, 7);
            x.fillStyle = 'rgba(255,250,232,.9)';
            x.fill();
            x.beginPath();
            x.ellipse(X, Y, r + 2, (r + 2) * sy, 0, 0, 7);
            x.fillStyle = '#8a6a42';
            x.fill();
            x.beginPath();
            x.ellipse(X, Y + 1, r - 1, (r - 1) * sy, 0, 0, 7);
            x.fillStyle = '#1c120c';
            x.fill();
          };
        {
          // hand-painted in the club's colours: a green band over the brow with a red line under it, and a stripe down each jaw
          x.lineCap = 'butt';
          for (const [y, w, c] of [
            [0.274, 62, '#2f5d48'],
            [0.247, 13, '#9c3128'],
          ]) {
            x.strokeStyle = c;
            x.lineWidth = w;
            x.beginPath();
            for (let i = -20; i <= 20; i++) x.lineTo(A(deg((i / 20) * 0.128, y - Math.abs(i / 20) * 0.03)), Yy(y - Math.abs(i / 20) * 0.03));
            x.stroke();
          }
          for (const s of [-1, 1])
            for (const [o, w, c] of [
              [0, 34, '#2f5d48'],
              [0.021, 10, '#9c3128'],
            ]) {
              x.strokeStyle = c;
              x.lineWidth = w;
              x.beginPath();
              for (let i = 0; i <= 12; i++) {
                const t = i / 12,
                  b = 0.128 - t * 0.15;
                x.lineTo(A(deg(s * (0.118 - t * 0.085 + o), b)), Yy(b));
              }
              x.stroke();
            }
          x.lineCap = 'round';
          // brushed on by hand: thin in streaks where the bristles dragged, chipped back to the fibreglass here and there
          let q = 5;
          const rnd = () => (q = (q * 16807) % 2147483647) / 2147483647;
          x.strokeStyle = 'rgba(239,229,204,.2)';
          for (let i = 0; i < 90; i++) {
            const a = (rnd() - 0.5) * 0.23,
              b = 0.25 + rnd() * 0.045 - Math.abs(a) * 0.23;
            x.lineWidth = 2 + rnd() * 3;
            x.beginPath();
            x.moveTo(A(deg(a, b)), Yy(b));
            x.lineTo(A(deg(a + 0.02 + rnd() * 0.03, b)), Yy(b - 0.004));
            x.stroke();
          }
          x.fillStyle = '#e6dabd';
          for (let i = 0; i < 26; i++) {
            const a = (rnd() - 0.5) * 0.24,
              up = rnd() < 0.5,
              b = (up ? 0.3 : 0.238) - Math.abs(a) * 0.23 + (rnd() - 0.5) * 0.006;
            x.beginPath();
            x.ellipse(A(deg(a, b)), Yy(b), 5 + rnd() * 9, 3 + rnd() * 4, rnd() * 3, 0, 7);
            x.fill();
          }
        }
        for (const s of [-1, 1]) {
          // shade in the sockets
          const X = A(deg(s * 0.054, 0.165)),
            g = x.createRadialGradient(X, Yy(0.165), 60, X, Yy(0.165), 150);
          g.addColorStop(0, 'rgba(110,74,38,.55)');
          g.addColorStop(1, 'rgba(110,74,38,0)');
          x.fillStyle = g;
          x.fillRect(X - 160, Yy(0.165) - 160, 320, 320);
          // air holes: two rows low on each cheek, a few in the forehead
          for (const [a, b] of [
            [0.058, 0.098],
            [0.076, 0.101],
            [0.05, 0.079],
            [0.067, 0.08],
          ])
            vent(s * a, b, 13);
        }
        for (const a of [-0.018, 0, 0.018]) vent(a, 0.032, 10);
        // where pucks and sticks have caught it
        x.strokeStyle = 'rgba(30,22,16,.42)';
        for (const [a, b, c, d, w] of [
          [0.062, 0.228, 0.094, 0.214, 9],
          [0.068, 0.221, 0.09, 0.211, 5],
          [-0.094, 0.13, -0.072, 0.139, 8],
          [-0.03, 0.29, -0.006, 0.283, 8],
          [0.022, 0.012, 0.046, 0.02, 6],
        ]) {
          x.lineWidth = w;
          x.beginPath();
          x.moveTo(A(deg(a, b)), Yy(b));
          x.lineTo(A(deg(c, d)), Yy(d));
          x.stroke();
        }
        x.strokeStyle = 'rgba(120,84,44,.6)';
        x.lineWidth = 3;
        x.beginPath();
        for (const [a, b] of [
          [-0.05, 0.3],
          [-0.058, 0.283],
          [-0.05, 0.272],
          [-0.061, 0.256],
        ])
          x.lineTo(A(deg(a, b)), Yy(b));
        x.stroke();
      });
    head.add(inked(wrapRound(shellG(), Y0, Y1), artMat(0.42, tex)));
    const p = new Part(),
      HAIR = '#4b2f1d',
      LEA = '#6f4526',
      SK = '#d8a27a',
      BONE = '#e4d7b6',
      loop = (f, r, c, n) => {
        const L = [];
        for (let i = 0; i <= n; i++) L.push(f((i / n) * 6.28319));
        p.add(tube(L, r, n * 2), c);
      },
      onFace = (x, y, o = 0) => {
        const q = face(Math.asin(clamp(x / row(WID, y), -1, 1)), y);
        return [q[0], y, q[2] + o];
      };
    // thickness of the shell: a rolled edge round it and round each eye
    {
      const L = [],
        E = 1.42;
      for (let i = 0; i <= 14; i++) L.push(face(E, -0.035 + (0.36 * i) / 14));
      for (let i = 1; i < 8; i++) L.push(face(E - (2 * E * i) / 8, 0.325));
      for (let i = 14; i >= 0; i--) L.push(face(-E, -0.035 + (0.36 * i) / 14));
      for (let i = 1; i <= 8; i++) L.push(face(-E + (2 * E * i) / 8, -0.035));
      p.add(tube(L, 0.0058, 110), BONE);
    }
    for (const s of [-1, 1])
      loop(
        (t) => {
          const c = Math.cos(t),
            d = Math.sin(t),
            u = Math.sign(c) * Math.pow(Math.abs(c), 0.91),
            a = 0.0525 + u * 0.0318;
          return onFace(s * a, 0.1625 + (a - 0.0525) * 0.16 + (d * 0.0197) / Math.sqrt(1 + 0.35 * Math.max(0, u)), -0.001);
        },
        0.0036,
        BONE,
        22,
      );
    // the man inside
    p.add(ball(0.118, 28, 20), SK, [0, 0.135, 0.008], [0, 0, 0], [0.98, 1.2, 1.03]);
    for (const q of [-1, 1]) {
      p.add(ball(0.0225, 18, 12), '#fbf6ea', [q * 0.05, 0.162, 0.121], [0, q * 0.35, 0], [1.2, 0.8, 0.55])
        .add(ball(0.0118, 14, 10), '#4a6a5a', [q * 0.046, 0.161, 0.1325], [0, q * 0.25, 0], [1, 1, 0.45])
        .add(ball(0.0062, 8, 6), '#120b07', [q * 0.0455, 0.161, 0.1375], [0, 0, 0], [1, 1, 0.4])
        .add(ball(0.0265, 18, 10), '#b9805a', [q * 0.052, 0.1735, 0.1195], [0.25, q * 0.35, q * 0.22], [1.25, 0.46, 0.68])
        .add(box(0.05, 0.011, 0.014, 0.005), '#33200f', [q * 0.05, 0.1835, 0.1265], [0, q * 0.35, q * 0.24]);
      p.add(ball(0.03, 14, 10), SK, [q * 0.142, 0.14, -0.022], [0, q * 0.3, 0], [0.5, 1.2, 0.85]).add(ball(0.017, 10, 8), '#b9805a', [q * 0.153, 0.142, -0.018], [0, q * 0.3, 0], [0.4, 1.1, 0.8]);
    }
    // hair, combed back in locks, and sideburns
    p.add(ball(0.139, 34, 24), (x, y, z) => (Math.sin(x * 120 + z * 22) > 0.62 ? '#6a4429' : HAIR), [0, 0.176, -0.02], [0, 0, 0], [1.02, 1.1, 1.02]);
    p.add(ball(0.1, 24, 14), '#5a3823', [0.012, 0.268, -0.01], [0.25, 0, -0.1], [1.12, 0.66, 1.05]);
    for (const q of [-1, 1]) p.add(box(0.012, 0.075, 0.034, 0.006), HAIR, [q * 0.131, 0.108, 0.016], [0, q * 0.2, q * -0.12]);
    p.add(ball(0.085, 18, 12), SK, [0, 0.0, -0.005], [0, 0, 0], [1.05, 0.9, 1]);
    // harness: straps from the temples and jaw to a pad at the back, one over the top, riveted to the shell
    const strap = (L, w = 0.0125) => {
      const c = new T.CatmullRomCurve3(L.map((q) => V(...q))),
        n = 26,
        P = [],
        I = [];
      for (let i = 0; i <= n; i++) {
        const q = c.getPoint(i / n),
          t = c.getTangent(i / n),
          o = q.clone().sub(V(0, 0.16, -0.01)).normalize(),
          s = t.clone().cross(o).normalize();
        for (const [a, b] of [[-w, -0.002], [-w, 0.005], [w, 0.005], [w, -0.002]]) {
          const v = q.clone().addScaledVector(s, a).addScaledVector(o, b);
          P.push(v.x, v.y, v.z);
        }
        if (i < n) for (let k = 0; k < 4; k++) {
          const a = i * 4 + k,
            b = i * 4 + ((k + 1) % 4);
          I.push(a, b, a + 4, b, b + 4, a + 4);
        }
      }
      const g0 = new T.BufferGeometry();
      g0.setAttribute('position', new T.Float32BufferAttribute(P, 3));
      g0.setIndex(I);
      const g = g0.toNonIndexed();
      g.computeVertexNormals();
      g.setIndex([...Array(g.attributes.position.count).keys()]);
      p.add(g, LEA);
    };
    for (const q of [-1, 1]) {
      const a = face(q * 1.36, 0.232),
        b = face(q * 1.34, 0.085);
      strap([[a[0], a[1], a[2] + 0.012], [q * 0.147, 0.232, -0.03], [q * 0.108, 0.226, -0.112], [q * 0.03, 0.215, -0.166]]);
      strap([[b[0], b[1], b[2] + 0.012], [q * 0.143, 0.088, -0.03], [q * 0.112, 0.118, -0.105], [q * 0.03, 0.172, -0.162]]);
      for (const c of [a, b]) p.add(ball(0.0085, 10, 8), '#c2a05a', [c[0] * 1.012, c[1], c[2] + 0.014], [0, q * 1.3, 0], [1, 1, 0.55]);
    }
    strap([[0, 0.318, 0.094], [0, 0.345, 0.03], [0, 0.325, -0.07], [0, 0.262, -0.142], [0, 0.205, -0.17]], 0.0145);
    p.add(box(0.075, 0.07, 0.014, 0.012), LEA, [0, 0.193, -0.166], [0.1, 0, 0]);
    p.add(ball(0.0085, 10, 8), '#c2a05a', [0, 0.316, 0.1], [-0.9, 0, 0], [1, 1, 0.55]);
    head.add(p.build(true, shiny));
'''))
