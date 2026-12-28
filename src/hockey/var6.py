exec(open("var5.py").read().split("\nmk(")[0])
BL=[("side*(.15+td*.42)","side*(.13+td*.42)"),("z=-.335*u,cx=.058*","z=-.36*u,cx=.075*"),("top=(.082-.007*u)","top=(.092-.006*u)")]
T0="bx+.215+(ox>0?ox*.1:-ox*.2)";eT="V(bx+.46,.7,bz+.1+pull*.1),V(bx+.44,.9,bz+.44)";eL="V(bx-.32+Math.max(0,ox)*.2,.62-ar*.2,bz-.24+ar*.3),V(bx-.34,.8-ar*.3,bz+.4+ar*.2)"
def pack(tx,ex,lx,cx,st,sz,kz,ky):
    return BL+W+[(T0,f"bx+{tx}+(ox>0?ox*.1:-ox*.2)"),(eT,f"V(bx+{ex},.7,bz+.1+pull*.1),V(bx+{ex},.9,bz+.44)"),(eL,f"V(bx-{lx}+Math.max(0,ox)*.2,.62-ar*.2,bz-.24+ar*.3),V(bx-{lx},.8-ar*.3,bz+.4+ar*.2)"),
     (SK,f"bz-{sz}+out*.22*going"),(KN,f"bz-{kz}+out*.1*going-k*({.46-kz:.2f}+lead*.1))"),("mix(S.bx+s*(.17+out*.07*going),"+KY,f"mix(S.bx+{cx}*S.hand+s*({st}+out*.07*going),S.bx+s*.19,k),{ky}+k*{.57-ky:.2f}"),(XW,f"S.bx+{cx}*S.hand+s*({st}+wide+out*.2*going)")]
mk('v_a',pack(.29,.56,.4,.05,.11,.8,.42,.45))
mk('v_b',pack(.33,.6,.44,.06,.13,.88,.4,.42))
mk('v_c',pack(.33,.6,.44,.06,.12,.98,.5,.44))
