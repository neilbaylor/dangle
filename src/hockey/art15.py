h=open('index.html').read()
def r(a,b,n=1):
    global h
    assert a in h,a[:100]; h=h.replace(a,b) if n==0 else h.replace(a,b,n)
r('<script src="goalie.js"></script>','<script src="goalie.js"></script>\n<script src="body.js"></script>')
r("{const t=canvasTex(768,768","let owlArt;{const t=canvasTex(768,768")
i=h.index("let owlArt;{const t=canvasTex(768,768");j=h.index("\n}));" ,i) if "\n}));" in h[i:i+4000] else -1
# keep the picture for the jersey crest
k=h.index("});",i);h=h[:k+3]+"owlArt=t.image;"+h[k+3:]
i=h.index("{const p=new Part(),B=[[-.06,.27,.19,0]");j=h.index("const head=new T.Group();torso.add(head);",i)
h=h[:i]+"""// flat art wrapped front and back: left half of the picture is the front, right half is the back
function wrapArt(g,xr,y0,y1,split=0){const O=slice(g,(x,y,z)=>z-split),P=[],N=[],U=[],C=[],I=[];let o=0;O.forEach((q,f)=>{const p=q.attributes.position,n=q.attributes.normal;for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i);P.push(x,y,p.getZ(i));N.push(n.getX(i),n.getY(i),n.getZ(i));C.push(1,1,1);U.push(f?clamp((x+xr)/(2*xr),.002,.998)*.5:.5+clamp((xr-x)/(2*xr),.002,.998)*.5,(y-y0)/(y1-y0))}for(const i of q.index.array)I.push(i+o);o+=p.count});
 const G=new T.BufferGeometry();for(const[k,a,s]of[['position',P,3],['normal',N,3],['color',C,3],['uv',U,2]])G.setAttribute(k,new T.Float32BufferAttribute(a,s));G.setIndex(I);return G}
const artMat=(gloss,t)=>{const m=lit(gloss);m.map=t;return m};
{const XR=.47,Y0=-.09,Y1=.76,tex=canvasTex(2048,1024,(x,W,H)=>{for(const back of[0,1]){const X=v=>back*1024+(v+XR)/(2*XR)*1024,Yy=v=>(Y1-v)/(Y1-Y0)*H;x.save();x.beginPath();x.rect(back*1024,0,1024,H);x.clip();
  let g=x.createLinearGradient(0,Yy(.5),0,Yy(-.05));g.addColorStop(0,'#2f62e0');g.addColorStop(1,'#2350c4');x.fillStyle=g;x.fillRect(back*1024,0,1024,H);
  // yoke over the shoulders, with piping
  const yoke=()=>{x.beginPath();x.moveTo(X(-.47),Yy(.33));x.quadraticCurveTo(X(-.33),Yy(.47),X(-.27),Yy(.545));x.quadraticCurveTo(X(0),Yy(back?.55:.475),X(.27),Yy(.545));x.quadraticCurveTo(X(.33),Yy(.47),X(.47),Yy(.33))};
  yoke();x.lineTo(X(.47),0);x.lineTo(X(-.47),0);x.fillStyle='#fff4e0';x.fill();yoke();x.lineJoin='round';x.strokeStyle='#14202b';x.lineWidth=27;x.stroke();yoke();x.strokeStyle='#ffb02e';x.lineWidth=19;x.stroke();
  // hem
  for(const[a,b,c]of[[.012,.118,'#fff4e0'],[.036,.094,'#ffb02e'],[.052,.078,'#fff4e0']]){x.fillStyle=c;x.fillRect(back*1024,Yy(b),1024,Yy(a)-Yy(b))}x.fillStyle='#14202b';for(const y of[.012,.118])x.fillRect(back*1024,Yy(y)-2,1024,5);
  // collar
  x.fillStyle='#1c3f9e';x.fillRect(back*1024,0,1024,Yy(.688));if(!back){x.beginPath();x.moveTo(X(-.13),Yy(.7));x.lineTo(X(0),Yy(.6));x.lineTo(X(.13),Yy(.7));x.fillStyle='#1c3f9e';x.fill();x.strokeStyle='#ffb02e';x.lineWidth=13;x.stroke();x.strokeStyle='#fff4e0';x.lineWidth=6;for(let i=0;i<4;i++){const y=.632+i*.016,w=.012+i*.013;x.beginPath();x.moveTo(X(-w),Yy(y));x.lineTo(X(w),Yy(y+.012*(i%2?1:-1)));x.stroke()}}
  if(back){x.textAlign='center';x.textBaseline='middle';x.lineJoin='round';x.font='900 56px "Arial Black",system-ui,sans-serif';x.fillStyle='#fff4e0';x.fillText('HOOT',X(0),Yy(.485));x.font='900 300px "Arial Black",system-ui,sans-serif';x.strokeStyle='#ffb02e';x.lineWidth=26;x.strokeText('31',X(0),Yy(.295));x.fillStyle='#fff4e0';x.fillText('31',X(0),Yy(.295))}
  else{const w=.325/(2*XR)*1024,q=.325/(Y1-Y0)*H;x.drawImage(owlArt,X(0)-w/2,Yy(.31)-q/2,w,q)}
  x.textAlign='center';x.textBaseline='middle';x.font='900 74px "Arial Black",system-ui,sans-serif';for(const s of[-1,1]){x.save();x.translate(X(s*.345),Yy(.545));x.rotate(s*.5);x.fillStyle='#2a5bd7';x.fillText('31',0,0);x.restore()}
  // stitching and mesh
  x.setLineDash([11,8]);x.lineWidth=3;x.strokeStyle='rgba(10,20,50,.42)';for(const d of[-.021,.021]){x.save();x.translate(0,d/(Y1-Y0)*H);yoke();x.stroke();x.restore()}for(const s of[-1,1]){x.beginPath();x.moveTo(X(s*.255),Yy(.5));x.quadraticCurveTo(X(s*.3),Yy(.3),X(s*.285),Yy(.12));x.stroke()}x.setLineDash([]);
  x.fillStyle='rgba(8,14,50,.17)';for(let b=0,k=0;b<H;b+=9,k++)for(let a=(k%2)*5;a<1024;a+=10){x.beginPath();x.arc(back*1024+a,b,1.9,0,7);x.fill()}
  x.restore()}});
 const g=wrapArt(sculpted(BODY.jersey),XR,Y0,Y1,.01);torso.add(inked(g,artMat(.16,tex)));torso.add(new Part().add(box(.5,.26,.34,.12),INK,[0,-.07,0]).add(cyl(.095,.105,.1,20),'#1d2731',[0,.735,.025]).build())}
"""+h[j:]
i=h.index("{const p=new Part(),M=[[-.035,.04,.045,.1]");j=h.index("const thigh=[1,-1]",i)
h=h[:i]+"""{const XR=.17,Y0=-.045,Y1=.35,tex=canvasTex(2048,1024,(x,W,H)=>{for(const back of[0,1]){const X=v=>back*1024+(v+XR)/(2*XR)*1024,Yy=v=>(Y1-v)/(Y1-Y0)*H;x.save();x.beginPath();x.rect(back*1024,0,1024,H);x.clip();x.lineJoin=x.lineCap='round';
  x.fillStyle='#fff4e0';x.fillRect(back*1024,0,1024,H);
  // wing feathers sweeping up from the chin
  const F=(pts,c)=>{for(const s of[-1,1]){x.beginPath();pts.forEach(([a,b],i)=>i%2==0||i==0?i==0?x.moveTo(X(s*a),Yy(b)):x.quadraticCurveTo(X(s*pts[i-1][0]),Yy(pts[i-1][1]),X(s*a),Yy(b)):0);x.closePath();x.fillStyle=c;x.fill();x.strokeStyle='#14202b';x.lineWidth=7;x.stroke()}};
  F([[0,-.05],[.1,-.05],[.18,-.02],[.19,.12],[.158,.235],[.15,.16],[.128,.13],[.13,.06],[.06,.035],[.02,.03],[0,.022]],'#2a5bd7');
  F([[.17,.03],[.18,.14],[.17,.27],[.145,.22],[.142,.165],[.15,.11],[.17,.03]],'#ffb02e');F([[.17,-.01],[.18,.08],[.17,.2],[.15,.16],[.15,.115],[.155,.05],[.17,-.01]],'#1c3f9e');
  if(!back){ // owl eyes on the forehead
   for(const s of[-1,1]){x.fillStyle='#ffb02e';x.strokeStyle='#14202b';x.lineWidth=9;x.beginPath();x.ellipse(X(s*.05),Yy(.268),92,72,s*.12,0,7);x.fill();x.stroke();x.fillStyle='#14202b';x.beginPath();x.ellipse(X(s*.045),Yy(.264),42,44,0,0,7);x.fill();x.fillStyle='#fff';x.beginPath();x.arc(X(s*.045)+13,Yy(.264)-15,11,0,7);x.fill();
    x.beginPath();x.moveTo(X(s*.008),Yy(.272));x.quadraticCurveTo(X(s*.05),Yy(.305),X(s*.108),Yy(.318));x.quadraticCurveTo(X(s*.075),Yy(.335),X(s*.03),Yy(.318));x.quadraticCurveTo(X(s*.012),Yy(.3),X(s*.008),Yy(.272));x.fillStyle='#2a5bd7';x.fill();x.lineWidth=7;x.stroke()}
   x.beginPath();x.moveTo(X(-.014),Yy(.252));x.lineTo(X(.014),Yy(.252));x.lineTo(X(0),Yy(.226));x.closePath();x.fillStyle='#ffb02e';x.fill();x.stroke();
   x.font='900 78px "Arial Black",system-ui,sans-serif';x.textAlign='center';x.textBaseline='middle';x.fillStyle='#ffb02e';x.strokeStyle='#14202b';x.lineWidth=12;x.strokeText('31',X(0),Yy(.0));x.fillText('31',X(0),Yy(.0));
   x.strokeStyle='#14202b';x.lineWidth=26;x.beginPath();for(let i=0;i<=60;i++){const a=i/60*6.2832,c=Math.cos(a),d=Math.sin(a),e=.77;x.lineTo(X(Math.sign(c)*Math.pow(Math.abs(c),e)*.101),Yy(.135+Math.sign(d)*Math.pow(Math.abs(d),e)*.085))}x.stroke()}
  else{x.strokeStyle='#26313c';x.lineWidth=34;for(const y of[.09,.21]){x.beginPath();x.moveTo(X(-.17),Yy(y));x.lineTo(X(.17),Yy(y));x.stroke()}}
  x.restore()}});
 const hole=(x,y,z)=>z>.02?Math.pow(Math.abs(x)/.1,2.6)+Math.pow(Math.abs(y-.135)/.084,2.6)-1:1,shell=wrapArt(slice(sculpted(BODY.mask),hole)[1],XR,Y0,Y1,-.02);head.add(inked(shell,artMat(.7,tex)));
 const p=new Part(),D='#c78f6b';p.add(ball(.128,28,18),'#10181f',[0,.15,-.012],[0,0,0],[1,1.08,.98]);
 // the man inside: brow, narrowed eyes, nose
 p.add(ball(.09,26,18),SKIN,[0,.128,.05],[0,0,0],[.98,1.12,.86]).add(ball(.019,14,10),SKIN,[0,.112,.128],[.3,0,0],[.85,1.25,.8]).add(box(.05,.008,.01,.004),'#8a4a3a',[0,.077,.117]);
 for(const q of[-1,1]){p.add(ball(.0215,18,12),'#f8fbff',[q*.036,.144,.114],[0,q*.3,q*.1],[1.15,.72,.5]).add(ball(.0112,14,10),'#3b2a1e',[q*.0335,.1435,.1235],[0,q*.2,0],[1,1,.5]).add(ball(.0055,8,6),'#0c1116',[q*.033,.1435,.1285],[0,0,0],[1,1,.5]);
  p.add(ball(.0235,18,10),D,[q*.0365,.1535,.1135],[.25,q*.3,q*.3],[1.2,.45,.62]).add(box(.05,.0125,.016,.006),'#3b2a1e',[q*.038,.1665,.1175],[0,q*.3,q*.3])}
 // cat-eye cage that follows the curve of the mask
 const Z=(x,y)=>.207-3.1*x*x-1.7*(y-.13)*(y-.13),bar=(L,q=.0046,n=22)=>p.add(tube(L.map(([x,y])=>[x,y,Z(x,y)]),q,n),STEEL),E=[];
 for(let i=0;i<=24;i++){const a=i/24*6.2832,c=Math.cos(a),d=Math.sin(a);E.push([Math.sign(c)*Math.pow(Math.abs(c),.8)*.103,.135+Math.sign(d)*Math.pow(Math.abs(d),.8)*.087])}bar(E,.0068,60);
 bar([[-.092,.075],[-.045,.071],[0,.07],[.045,.071],[.092,.075]]);bar([[-.1,.1],[-.05,.094],[0,.094],[.05,.094],[.1,.1]]);bar([[-.103,.136],[-.075,.121],[-.04,.116],[0,.127],[.04,.116],[.075,.121],[.103,.136]]);bar([[-.1,.168],[-.07,.186],[-.036,.19],[0,.176],[.036,.19],[.07,.186],[.1,.168]]);bar([[0,.221],[0,.176]],.0046,6);
 for(const x of[-.05,0,.05])bar([[x,x?.117:.127],[x*.98,.09],[x*.9,.056]],.0046,8);
 {const w=(x,y,z)=>[x*(y<0?1-Math.pow(-y/.06,2)*.45:1),y,z-x*x*5];p.add(box(.17,.1,.013,.006,w),CREAM,[0,-.082,.158],[.3,0,0]);p.add(box(.14,.014,.018,.006,(x,y,z)=>[x,y,z-x*x*5]),GOLD,[0,-.07,.164],[.3,0,0])} // throat guard
 for(const q of[-1,1])p.add(ball(.011,10,8),STEEL,[q*.128,.19,.075],[0,0,0],[.6,1,1]);
 head.add(p.build(true,shiny));head.position.set(0,.735,.07)}
"""+h[j:]
open('index.html','w').write(h)
