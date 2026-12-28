import sys
t=open('mixodds.py').read()
i=t.index("let m=0,n=0;const K=");j=t.index("return out.join")
t=t[:i]+"const K=['single','toeDrag','double','triple','late','swingShot','swingCut','swingDeke','across'];for(const [nm,sp] of [['usual',()=>0],['slow',()=>-1],['fast',()=>1],['slow then fast',()=>S.pz-gl.z>7?-1:1],['fast then slow',()=>S.pz-gl.z>7?1:-1],['any',null]]){const by={};let m=0,n=0;for(let q=0;q<60;q++){fresh();const pick=()=>[()=>0,()=>-1,()=>1,()=>S.pz-gl.z>7?-1:1,()=>S.pz-gl.z>7?1:-1][Math.random()*5|0];for(let i=0;i<9;i++){PACE=sp||pick();const k=K[(i*2+q)%9],r=play(k,Math.random()<.5?1:-1,.3+Math.random()*.7);m+=r;n++;(by[k]??=[0,0])[0]+=r;by[k][1]++}}out.push(nm.padEnd(15)+(m/n*100).toFixed(0)+'%   '+Object.entries(by).map(([k,v])=>k+' '+Math.round(v[0]/v[1]*100)).join('  '))}"+t[j:]
t=t.replace("const st=()=>{G.step(1/60)","let PACE=()=>0;const st=()=>{S.pace=PACE();G.step(1/60)")
exec(compile(t,'p','exec'))
