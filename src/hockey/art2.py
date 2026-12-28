exec(open('art.py').read().split("s=open('sculpt.py')")[0])
sub('index.html',[
 ("class Part{constructor(){this.l=[]}","""// cut a shape along the line f=0, so a colour change is a clean edge
function slice(g,f){const p=g.attributes.position.array,n=g.attributes.normal.array,I=g.index.array,O=[[[],[],[],new Map()],[[],[],[],new Map()]],F=[];
 for(let i=0;i<p.length;i+=3)F.push(f(p[i],p[i+1],p[i+2]));
 const put=(o,a,b)=>{const k=a==b?a:Math.min(a,b)+'_'+Math.max(a,b);let i=o[3].get(k);if(i===undefined){i=o[0].length/3;o[3].set(k,i);const t=a==b?0:F[a]/(F[a]-F[b]);for(let j=0;j<3;j++){o[0].push(mix(p[a*3+j],p[b*3+j],t));o[1].push(mix(n[a*3+j],n[b*3+j],t))}}return i};
 for(let i=0;i<I.length;i+=3)for(const s of[0,1]){const o=O[s],q=[];for(let j=0;j<3;j++){const a=I[i+j],b=I[i+(j+1)%3],A=F[a]>=0?1:0,B=F[b]>=0?1:0;if(A==s)q.push(put(o,a,a));if(A!=B)q.push(put(o,a,b))}for(let j=2;j<q.length;j++)o[2].push(q[0],q[j-1],q[j])}
 return O.map(o=>{const h=new T.BufferGeometry();h.setAttribute('position',new T.Float32BufferAttribute(o[0],3));h.setAttribute('normal',new T.Float32BufferAttribute(o[1],3));h.setIndex(o[2]);return h})}
class Part{constructor(){this.l=[]}
 paint(g,L,c){for(const[f,k]of L){const[a,b]=slice(g,f);this.add(b,k);g=a}return this.add(g,c)}"""),
 ("p.add(rings(B,-.05,.74,26,0,40,.03),(x,y)=>y>.705?INK:y>.535+Math.abs(x)*.16?CREAM:BLUE);","p.paint(rings(B,-.05,.74,30,0,44,.03),[[(x,y)=>y-.705,INK],[(x,y)=>y-.535-Math.abs(x)*.16,CREAM]],BLUE);"),
 ("p.add(rings(M,-.035,.332,34,0,52),(x,y,z)=>{const t=z+.75*(y-.17);return y<.035?BLUE:t<-.055?BLUE:t<-.03?GOLD:CREAM});","{const t=(x,y,z)=>z+.75*(y-.17);p.paint(rings(M,-.035,.332,34,0,52),[[(x,y)=>.035-y,BLUE],[(x,y,z)=>-.055-t(x,y,z),BLUE],[(x,y,z)=>-.03-t(x,y,z),GOLD]],CREAM)}"),
 ("p.add(box(.15,.085,.018,.008),CREAM,[0,-.06,.17],[.25,0,0]).add(box(.15,.02,.02,.008),BLUE,[0,-.085,.177],[.25,0,0]);","{const w=(x,y,z)=>[x*(y<0?1-Math.pow(-y/.06,2)*.45:1),y,z-x*x*5];p.add(box(.18,.1,.013,.006,w),CREAM,[0,-.062,.176],[.22,0,0]);p.add(box(.15,.014,.018,.006,(x,y,z)=>[x,y,z-x*x*5]),GOLD,[0,-.05,.18],[.22,0,0])}"),
 ("c.push([1,BLACK]);const o=tube2(c,12,42","c.push([.992,CREAM],[.996,CREAM],[1,CREAM]);const o=tube2(c,12,46"),
 ("top=(.082-.007*u)*(.4+.6*toe),bot=.003+.013*Math.pow(clamp((u-.7)/.3,0,1),2)+.025*(1-toe)","top=(.082-.007*u)*(.5+.5*toe),bot=.003+.011*Math.pow(clamp((u-.7)/.3,0,1),2)+.0235*(1-toe)"),
 ("Math.pow(clamp((u-.8)/.2,0,1),2.5)","Math.pow(clamp((u-.8)/.2,0,1),2.1)"),
 ("t>.76&&t<.992?.0014:0","t>.76?.0014*Math.min(1,(1.004-t)*60):0"),
 ("[.33,.592,.06]],.0095,30),GOLD)","[.33,.592,.06]],.0125,30),GOLD)"),
 ("p.add(box(.045,.05,.02,.009),CREAM,[q*.07,.465,z],[0,0,q*-.5])","p.add(soften(new T.ConeGeometry(.036,.085,8,3)),CREAM,[q*.074,.468,z],[0,0,q*-.55],[1,1,.32])"),
 ("GOLD,[0,.36,z-.012]","GOLD,[0,.36,z-.007]"),
 ("k=new Part().add(box(.1,.1,.29,.04),BLACK,[0,-.88,.05]).add(box(.03,.035,.3,.01),CREAM,[0,-.925,.06]).add(box(.012,.03,.32,.005),STEEL,[0,-.947,.06])","k=new Part().add(box(.1,.12,.28,.045),BLACK,[0,-.865,.05]).add(box(.11,.045,.315,.02),CREAM,[0,-.907,.06]).add(box(.034,.03,.27,.01),CREAM,[0,-.93,.06]).add(box(.009,.022,.32,.004),STEEL,[0,-.95,.06])"),
])
sub('sculpt.py',[(".0065,.05,.043),.006,DK)",".0065,.051,.044),.006,INK)")])
s=open('sculpt.py').read()
i=s.index("g.box((.052,-.048,.014)");j=s.index("G=g.mesh",i)
s=s[:i]+"""T_=own(RED,20)
g.box((.05,-.05,.012),(.03,.021,.021),.019,T_,(0,.65,.75),.03).box((.03,-.074,-.01),(.027,.0195,.0195),.0185,T_,(0,.75,.7),.03).box((.004,-.093,-.028),(.025,.0175,.0165),.016,T_,(0,.35,.4),.03).box((-.022,-.099,-.034),(.0165,.016,.0145),.0135,T_,(0,-.05,.15),.02)
"""+s[j:]
open('sculpt.py','w').write(s)
sub('sculpt_legs.py',[("(q*.0455,.152,-.028),(.0042,.0085,.062),.004","(q*.0455,.15,-.02),(.0065,.0085,.075),.006")])
sub('sculpt_goalie.py',[("(.1,.062,.042),.03,BLUE","(.098,.062,.046),.042,BLUE"),("deep=np.stack([q[1].field(v) for q in parts if q[0]!=col]).min(0)<-.0035","deep=np.stack([q[1].field(v) for q in parts if q[0]!=col]).min(0)<-.008")])
