# hand-painted boards for the old rink: sixteen invented sponsors, four sign layouts, worn paint
cut("    const A = [\n      ['Five Hole Tire'","    // walk the boards from the middle of the end wall outward",hold('ads',r'''    const cream = '#ecdcb4',
      red = '#96332a',
      green = '#2e5542',
      navy = '#2c3b4a',
      mustard = '#cb9a41',
      dark = '#2b1f17',
      teal = '#54766f',
      A = [
        // name, slogan, board, paint, accent, picture, layout
        ['HOBBS & SON', 'Ice, coal & cordwood', dark, cream, mustard, 'flame', 0],
        ['Thistle Soap Flakes', 'Whiter than the rink', cream, green, red, 'bubbles', 1],
        ['DR. PEMBER’S LINIMENT', 'Rub it in, skate it off', red, cream, mustard, 'bottle', 2],
        ['Crumb’s Bread', 'Fresh daily, 6¢ a loaf', mustard, dark, red, 'loaf', 3],
        ['WHISTLE GINGER BEER', 'Cold as the crease', green, cream, mustard, 'bottle', 0],
        ['Beacon Radio', 'Hear the game at home', navy, cream, mustard, 'radio', 3],
        ['NICKEL LUNCH', 'Soup, pie & coffee', cream, red, dark, 'cup', 2],
        ['Fennel Bros. Hatters', 'A hat for every head', teal, cream, dark, 'hat', 1],
        ['THE EVENING PUCK', 'Scores by suppertime', cream, dark, red, 'paper', 0],
        ['Puddle Boots', 'Dry feet or your money back', red, cream, dark, 'boot', 3],
        ['OLD BARN SKATES', 'Sharpened while you wait', green, mustard, cream, 'skate', 2],
        ['Kettle Tea', 'The pot that cheers', cream, green, mustard, 'kettle', 1],
        ['PEERLESS SUSPENDERS', 'Never let you down', mustard, dark, cream, 'bow', 0],
        ['Goose Down Quilts', 'Warm to the third period', navy, cream, red, 'feather', 1],
        ['SAWDUST LUMBER CO.', 'Good boards since 1908', dark, mustard, cream, 'saw', 2],
        // the last place is not a sponsor: the two boards either side of the net, painted by the same sign painter (each takes half of it; see where the boards are walked)
        ['LET’S GO|OWLS', '', cream, red, green, '', 4],
      ];
    const CW = 1024,
      RH = 256,
      t = canvasTex(CW * 2, RH * 8, () => {}),
      x = t.image.getContext('2d'),
      SERIF = 'Rockwell,"Rockwell Std",Copperplate,Georgia,"Times New Roman",serif',
      SCRIPT = '"Snell Roundhand","Savoye LET","Brush Script MT",Georgia,serif';
    const blob = (P, close = true) => {
      x.beginPath();
      P.forEach((p, i) => (p.length > 2 ? x.quadraticCurveTo(...p) : i ? x.lineTo(...p) : x.moveTo(...p)));
      if (close) x.closePath();
    };
    // little pictures, about 150 tall, drawn round 0,0
    const icon = (k, c, b, a) => {
      x.fillStyle = x.strokeStyle = c;
      x.lineWidth = 8;
      x.lineCap = x.lineJoin = 'round';
      if (k == 'flame') {
        blob([[0, -72], [46, -30, 40, 16], [34, 66, 0, 66], [-40, 66, -40, 14], [-38, -10, -20, -26], [-16, -4, -6, -4], [-14, -40, 0, -72]]);
        x.fill();
        x.fillStyle = a;
        blob([[2, -8], [22, 18, 18, 36], [12, 56, 0, 56], [-20, 54, -18, 34], [-14, 16, 2, -8]]);
        x.fill();
      } else if (k == 'bubbles') {
        for (const [X, Y, R] of [[-24, 20, 38], [30, 30, 26], [18, -28, 32], [-34, -44, 17], [54, -10, 11]]) {
          x.beginPath();
          x.arc(X, Y, R, 0, 7);
          x.stroke();
          x.beginPath();
          x.arc(X, Y, R * 0.62, 3.5, 4.6);
          x.stroke();
        }
      } else if (k == 'bottle') {
        blob([[-13, -78], [13, -78], [13, -40], [36, -26, 36, 0], [36, 72], [-36, 72], [-36, 0], [-36, -26, -13, -40]]);
        x.fill();
        x.fillStyle = b;
        x.fillRect(-36, 0, 72, 44);
        x.fillStyle = a;
        x.fillRect(-26, 10, 52, 8);
        x.fillRect(-26, 26, 52, 8);
        x.fillStyle = a;
        x.fillRect(-17, -84, 34, 14);
      } else if (k == 'loaf') {
        blob([[-70, 44], [-78, -44, -36, -40], [0, -62, 36, -40], [78, -44, 70, 44]]);
        x.fill();
        x.strokeStyle = b;
        for (const d of [-34, 0, 34]) {
          blob([[d - 8, -28], [d + 6, -14, d + 4, 8]], false);
          x.stroke();
        }
      } else if (k == 'radio') {
        blob([[-54, 66], [-54, -10], [-54, -66, 0, -66], [54, -66, 54, -10], [54, 66]]);
        x.fill();
        x.fillStyle = b;
        x.beginPath();
        x.arc(0, -18, 30, 0, 7);
        x.fill();
        x.strokeStyle = c;
        x.lineWidth = 5;
        for (const d of [-16, 0, 16]) {
          x.beginPath();
          x.moveTo(d, -46);
          x.lineTo(d, 10);
          x.stroke();
        }
        x.fillStyle = a;
        for (const d of [-26, 26]) {
          x.beginPath();
          x.arc(d, 42, 9, 0, 7);
          x.fill();
        }
      } else if (k == 'cup') {
        blob([[-50, -14], [46, -14], [42, 54, 0, 54], [-46, 54, -50, -14]]);
        x.fill();
        x.beginPath();
        x.arc(52, 8, 17, -1.6, 1.7);
        x.stroke();
        x.fillRect(-66, 60, 128, 9);
        x.strokeStyle = a;
        for (const d of [-26, 0, 26]) {
          blob([[d, -30], [d + 14, -44, d, -56], [d - 12, -66, d + 2, -78]], false);
          x.stroke();
        }
      } else if (k == 'hat') {
        blob([[-42, 26], [-48, -52, -16, -44], [0, -32, 16, -44], [48, -52, 42, 26]]);
        x.fill();
        x.beginPath();
        x.ellipse(0, 32, 82, 17, 0, 0, 7);
        x.fill();
        x.fillStyle = a;
        x.fillRect(-43, 6, 86, 17);
      } else if (k == 'paper') {
        x.save();
        x.rotate(-0.12);
        x.fillRect(-52, -66, 104, 132);
        x.fillStyle = b;
        x.fillRect(-42, -54, 84, 16);
        x.fillRect(-42, -26, 38, 40);
        for (let i = 0; i < 4; i++) x.fillRect(6, -26 + i * 13, 36, 5);
        for (let i = 0; i < 3; i++) x.fillRect(-42, 26 + i * 12, 84, 5);
        x.restore();
      } else if (k == 'boot') {
        blob([[-34, -70], [20, -70], [16, 0], [58, 10, 66, 40], [66, 52], [-36, 52]]);
        x.fill();
        x.fillStyle = a;
        x.fillRect(-38, 52, 106, 14);
        x.fillRect(-34, -60, 53, 9);
      } else if (k == 'skate') {
        blob([[-46, -70], [2, -70], [6, -14], [54, -8, 60, 24], [-46, 24]]);
        x.fill();
        x.fillStyle = a;
        x.fillRect(-34, 24, 7, 26);
        x.fillRect(34, 24, 7, 26);
        blob([[-60, 48], [66, 48], [80, 48, 80, 38], [84, 60, 64, 60], [-60, 60]]);
        x.fill();
        x.strokeStyle = b;
        x.lineWidth = 5;
        for (let i = 0; i < 4; i++) {
          x.beginPath();
          x.moveTo(-14, -56 + i * 14);
          x.lineTo(4, -52 + i * 14);
          x.stroke();
        }
      } else if (k == 'kettle') {
        blob([[-46, 58], [-64, -22, 0, -26], [62, -22, 46, 58]]);
        x.fill();
        blob([[42, 24], [66, 8, 66, -22], [82, -22], [82, 26, 46, 46]]);
        x.fill();
        x.beginPath();
        x.arc(0, -22, 42, 3.35, 6.07);
        x.stroke();
        x.fillStyle = a;
        x.beginPath();
        x.arc(0, -30, 9, 0, 7);
        x.fill();
      } else if (k == 'bow') {
        for (const s of [-1, 1]) {
          blob([[0, 0], [s * 40, -44, s * 72, -38], [s * 60, 0, s * 72, 38], [s * 40, 44, 0, 0]]);
          x.fill();
        }
        x.fillStyle = a;
        x.fillRect(-13, -17, 26, 34);
      } else if (k == 'feather') {
        x.save();
        x.rotate(0.6);
        blob([[0, -78], [40, -30, 10, 48], [0, 60], [-10, 48], [-40, -30, 0, -78]]);
        x.fill();
        x.strokeStyle = b;
        x.lineWidth = 5;
        for (let i = 0; i < 5; i++) {
          blob([[-20, -36 + i * 16], [0, -20 + i * 16], [20, -36 + i * 16]], false);
          x.stroke();
        }
        x.strokeStyle = c;
        blob([[0, 40], [0, 80]], false);
        x.stroke();
        x.restore();
      } else if (k == 'saw') {
        const T_ = [];
        for (let i = 0; i <= 13; i++) T_.push([-74 + i * 9, i % 2 ? 30 : 14]);
        blob([[-74, -8], [44, -34], [44, 14], ...T_.reverse()]);
        x.fill();
        x.fillStyle = a;
        blob([[42, -40], [80, -34, 80, -4], [80, 30, 42, 24]]);
        x.fill();
        x.fillStyle = b;
        x.beginPath();
        x.ellipse(60, -5, 8, 15, 0, 0, 7);
        x.fill();
      }
    };
    const fit = (s, size, font, max) => {
      x.font = font.replace('$', size);
      const w = x.measureText(s).width;
      if (w > max) x.font = font.replace('$', Math.floor((size * max) / w));
      return Math.min(w, max);
    };
    const paint = () => {
      let q = 5;
      const n = () => (q = (q * 16807) % 2147483647) / 2147483647;
      x.lineJoin = 'round';
      A.forEach(([name, say, b, f, a, k, lay], i) => {
        const caps = name == name.toUpperCase(),
          NF = caps ? '700 $px ' + SERIF : 'italic 700 $px ' + SCRIPT;
        x.save();
        x.translate((i % 2) * CW, (i >> 1) * RH);
        x.beginPath();
        x.rect(0, 0, CW, RH);
        x.clip();
        x.fillStyle = b;
        x.fillRect(0, 0, CW, RH);
        x.textBaseline = 'middle';
        x.textAlign = 'center';
        const text = (s, X, Y, c, shade) => {
          if (shade) {
            x.fillStyle = shade;
            x.fillText(s, X + 5, Y + 6);
          }
          x.fillStyle = c;
          x.fillText(s, X, Y);
        };
        if (lay == 3) {
          // rays spreading from the picture
          x.globalAlpha = 0.16;
          x.fillStyle = f;
          for (let j = 0; j < 22; j++) {
            const u = (j / 22) * 6.283;
            x.beginPath();
            x.moveTo(150, 128);
            x.lineTo(150 + Math.cos(u) * 1200, 128 + Math.sin(u) * 1200);
            x.lineTo(150 + Math.cos(u + 0.14) * 1200, 128 + Math.sin(u + 0.14) * 1200);
            x.fill();
          }
          x.globalAlpha = 1;
        }
        // painted border: a heavy line, a fine one, and cut corners
        const frame = (d, w, c, r) => {
          x.strokeStyle = c;
          x.lineWidth = w;
          x.beginPath();
          for (const [X, Y, s, e] of [
            [d, d, 1.5708, 0],
            [CW - d, d, 3.1416, 1.5708],
            [CW - d, RH - d, 4.7124, 3.1416],
            [d, RH - d, 6.2832, 4.7124],
          ])
            x.arc(X, Y, r, s, e, true);
          x.closePath();
          x.stroke();
        };
        if (lay != 4) {
          frame(12, 7, f, 26);
          frame(25, 3, a, 26);
        }
        if (lay == 4) {
          // two signs in one place, each drawn at half width (on the boards each half is stretched over a whole board, so it comes out like the others)
          name.split('|').forEach((s, h) => {
            x.save();
            x.translate(h * (CW / 2), 0);
            x.scale(0.5, 1);
            frame(12, 7, a, 26);
            frame(25, 3, f, 26);
            fit(s, 150, '700 $px ' + SERIF, 760);
            x.save();
            x.translate(512, 132);
            x.scale(1.06, 1); // a touch wide, as sign painters let big words run
            text(s, 0, 0, f, 'rgba(46,85,66,.5)');
            x.restore();
            x.fillStyle = a;
            for (const e of [-1, 1]) {
              x.beginPath();
              x.moveTo(512 + e * 452, 132 - 15);
              x.lineTo(512 + e * 437, 132);
              x.lineTo(512 + e * 452, 132 + 15);
              x.lineTo(512 + e * 467, 132);
              x.fill();
            }
            x.restore();
          });
        } else if (lay == 0) {
          // name across the middle, slogan between two flourishes, a picture at each end
          for (const s of [0, 1]) {
            x.save();
            x.translate(s ? CW - 118 : 118, 128);
            x.scale(s ? -0.92 : 0.92, 0.92);
            icon(k, f, b, a);
            x.restore();
          }
          fit(name, 104, NF, 610);
          text(name, 512, 100, f, a);
          const w = fit(say, 44, 'italic 700 $px Georgia,"Times New Roman",serif', 470);
          text(say, 512, 190, a);
          x.fillStyle = a;
          for (const s of [-1, 1])
            for (let j = 0; j < 3; j++) {
              x.beginPath();
              x.arc(512 + s * (w / 2 + 26 + j * 20), 190, 6 - j * 1.5, 0, 7);
              x.fill();
            }
        } else if (lay == 1) {
          // script name over a ribbon
          x.save();
          x.translate(128, 122);
          icon(k, f, b, a);
          x.restore();
          fit(name, 128, NF, 730);
          text(name, 590, 92, f);
          x.fillStyle = a;
          blob([[250, 158], [930, 158], [904, 188], [930, 218], [250, 218], [276, 188]]);
          x.fill();
          fit(say, 42, '700 $px Georgia,"Times New Roman",serif', 560);
          text(say, 590, 190, a == cream || a == mustard ? dark : cream);
        } else if (lay == 2) {
          // picture in a medallion, block name with a drop shadow
          x.fillStyle = a;
          x.beginPath();
          x.arc(140, 128, 94, 0, 7);
          x.fill();
          x.fillStyle = b;
          x.beginPath();
          x.arc(140, 128, 84, 0, 7);
          x.fill();
          x.save();
          x.translate(140, 128);
          x.scale(0.84, 0.84);
          icon(k, f, b, a);
          x.restore();
          fit(name, 112, NF, 700);
          text(name, 618, 98, f, a);
          x.fillStyle = f;
          x.fillRect(270, 150, 696, 4);
          fit(say, 46, 'italic 700 $px Georgia,"Times New Roman",serif', 640);
          text(say, 618, 192, f);
        } else {
          x.save();
          x.translate(150, 128);
          x.scale(1.08, 1.08);
          icon(k, f, b, a);
          x.restore();
          fit(name, 138, NF, 680);
          text(name, 620, 104, f, a);
          fit(say, 44, '700 $px Georgia,"Times New Roman",serif', 600);
          text(say, 620, 200, f);
        }
        // planks showing through, chipped paint, puck marks
        x.fillStyle = 'rgba(30,16,8,.16)';
        for (const y of [64, 129, 193]) x.fillRect(0, y, CW, 3);
        for (let j = 0; j < 90; j++) {
          x.fillStyle = j % 3 ? 'rgba(226,206,164,.34)' : 'rgba(52,32,18,.36)';
          x.beginPath();
          x.ellipse(n() * CW, 256 * (1 - Math.pow(n(), 1.7) * 0.98), 2 + n() * 9, 1 + n() * 3, n() * 3, 0, 7);
          x.fill();
        }
        for (let j = 0; j < 5; j++) {
          x.strokeStyle = 'rgba(24,16,12,.4)';
          x.lineWidth = 4 + n() * 5;
          const X = n() * CW,
            Y = 60 + n() * 170;
          x.beginPath();
          x.moveTo(X, Y);
          x.lineTo(X + 20 + n() * 60, Y - 8 + n() * 16);
          x.stroke();
        }
        x.restore();
      });
      t.needsUpdate = true;
    };
    paint();
'''))
