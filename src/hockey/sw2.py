import sys
lo,rg,ln,out=float(sys.argv[1]),float(sys.argv[2]),float(sys.argv[3]),sys.argv[4]
s=open('index.html').read()
def r(a,b,n=1):
  global s
  assert s.count(a)==n,(s.count(a),a[:90]);s=s.replace(a,b)
r(", slip: 1 }"," }")
r("gl.z * d * HOLD.slip","gl.z * d * gl.slip")
r("    gl.yl = clamp(gl.yl - d, -0.6, 0.6);","    gl.yl = clamp(gl.yl - d, -0.6, 0.6);\n    if (Math.abs(S.lat) > 4 && S.bz < 11) S.swung = true;")
r("sp(gl, 'yl', 0, 7, dt)","sp(gl, 'yl', 0, 5, dt)")
r("    S.lat = S.hw = S.cy = gl.yl = 0;",f"    S.lat = S.hw = S.cy = gl.yl = 0;\n    S.swung = false;\n    gl.slip = Math.max(1, {lo} + Math.random() * {rg} - gl.mem.slice(-5).filter((m) => m.endsWith('W')).length * {ln}); // some nights he pushes off well, some he doesn't; keep swinging out on him and he starts to cheat that way")
r("gl.mem.push(S.moves || '-');","gl.mem.push((S.moves || '-') + (S.swung ? 'W' : ''));")
r("    yl: -0, // how far","    slip: 1.5, // how much he is left behind when you swing round him\n    yl: -0, // how far")
r("      this.hs = 1; //","      this.swung = false;\n      this.hs = 1; //")
open(out,'w').write(s)
