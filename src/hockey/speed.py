s=open('index.html').read()
def r(a,b,n=1):
  global s
  assert s.count(a)==n,(s.count(a),a[:90]);s=s.replace(a,b)
r("      this.ov = -0;","      this.pace = -0; // finger above or below where it touched down, -1 to 1\n      this.pc = -0; // and what the legs make of it\n      this._pc = -0;\n      this.fo = -0; // how far out on the forehand the puck has just been\n      this.ov = -0;")
r("    S.lat = S.hw = S.ov","    S.pace = S.pc = S.fo = 0;\n    S.lat = S.hw = S.ov")
# never sideways faster than he is skating
r("  function carve(dt) {","  const ahead = () => Math.sqrt(Math.max(S.v * S.v * 0.3, S.v * S.v - S.lat * S.lat)); // what is left for going forward\n  // Finger up is flat out, down is easing off; where it touched down is the usual pace. A thumb swings in an arc, so small rises and dips don't count.\n  function effort(dt) {\n    const w = S.pace,\n      e = Math.sign(w) * Math.pow(clamp((Math.abs(w) - 0.14) / 0.86, 0, 1), 1.2);\n    sp(S, 'pc', e, 9, dt);\n    S.v += (9 + (S.pc > 0 ? 2.8 : 4.2) * S.pc - S.v) * (1 - Math.exp(-dt * mix(2.6, 4.2, smooth(6, 8.5, S.v + Math.abs(S.pc) * 9))));\n  }\n  function carve(dt) {")
r("      S.v += (9 - S.v) * (1 - Math.exp(-dt * 2.6));\n","      effort(dt);\n")
r("      S.bz -= Math.sqrt(S.v * S.v - S.lat * S.lat) * dt;","      S.bz -= ahead() * dt;")
r("S.hw) * hard * room * smooth(3, 8, S.v)","S.hw) * hard * room * smooth(3, 8, S.v + 4) * (S.v / 9)")
r("    S.v = Math.sqrt(S.v * S.v - S.lat * S.lat);","    S.v = ahead();")
r("Math.sqrt(Math.max(1, S.v * S.v - S.lat * S.lat))","Math.max(1, ahead())")
r("-Math.sqrt(Math.max(0, S.v * S.v - S.lat * S.lat))","-ahead()")
# toe drag wants the puck out on the forehand first, then back and in; straight back is easing off
r("    if (S.dm != 'drag' && (S.px - S.bx) * S.hand < 0.2 && S.ty < 0.15 && S.pd > 0.175 && S.pi > -0.3 * S.pd && S.pd > S.pi * 0.44) {","    S.fo = Math.max((S.bx - S.px) * S.hand, S.fo - dt * 0.7);\n    if (S.dm != 'drag' && (S.px - S.bx) * S.hand < 0.2 && S.ty < 0.15 && S.pd > 0.175 && S.fo > 0.2 && S.pi > 0.12 * S.pd && S.pd > S.pi * 0.44) {\n      S.pace = Math.min(1, S.pace + S.pd * 1.42); // that pull was for the puck, not the legs")
# input
r("    S.ty = clamp(S.ty - (dy / w)","    if (S.dm != 'drag') S.pace = clamp(S.pace - (dy / w) * 3.55, -1, 1);\n    S.ty = clamp(S.ty - (dy / w)")
r("      takeOver();\n      S.hold = true;\n      0;\n    }\n  });\n  cv.addEventListener('pointermove'","      takeOver();\n      S.hold = true;\n      S.pace = 0;\n    }\n  });\n  cv.addEventListener('pointermove'")
r("      else S.ty = k[1];","      else ((S.ty = k[1]), (S.pace = Math.sign(k[1])));")
# legs: hard strides when he goes, a glide when he eases off
r("    sp(S, 'go', on ? smooth(6.5, 10.5, S.bz - gl.z) * (1 - S.busy * 0.35) : 0, on ? 6 : 9, dt);","    sp(S, 'go', on ? Math.max(smooth(6.5, 10.5, S.bz - gl.z) * (1 - S.busy * 0.35), smooth(0.15, 0.8, S.pc) * 0.85 * smooth(2.5, 4.5, S.bz - gl.z)) * (1 - smooth(0.1, 0.5, -S.pc)) : 0, on ? 6 : 9, dt);")
r("mix(7.4, 5.7, smooth(3, 8, S.v))","(mix(7.4, 5.7, smooth(3, 8, S.v)) + 2.2 * smooth(9, 11.5, S.v))")
# the stop
r("        on = S.bz < BR && S.v > 0;","        on = (S.bz < BR || !!S.sk0 || (S.v < 7.4 && S.phase != 'shot')) && S.v > 0; // coming in slowly, there is no point drifting all the way in")
r("        S.stopD = clamp(1.7 + (S.bz - 4.4) * 0.45, 1.5, 3.2);","        S.stopD = clamp(1.7 + (S.bz - 4.4) * 0.45, 1.5, 3.2) * clamp(Math.pow(S.v / 9, 1.4), 0.4, 1.1);")
open('index.html','w').write(s)
