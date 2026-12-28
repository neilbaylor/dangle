    const Y0 = -0.06,
      Y1 = 0.36,
      W = 2048,
      H = 1024,
      A = (deg) => W / 2 + (deg / 360) * W, // angle round the head: 0 is the front, + his left
      Yy = (v) => ((Y1 - v) / (Y1 - Y0)) * H,
      tex = canvasTex(W, H, (x) => {
        x.lineJoin = x.lineCap = 'round';
        x.fillStyle = '#fff4e0';
        x.fillRect(0, 0, W, H);
        const path = (P, s) => {
            x.beginPath();
            P.forEach((p, i) => (i ? (p.length > 2 ? x.quadraticCurveTo(A(s * p[0]), Yy(p[1]), A(s * p[2]), Yy(p[3])) : x.lineTo(A(s * p[0]), Yy(p[1]))) : x.moveTo(A(s * p[0]), Yy(p[1]))));
            x.closePath();
          },
          both = (P, c, w = 7) => {
            for (const s of [-1, 1]) {
              path(P, s);
              x.fillStyle = c;
              x.fill();
              if (w) {
                x.lineWidth = w;
                x.strokeStyle = '#14202b';
                x.stroke();
              }
            }
          };
        // wings: three long feathers sweeping from the chin back over the ears, gold along the top edge
        both([[0, 0.02], [30, 0.03, 52, 0.075], [62, 0.17, 92, 0.215], [112, 0.225, 132, 0.262], [128, 0.19, 118, 0.15], [150, 0.15, 170, 0.17], [150, 0.08, 128, 0.07], [150, 0.05, 172, 0.06], [150, -0.02, 120, -0.07], [60, -0.09, 0, -0.09]], '#ffb02e');
        both([[0, 0.008], [32, 0.014, 56, 0.062], [66, 0.15, 95, 0.195], [110, 0.205, 122, 0.226], [118, 0.17, 108, 0.133], [136, 0.13, 154, 0.146], [138, 0.075, 118, 0.055], [138, 0.03, 158, 0.036], [140, -0.03, 110, -0.08], [60, -0.09, 0, -0.09]], '#2a5bd7');
        both([[60, 0.02], [72, 0.1, 104, 0.155], [92, 0.1, 88, 0.062], [104, 0.09, 132, 0.108], [112, 0.06, 100, 0.028], [116, 0.03, 136, 0.012], [110, -0.02, 84, -0.02], [68, -0.01, 60, 0.02]], '#1c3f9e', 6);
        // crown feathers
        for (const [a, b, l, c] of [
          [0, 0.348, 0.03, '#ffb02e'],
          [30, 0.34, 0.034, '#2a5bd7'],
          [60, 0.33, 0.04, '#2a5bd7'],
          [92, 0.32, 0.042, '#1c3f9e'],
          [128, 0.32, 0.036, '#1c3f9e'],
        ])
          for (const s of a ? [-1, 1] : [1]) {
            path([[a - 15, b + 0.03], [a - 13, b - l * 0.4, a, b - l], [a + 13, b - l * 0.4, a + 15, b + 0.03]], s);
            x.fillStyle = c;
            x.fill();
            x.lineWidth = 6;
            x.strokeStyle = '#14202b';
            x.stroke();
          }
        // owl eyes over the cage
        for (const s of [-1, 1]) {
          const cx = A(s * 19.5),
            cy = Yy(0.266);
          x.save();
          x.translate(cx, cy);
          x.scale(s, 1);
          x.strokeStyle = '#14202b';
          x.lineWidth = 9;
          x.fillStyle = '#ffb02e';
          x.beginPath();
          x.ellipse(0, 4, 80, 66, 0.1, 0, 7);
          x.fill();
          x.stroke();
          x.fillStyle = '#ff8420';
          x.beginPath();
          x.ellipse(-4, 8, 54, 48, 0.1, 0, 7);
          x.fill();
          x.fillStyle = '#14202b';
          x.beginPath();
          x.arc(-8, 8, 34, 0, 7);
          x.fill();
          x.fillStyle = '#fff';
          x.beginPath();
          x.arc(s * 10 - 8, -6, 11, 0, 7);
          x.fill();
          // brow: a heavy blue feather
          x.fillStyle = '#2a5bd7';
          x.beginPath();
          x.moveTo(-104, 34);
          x.quadraticCurveTo(-40, -44, 84, -58);
          x.quadraticCurveTo(128, -66, 158, -112);
          x.quadraticCurveTo(60, -120, -30, -92);
          x.quadraticCurveTo(-92, -64, -104, 34);
          x.fill();
          x.lineWidth = 8;
          x.stroke();
          x.restore();
        }
        path([[-6, 0.262], [0, 0.27, 6, 0.262], [4, 0.24, 0, 0.226], [-4, 0.24, -6, 0.262]], 1);
        x.fillStyle = '#fff4e0';
        x.fill();
        x.lineWidth = 7;
        x.strokeStyle = '#14202b';
        x.stroke();
        // number on the chin and on the back plate
        x.textAlign = 'center';
        x.textBaseline = 'middle';
        for (const [a, y, z] of [
          [0, -0.012, 74],
          [180, 0.235, 150],
          [-180, 0.235, 150],
        ]) {
          x.font = `900 ${z}px "Arial Black",system-ui,sans-serif`;
          x.lineWidth = z * 0.16;
          x.strokeText('31', A(a), Yy(y));
          x.fillStyle = '#ffb02e';
          x.fillText('31', A(a), Yy(y));
        }
        // rubber edge round the opening
        x.lineWidth = 24;
        x.strokeStyle = '#26313c';
        x.beginPath();
        for (let i = 0; i <= 80; i++) {
          const [a, b, c] = rim((i / 80) * 6.2832, 1);
          x.lineTo(A((Math.atan2(a, c) * 180) / Math.PI), Yy(b));
        }
        x.stroke();
        // breathing holes along the jaw, one over the ear, bolts and the harness at the back
        for (const s of [-1, 1]) {
          for (const [a, b, w, h, q] of [
            [27, 0.022, 21, 8, 0.45],
            [37, 0.004, 21, 8, 0.45],
            [92, 0.105, 25, 34, 0],
          ]) {
            x.save();
            x.translate(A(s * a), Yy(b));
            x.rotate(-s * q);
            x.beginPath();
            x.ellipse(0, 0, w + 6, h + 6, 0, 0, 7);
            x.fillStyle = '#dfe8ee';
            x.fill();
            x.beginPath();
            x.ellipse(0, 0, w, h, 0, 0, 7);
            x.fillStyle = '#10181f';
            x.fill();
            x.restore();
          }
          x.lineWidth = 26;
          x.strokeStyle = '#26313c';
          for (const y of [0.19, 0.075]) {
            x.beginPath();
            x.moveTo(A(s * 108), Yy(y));
            x.lineTo(A(s * 146), Yy(y + 0.004));
            x.stroke();
            x.beginPath();
            x.arc(A(s * 107), Yy(y), 12, 0, 7);
            x.fillStyle = '#c3d0da';
            x.fill();
          }
        }
      });
