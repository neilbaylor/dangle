import sys
t=open('odds.py').read()
i=t.index("let tot=[0,0,0,0]");j=t.index("return out.join")
t=t[:i]+"for(const k of ['single','double','triple','swingDeke','across','lateWide','toeDrag']){let rp=0,n=0,a=0;for(let i=0;i<150;i++){fresh();const d=i%2?1:-1;a+=play(k,d,.7);play(k,d,.7);S.goals=2;rp+=play(k,d,.7)+play(k,d,.7);n+=2}out.push(k.padEnd(10)+' first '+Math.round(a/150*100)+'%  repeated '+Math.round(rp/n*100)+'%')}"+t[j:]
exec(compile(t,'t','exec'))
