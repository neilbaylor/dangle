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
      disc = (cx, cy, r, z, c, k = 1, uv, a0 = 0, a1 = 6.28319, n = 56) => {
        // uv: middle and radius of the round picture to show
        for (let i = 0; i < n; i++) {
          const a = a0 + ((a1 - a0) * i) / n,
            b = a0 + ((a1 - a0) * (i + 1)) / n,
            at = (t, m) => [cx + Math.cos(t) * r * m, cy + Math.sin(t) * r * m, z],
            ut = (t, m) => (uv ? [uv[0] + Math.cos(t) * uv[2] * m, uv[1] - Math.sin(t) * uv[2] * m] : [BL[0], BL[1]]);
          quad([at(0, 0), at(a, 1), at(b, 1), at(0, 0)], [ut(0, 0), ut(a, 1), ut(b, 1), ut(0, 0)], c, k);
        }
      };
    // ----- the look of it
    const spots = { goals: [-2.13, -0.16, 0.86, 1.2], shots: [2.13, -0.16, 0.86, 1.2], pips: [-1.12, 0.56, -1.66, 0.42] },
      art = (x) => {
        const F = 'system-ui,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif',
          G = x.createLinearGradient(0, 0, 0, 600);
        G.addColorStop(0, '#132434');
        G.addColorStop(1, '#0a131c');
        x.fillStyle = G;
        x.fillRect(0, 0, 1536, 600);
        x.textAlign = 'center';
        x.textBaseline = 'middle';
        for (const [cx, l, c] of [
          [257, 'GOALS', '#ffb02e'],
          [1279, 'SHOTS', '#8fd0ff'],
        ]) {
          x.fillStyle = '#050a10';
          x.beginPath();
          x.roundRect(cx - 222, 26, 444, 548, 34);
          x.fill();
          x.lineWidth = 7;
          x.strokeStyle = '#33506c';
          x.stroke();
          x.fillStyle = c;
          x.beginPath();
          x.roundRect(cx - 222, 26, 444, 112, [34, 34, 0, 0]);
          x.fill();
          x.fillStyle = '#0a131c';
          x.font = `800 86px ${F}`;
          x.fillText(l, cx, 87);
        }
        // the owl on its own screen
        {
          const g = x.createRadialGradient(768, 300, 60, 768, 300, 330);
          g.addColorStop(0, '#2f62c9');
          g.addColorStop(1, '#0f2350');
          x.fillStyle = g;
          x.beginPath();
          x.roundRect(504, 26, 528, 548, 34);
          x.fill();
          x.strokeStyle = '#33506c';
          x.stroke();
          x.drawImage(owlArt, 524, 56, 488, 488);
        }
        // wings: feathers fanning back
        x.save();
        x.beginPath();
        x.rect(1548, 0, 488, 400);
        x.clip();
        x.fillStyle = '#1c3f9e';
        x.fillRect(1548, 0, 488, 400);
        for (const [i, c] of [
          [0, '#ffb02e'],
          [1, '#fff4e0'],
          [2, '#2a5bd7'],
          [3, '#1c3f9e'],
          [4, '#ffb02e'],
          [5, '#2a5bd7'],
        ]) {
          x.fillStyle = c;
          x.beginPath();
          x.moveTo(1548, -170 + i * 92);
          x.lineTo(2048, -20 + i * 92);
          x.lineTo(2048, 500);
          x.lineTo(1548, 500);
          x.fill();
        }
        x.restore();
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
        const S = '#3c5a78',
          D = '#16283a',
          g = '#ffb02e';
        block(-3.3, 3.3, -1.3, 1.3, -1.5, -0.03, D);
        face(-3.2, 3.2, -1.25, 1.25, 0, [0, 0, 1536, 600], '#fff');
        for (const s of [-1, 1]) {
          const a = [s * 3.24, 0.01],
            b = [s * 4.5, -1.02],
            P = (q, y) => [q[0], y, q[1]];
          quad([P(a, -1.18), P(b, -1.02), P(b, 1.02), P(a, 1.18)], s < 0 ? [1548, 0, 488, 400] : [1548, 0, 488, 400], '#fff', 0.72);
          quad([P(a, 1.18), P(b, 1.02), P(b, 1.12), P(a, 1.3)], BL, S);
          quad([P(a, -1.3), P(b, -1.12), P(b, -1.02), P(a, -1.18)], BL, S, 0.7);
          quad([P(a, -1.3), P(b, -1.12), [s * 3.2, -1.12, -1.5], [s * 3.2, -1.3, -1.5]], BL, D, 0.6);
        }
        block(-3.3, 3.3, 1.25, 1.36, -1.5, 0.05, S);
        block(-3.3, 3.3, 1.36, 1.41, -1.4, 0.02, g);
        block(-3.3, 3.3, -1.36, -1.25, -1.5, 0.05, S, 0.85);
        for (const s of [-1, 1]) block(s * 3.24 - 0.05, s * 3.24 + 0.05, -1.25, 1.25, -0.1, 0.04, S, 0.9);
        // a smaller strip slung underneath for the last five shots
        block(-1.62, 1.62, -1.98, -1.36, -1.1, -0.06, '#0a131c');
        block(-1.66, 1.66, -2.03, -1.97, -1.1, -0.03, g, 0.8);
        for (const s of [-1, 1]) block(s * 1.64 - 0.04, s * 1.64 + 0.04, -2.0, -1.36, -1.1, -0.03, S, 0.8);
        // hung from the roof
        for (const s of [-1, 1]) for (const z of [-0.2, -1.3]) block(s * 2.3 - 0.035, s * 2.3 + 0.035, 1.4, 7, z - 0.035, z + 0.035, '#2b435b');
        block(-2.6, 2.6, 1.62, 1.72, -0.8, -0.7, '#2b435b');
      };
    const LOOK = ((o, old) => {
      const SA = 'system-ui,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif', SE = 'Georgia,"Times New Roman",serif';
      const wood = (x, X, Y, w, h, base, n = 5) => { x.save(); x.beginPath(); x.rect(X, Y, w, h); x.clip(); x.fillStyle = base; x.fillRect(X, Y, w, h); for (let i = 0; i < 90; i++) { x.strokeStyle = i % 3 ? 'rgba(0,0,0,.09)' : 'rgba(255,240,200,.07)'; x.lineWidth = 2 + (i % 3) * 2; const y = Y + ((i * 0.618) % 1) * h, a = X + ((i * 0.377) % 1) * w; x.beginPath(); x.moveTo(a, y); x.lineTo(a + 90 + ((i * 53) % 260), y + (i % 5) - 2); x.stroke(); } x.fillStyle = 'rgba(0,0,0,.34)'; for (let i = 1; i < n; i++) x.fillRect(X, Y + (h * i) / n - 2, w, 5); x.restore(); };
      const glow = (x, cx, Y, r) => { const g = x.createRadialGradient(cx, Y, 10, cx, Y, r); g.addColorStop(0, 'rgba(255,214,140,.5)'); g.addColorStop(1, 'rgba(255,214,140,0)'); x.fillStyle = g; x.fillRect(cx - r, Y, 2 * r, r); };
      const oldBits = (x) => { // number cards, pucks, clock
        for (let r = 0; r < 2; r++) for (let n = 0; n < 10; n++) { const X = n * 148, Y = 612 + r * 204; x.fillStyle = '#16251b'; x.fillRect(X, Y, 148, 200); x.fillStyle = '#efe0ba'; x.beginPath(); x.roundRect(X + 7, Y + 5, 134, 190, 8); x.fill(); x.strokeStyle = 'rgba(90,60,30,.55)'; x.lineWidth = 4; x.stroke(); x.fillStyle = 'rgba(90,60,30,.7)'; for (const q of [40, 108]) { x.beginPath(); x.arc(X + q, Y + 20, 6, 0, 7); x.fill(); } x.fillStyle = r ? '#2a1c10' : '#7e2a1e'; x.font = `700 172px ${SE}`; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(n, X + 74, Y + 112); }
        [0, 1, 2].forEach((i) => { const X = 1500 + i * 180; x.fillStyle = o == 3 ? '#4a3018' : '#23402e'; x.fillRect(X, 612, 170, 170); x.beginPath(); x.arc(X + 85, 697, [20, 62, 62][i], 0, 7); x.fillStyle = ['#c9a55c', '#17120d', '#ffd98a'][i]; x.fill(); if (i) { x.lineWidth = 10; x.strokeStyle = i == 1 ? '#4a3d2e' : '#c9a55c'; x.stroke(); } });
        x.fillStyle = '#f0e3c0'; x.fillRect(1548, 0, 488, 400); const cx = 1748, cy = 200; x.strokeStyle = '#2a1c10'; x.lineCap = 'butt'; for (let i = 0; i < 60; i++) { const a = i * 0.10472, b = i % 5 == 0; x.lineWidth = b ? 9 : 3; x.beginPath(); x.moveTo(cx + Math.cos(a) * 188, cy + Math.sin(a) * 188); x.lineTo(cx + Math.cos(a) * (b ? 168 : 178), cy + Math.sin(a) * (b ? 168 : 178)); x.stroke(); } x.fillStyle = '#2a1c10'; x.font = `700 50px ${SE}`; x.textAlign = 'center'; x.textBaseline = 'middle'; for (let i = 1; i <= 12; i++) { const a = i * 0.5236 - 1.5708; x.fillText(i, cx + Math.cos(a) * 138, cy + Math.sin(a) * 138 + 3); }
        x.fillStyle = '#fff'; x.fillRect(1550, 410, 60, 60); x.fillStyle = '#2a1c10'; x.fillRect(1630, 410, 60, 60); };
      const lamp = (X, Y, z) => { block(X - 0.025, X + 0.025, Y, Y + 0.34, z - 0.02, z + 0.02, '#a5803f'); quad([[X - 0.24, Y + 0.16, z + 0.5], [X + 0.24, Y + 0.16, z + 0.5], [X + 0.1, Y + 0.36, z + 0.42], [X - 0.1, Y + 0.36, z + 0.42]], BL, '#2f5a3f'); quad([[X - 0.22, Y + 0.14, z + 0.5], [X + 0.22, Y + 0.14, z + 0.5], [X + 0.22, Y + 0.17, z + 0.5], [X - 0.22, Y + 0.17, z + 0.5]], BL, '#ffe2a0'); };
      const cable = (X, y0, z, c) => block(X - 0.035, X + 0.035, y0, 8, z - 0.035, z + 0.035, c);
      if (!old) {
        if (o == 1) return { spots, art, body };
        if (o == 2) return { spots: { goals: [-1.2, 0, 0.68, 1.02], shots: [1.2, 0, 0.68, 1.02], pips: null },
          art: (x) => { art(x); x.fillStyle = '#0a131c'; x.fillRect(0, 0, 1536, 600); x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillStyle = '#ffb02e'; x.font = `800 74px ${SA}`; x.fillText('GOALS', 158, 156); x.fillStyle = '#8fd0ff'; x.fillText('SHOTS', 1378, 156); x.drawImage(owlArt, 648, 30, 240, 240); },
          body: () => { const S = '#4a6c8e'; block(-3.2, 3.2, -0.72, 0.72, -0.5, -0.03, '#16283a'); face(-3.12, 3.12, -0.62, 0.62, 0, [0, 0, 1536, 300], '#fff'); block(-3.2, 3.2, 0.62, 0.7, -0.5, 0.03, S); block(-3.2, 3.2, -0.7, -0.62, -0.5, 0.03, '#ffb02e', 0.9); for (const s of [-1, 1]) { block(s * 3.16 - 0.05, s * 3.16 + 0.05, -0.7, 0.7, -0.5, 0.03, S); cable(s * 2.6, 0.7, -0.25, '#2b435b'); } } };
        return { spots: { goals: [-2.3, -0.2, 0.74, 1.02], shots: [2.3, -0.2, 0.74, 1.02], pips: [-0.64, 0.32, -1.72, 0.26] },
          art: (x) => { art(x); x.fillStyle = '#0a131c'; x.fillRect(0, 0, 1536, 600); x.textAlign = 'center'; x.textBaseline = 'middle'; for (const [cx, l, c] of [[250, 'GOALS', '#ffb02e'], [1286, 'SHOTS', '#8fd0ff']]) { x.fillStyle = '#050a10'; x.fillRect(cx - 250, 0, 500, 600); x.fillStyle = c; x.fillRect(cx - 250, 0, 500, 128); x.fillStyle = '#0a131c'; x.font = `800 92px ${SA}`; x.fillText(l, cx, 70); } x.drawImage(owlArt, 518, 50, 500, 500); },
          body: () => { const S = '#4a6c8e'; for (const s of [-1, 1]) { block(s * 2.3 - 1.12, s * 2.3 + 1.12, -0.98, 0.98, -0.9, -0.1, S); face(s * 2.3 - 1.04, s * 2.3 + 1.04, -0.9, 0.9, -0.06, s < 0 ? [0, 0, 500, 600] : [1036, 0, 500, 600], '#fff'); cable(s * 2.5, 0.98, -0.5, '#2b435b'); } disc(0, 0, 1.62, 0.02, S); disc(0, 0, 1.53, 0.03, '#ffb02e'); disc(0, 0, 1.45, 0.05, '#fff', 1, [768, 300, 241]); block(-0.84, 0.84, -1.92, -1.5, -0.6, -0.04, '#0a131c'); block(-0.88, 0.88, -1.96, -1.9, -0.6, 0, '#ffb02e', 0.9); cable(0, 1.5, -0.5, '#2b435b'); } };
      }
      const cutout = (x, cx, w = 420, y = 158, h = 400) => { x.fillStyle = '#16251b'; x.fillRect(cx - w / 2, y, w, h); };
      if (o == 1) return { spots: { goals: [-2.13, -0.24, 0.8, 1.14], shots: [2.13, -0.24, 0.8, 1.14], pips: [-0.76, 0.38, -0.86, 0.34], clock: [0, 0.42, 0.84] },
        art: (x) => { wood(x, 0, 0, 1536, 600, '#2a4d38', 6); for (const c of [257, 1279]) glow(x, c, 0, 420); x.lineWidth = 12; x.strokeStyle = '#d8b56c'; x.strokeRect(22, 22, 1492, 556); x.lineWidth = 4; x.strokeRect(40, 40, 1456, 520); x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillStyle = '#f2e2b8'; x.font = `700 84px ${SE}`; x.fillText('GOALS', 257, 104); x.fillText('SHOTS', 1279, 104); for (const c of [257, 1279]) { x.fillStyle = '#16251b'; x.fillRect(c - 206, 168, 412, 372); } oldBits(x); },
        body: () => { block(-3.3, 3.3, -1.3, 1.3, -0.4, -0.03, '#5a3c1f'); face(-3.2, 3.2, -1.25, 1.25, 0, [0, 0, 1536, 600], '#fff'); disc(0, 0.62, 1.32, 0.005, '#5a3c1f', 1, null, 0.2, 2.94, 20); disc(0, 0.62, 1.22, 0.01, '#2a4d38', 1, null, 0.2, 2.94, 20); disc(0, 0.42, 0.98, 0.02, '#c9a55c'); disc(0, 0.42, 0.9, 0.03, '#fff', 1, [1748, 200, 196]); for (const s of [-1, 1]) { lamp(s * 2.13, 1.3, 0); cable(s * 2.9, 1.3, -0.2, '#5a4326'); } } };
      if (o == 2) return { spots: { goals: [-0.86, 0, 0.66, 0.96], shots: [2.36, 0, 0.66, 0.96], pips: null },
        art: (x) => { wood(x, 0, 0, 1536, 300, '#6d4726', 3); x.lineWidth = 9; x.strokeStyle = '#e6cf98'; x.strokeRect(16, 16, 1504, 268); x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillStyle = '#f2e2b8'; x.font = `700 88px ${SE}`; x.fillText('GOALS', 196, 154); x.fillText('SHOTS', 984, 154); oldBits(x); },
        body: () => { block(-3.2, 3.2, -0.68, 0.68, -0.16, -0.03, '#4a2f17'); face(-3.12, 3.12, -0.62, 0.62, 0, [0, 0, 1536, 300], '#fff'); for (const s of [-1, 1]) cable(s * 2.7, 0.68, -0.08, '#a5803f'); } };
      return { spots: { goals: [-2.3, -0.2, 0.74, 1.02], shots: [2.3, -0.2, 0.74, 1.02], pips: [-0.64, 0.32, -1.74, 0.27], clock: [0, 0, 1.3] },
        art: (x) => { wood(x, 0, 0, 1536, 600, '#6d4726', 5); x.textAlign = 'center'; x.textBaseline = 'middle'; for (const [cx, l] of [[250, 'GOALS'], [1286, 'SHOTS']]) { x.lineWidth = 12; x.strokeStyle = '#d8b56c'; x.strokeRect(cx - 232, 18, 464, 564); x.fillStyle = '#f2e2b8'; x.font = `700 88px ${SE}`; x.fillText(l, cx, 96); x.fillStyle = '#2c1c0f'; x.fillRect(cx - 200, 172, 400, 372); } oldBits(x); },
        body: () => { for (const s of [-1, 1]) { block(s * 2.3 - 1.12, s * 2.3 + 1.12, -0.98, 0.98, -0.5, -0.1, '#4a2f17'); face(s * 2.3 - 1.04, s * 2.3 + 1.04, -0.9, 0.9, -0.06, s < 0 ? [0, 0, 500, 600] : [1036, 0, 500, 600], '#fff'); cable(s * 2.5, 0.98, -0.3, '#5a4326'); } disc(0, 0, 1.64, 0.02, '#8a6a33'); disc(0, 0, 1.53, 0.03, '#d8b56c'); disc(0, 0, 1.42, 0.04, '#fff', 1, [1748, 200, 196]); block(-0.84, 0.84, -1.94, -1.52, -0.3, -0.04, '#4a3018'); cable(0, 1.6, -0.3, '#5a4326'); } };
    })(OPT_, OLD_);
    const t = canvasTex(W, H, LOOK.art);
    LOOK.body();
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
    m.scale.setScalar(0.84);
    m.rotation.x = 0.13;
    g.boundingSphere = new T.Sphere(V(0, 1, 0), 9);
    stands.add(m);
    let was = -1;
    const box = (cx, cy, w, h, z = 0.03) => [[cx - w / 2, cy - h / 2, z], [cx + w / 2, cy - h / 2, z], [cx + w / 2, cy + h / 2, z], [cx - w / 2, cy + h / 2, z]];
    return {
      t,
      show(goals, shots, last) {
        let key = goals * 100 + shots;
        for (const q of last) key = key * 3 + (q ? 2 : 1);
        if (key == was) return;
        was = key;
        let i = fixed;
        for (const [n, r, [cx, cy, w, h]] of [
          [goals % 100, 0, LOOK.spots.goals],
          [shots % 100, 1, LOOK.spots.shots],
        ]) {
          const d = n > 9 ? [(n / 10) | 0, n % 10] : [n];
          for (let k = 0; k < 2; k++) put(i++, k < d.length ? box(cx + (k - (d.length - 1) / 2) * w, cy, w, h) : box(cx, cy, 0, 0), k < d.length ? [d[k] * 148 + 1, 613 + r * 204, 146, 196] : BL);
        }
        const [x0, dx, y, s] = LOOK.spots.pips || [0, 0, 0, 0];
        if (!LOOK.spots.pips) i += 5;
        else for (let k = 0; k < 5; k++) put(i++, box(x0 + k * dx, y, s, s, 0.03), [1500 + (k < last.length ? (last[k] ? 2 : 1) : 0) * 180 + 2, 614, 166, 166]);
        if (LOOK.spots.clock) {
          // the clock keeps real time
          const [cx, cy, R] = LOOK.spots.clock,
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
