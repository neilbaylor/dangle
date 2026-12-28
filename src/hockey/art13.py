import re
h=open('index.html').read()
i=h.index("const d=VG.d,q=VG.reach,b=");j=h.index("// ---------- puck trail",i);seg=h[i:j]
seg="""const VL=gl.vL??=gl.hL.clone(),VR=gl.vR??=gl.hR.clone();for(const[v,t_,k]of[[VL,gl.hL,'L'],[VR,gl.hR,'R']]){const o=gl['s'+k]??={};if(VG.d===undefined||gl.hrun!=S.run||S.mode=='goalie'){v.copy(t_);gl['s'+k]={}}else if(dt_>0)for(const a of'xyz'){o[a]=v[a];sp(o,a,t_[a],58,dt_);v[a]=o[a]}}gl.hrun=S.run;
 """+seg
k=seg.index("[[gl.hL,1],[gl.hR,-1]]");seg=seg[:k]+seg[k:].replace("gl.hL","VL").replace("gl.hR","VR")
h=h[:i]+seg+h[j:]
open('index.html','w').write(h)
