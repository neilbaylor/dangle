import re
s=open('index.html').read()
def q(a,b):
    global s
    assert a in s,a[:100]; s=s.replace(a,b,1)
def cut(a,b,new):
    global s
    i=s.index(a);j=s.index(b,i);s=s[:i]+new+s[j:]
logo=open('logo.inline').read();small=re.sub(r'<path[^>]*opacity=".55"/>','',logo).replace('id="lw" ','')
# ---------- head
q("family=Squada+One&family=Barlow:wght@500;600","family=Barlow:wght@600&family=Barlow+Condensed:wght@700")
i=s.index("<meta name=\"claude:search\"");j=s.index(">",i)+1
s=s[:i]+'<meta name="claude:search" content="First-person 3D hockey penalty shot. A title screen with a script logo leads into a rush: you see your own gloves, stick, puck and skates, drag to stickhandle, toe drag or fake the goalie, and let go to shoot. Each new shot waits for a tap, and you can shoot left or right. Ink-outlined cartoon 3D look in a packed arena. Also: deke game, breakaway, shootout.">'+s[j:]
cut(".hud{position:fixed","#call{",""".bar{position:fixed;z-index:3;left:0;right:0;top:calc(10px + env(safe-area-inset-top));padding:0 max(14px,env(safe-area-inset-right)) 0 max(12px,env(safe-area-inset-left));display:flex;justify-content:space-between;align-items:flex-start;pointer-events:none}
svg{display:block;width:100%;height:auto}
#home{pointer-events:auto;width:124px;padding:0;border:0;background:none;cursor:pointer;transition:opacity .25s}
#score{font:700 38px/1 "Barlow Condensed",Barlow,sans-serif;font-variant-numeric:tabular-nums;text-align:right;-webkit-text-stroke:6px #14202b;paint-order:stroke fill;transition:opacity .25s}
#score small{display:block;font:600 13px/1.3 Barlow,sans-serif;-webkit-text-stroke:3px #14202b}
#tally{display:flex;justify-content:flex-end;gap:5px;margin-top:5px;-webkit-text-stroke:0}#tally i{width:13px;height:13px;border-radius:50%;border:2.5px solid #14202b;background:#6d7f92}#tally i.g{background:#ffb02e}
#ui{position:fixed;inset:0;z-index:2;display:flex;flex-direction:column;align-items:center;pointer-events:none;text-align:center;padding:calc(9vh + env(safe-area-inset-top)) 20px calc(7vh + env(safe-area-inset-bottom));transition:opacity .3s}
#ui .logo{width:min(88vw,520px,78vh);filter:drop-shadow(0 6px 18px #0a162466)}
#shoots{display:flex;align-items:center;gap:8px;pointer-events:auto;padding:4px 4px 4px 15px;border-radius:26px;background:#14202be6;font-size:16px}
#shoots button{font:600 16px Barlow,sans-serif;min-height:44px;min-width:66px;border:0;border-radius:22px;background:none;color:#fff;cursor:pointer}
#shoots button[aria-pressed=true]{background:#d92f35}
button:focus-visible{outline:3px solid #ffb02e;outline-offset:2px}
#go{margin:auto 0 0;font:400 34px/1.2 Molle,cursive;color:#fff4e0;-webkit-text-stroke:9px #14202b;paint-order:stroke fill;animation:beat 1.5s ease-in-out infinite}
@keyframes beat{50%{transform:scale(1.06)}}
#tip{margin:10px 0 0;max-width:330px;padding:9px 15px;border-radius:12px;background:#14202bd9}
.title #home,.title #score,.play #ui{opacity:0}.title #home,.play #shoots{pointer-events:none;visibility:hidden}
.wait #ui .logo,.wait #tip{display:none}.wait #ui{padding-top:calc(13px + env(safe-area-inset-top))}.wait #shoots{order:-1;padding-left:4px}.wait #shoots span{display:none}.wait #shoots button{min-width:52px}
@media(prefers-reduced-motion:reduce){#go{animation:none}}
""")
q("</style>","@font-face{font-family:Molle;font-style:normal;src:url(data:font/woff2;base64,"+open('molle.b64').read()+") format('woff2')}\n</style>")
s=re.sub(r"\nh1,#score\{-webkit-text-stroke[^\n]*","",s);s=re.sub(r"@media\(min-width:800px\)\{#hint[^\n]*\n","",s)
s=re.sub(r"\n#tally\{display:flex[^\n]*","",s) if s.count("#tally{display:flex")>1 else s
s=s.replace('font-family:"Squada One",Impact,sans-serif','font-family:Molle,cursive')
# ---------- body
i=s.index('<div class="hud" id="top">');j=s.index('<div id="call"',i)
s=s[:i]+f'''<div class="bar"><button id="home" aria-label="Dangle, back to the title screen">{small}</button><div id="score">0/0<small>goals / shots</small><div id="tally" aria-hidden="true"></div></div></div>
<div id="ui"><h1 style="margin:0">{logo}</h1><div id="shoots" role="group" aria-label="Which way you shoot"><span>Shoots</span><button id="hL" aria-pressed="true">Left</button><button id="hR" aria-pressed="false">Right</button></div><p id="go">Tap to start</p><p id="tip">Drag to stickhandle, let go to shoot. For a toe drag, reach wide, then pull down and in.</p></div>
'''+s[j:]
i=s.index('<div class="hud" id="bot">');j=s.index("</div>",i)+7;s=s[:i]+s[j:]
q("<body>",'<body class="title">')
# ---------- flow
s=s.replace("$('hint').style.opacity=0","0")
cut("function view(m){","const hot=","""function view(m){S.mode=m;P=null;S.hold=false;reset();S.orb=m=='gear'?[2.55,.5]:[.45,.14];if(m=='gear'){S.bz=9;S.pz=7.18}if(m=='goalie'){S.bz=12;S.pz=10.4}S.swing=0} // goalie and gear are model views, used when working on the art
function screen(n){if(screen.now!=n){screen.now=n;document.body.className=n;$('go').textContent=n=='wait'?'Tap for next shot':'Tap to start'}}
function setHand(h){S.hand=h;$('hL').setAttribute('aria-pressed',h>0);$('hR').setAttribute('aria-pressed',h<0);try{localStorage.setItem('dangle-hand',h)}catch{}}
$('hL').onclick=()=>setHand(1);$('hR').onclick=()=>setHand(-1);$('home').onclick=()=>{S.user=false;P=null;S.hold=false;reset()};
try{if(localStorage.getItem('dangle-hand')=='-1')setHand(-1)}catch{}
""")
q("$('hand').click()","setHand(-1)")
q("else if(S.phase!='skate'&&S.end&&S.end-S.t<1.2)reset()}","else if(S.wait)reset()}")
q("function reset(){","function reset(){S.wait=false;screen(S.user?'play':'title');")
q("if(S.end&&S.t>S.end-(S.won?.35:.7))","if(!S.user&&S.end&&S.t>S.end-.4)")
i=s.index("if(S.end&&S.t>S.end&&S.rest&&S.t>S.rest+1.1)reset()");s=s[:i]+"if(S.end&&!S.wait&&S.rest&&S.t>S.rest+(S.user?.35:1.1)&&S.t>S.end-(S.user?.9:0)){if(S.user){S.wait=true;screen('wait')}else reset()}"+s[i+len("if(S.end&&S.t>S.end&&S.rest&&S.t>S.rest+1.1)reset()"):]
q("mode:'play',user:false","wait:false,mode:'play',user:false")
# ---------- ads right round the boards, one mesh and one picture
cut("// board signs (invented sponsors)","// roof lights","""// ads all the way round (every sponsor invented): one mesh, one picture
{const A=[['Five Hole Tire','#14202b','#ffb02e','tire'],['Backhand Bakery','#2a5bd7','#fff','loaf'],['Saucer Pass Pizza','#fff4e0','#a51f2b','slice'],['Odd Man Movers','#0f6b63','#fff','box'],['Slapshot Coffee','#4a2c1c','#ffe2b0','cup'],['Fresh Sheet Laundry','#bfe6ff','#1c3f9e','drop'],['Bar Down Plumbing','#ffb02e','#14202b','drop'],['Breakaway Travel','#7a2f8f','#fff','sun'],
 ['Hat Trick Hats','#a51f2b','#fff4e0','hat'],['Stick Tap Electric','#14202b','#8fd0ff','bolt'],['Glove Side Grocery','#2f7d3a','#fff','sun'],['Celly Ice Cream','#ff9db8','#6b1a3a','cone'],['Biscuit & Basket','#1c3f9e','#ffb02e','loaf'],['Toe Drag Towing','#e8612c','#fff','tire'],['Overtime Diner','#f4f8fb','#d92f35','cup'],['Top Shelf Pantry','#d92f35','#fff','box']];
 const CW=1024,RH=128,t=canvasTex(CW*2,RH*8,()=>{}),x=t.image.getContext('2d');
 const icon=(k,c,b)=>{x.fillStyle=x.strokeStyle=c;x.lineWidth=9;x.lineCap=x.lineJoin='round';x.beginPath();
  if(k=='tire'){x.arc(0,0,34,0,7);x.fill();x.fillStyle=b;x.beginPath();x.arc(0,0,17,0,7);x.fill();x.fillStyle=c;x.beginPath();x.arc(0,0,7,0,7);x.fill()}
  else if(k=='loaf'){x.ellipse(0,4,42,25,0,0,7);x.fill();x.strokeStyle=b;x.lineWidth=6;for(const d of[-17,0,17]){x.beginPath();x.moveTo(d-5,-9);x.lineTo(d+5,12);x.stroke()}}
  else if(k=='slice'){x.moveTo(-34,-28);x.quadraticCurveTo(0,-44,34,-28);x.lineTo(0,40);x.fill();x.fillStyle=b;for(const[a,d]of[[-9,-14],[12,-8],[0,10]]){x.beginPath();x.arc(a,d,6,0,7);x.fill()}}
  else if(k=='box'){x.fillRect(-32,-24,64,52);x.fillStyle=b;x.fillRect(-7,-24,14,20)}
  else if(k=='cup'){x.fillRect(-26,-18,44,46);x.beginPath();x.arc(20,4,13,-1.5,1.5);x.stroke();x.lineWidth=6;for(const d of[-14,4]){x.beginPath();x.moveTo(d,-26);x.quadraticCurveTo(d+8,-34,d,-42);x.stroke()}}
  else if(k=='drop'){x.moveTo(0,-40);x.quadraticCurveTo(30,-2,26,14);x.arc(0,14,26,0,3.1416);x.quadraticCurveTo(-30,-2,0,-40);x.fill()}
  else if(k=='sun'){x.arc(0,0,19,0,7);x.fill();for(let i=0;i<8;i++){const a=i*.785;x.beginPath();x.moveTo(Math.cos(a)*28,Math.sin(a)*28);x.lineTo(Math.cos(a)*38,Math.sin(a)*38);x.stroke()}}
  else if(k=='hat'){x.fillRect(-22,-34,44,46);x.fillRect(-40,10,80,12);x.fillStyle=b;x.fillRect(-22,-4,44,9)}
  else if(k=='bolt'){x.moveTo(12,-42);x.lineTo(-24,8);x.lineTo(-3,8);x.lineTo(-12,42);x.lineTo(25,-10);x.lineTo(4,-10);x.fill()}
  else if(k=='cone'){x.moveTo(-21,2);x.lineTo(21,2);x.lineTo(0,44);x.fill();x.beginPath();x.arc(0,-13,23,0,7);x.fill()}};
 const paint=()=>{A.forEach(([n,b,f,k],i)=>{const X=(i%2)*CW,Y=(i>>1)*RH;x.save();x.beginPath();x.rect(X,Y,CW,RH);x.clip();x.fillStyle=b;x.fillRect(X,Y,CW,RH);x.globalAlpha=.13;x.fillStyle=f;x.beginPath();x.moveTo(X+CW-250,Y);x.lineTo(X+CW,Y);x.lineTo(X+CW,Y+RH);x.lineTo(X+CW-320,Y+RH);x.fill();x.globalAlpha=1;
   x.font=(i%3==1?'400 78px Molle':'700 italic 88px "Barlow Condensed","Arial Narrow",sans-serif');x.textBaseline='middle';const w=Math.min(x.measureText(n).width,CW-210),L=X+(CW-w-112)/2;x.save();x.translate(L+44,Y+RH/2);icon(k,f,b);x.restore();x.fillStyle=f;x.fillText(n,L+112,Y+RH/2+5,CW-210);x.restore()});t.needsUpdate=true};
 paint();try{Promise.all([document.fonts.load('78px Molle'),document.fonts.load('italic 700 88px "Barlow Condensed"')]).then(paint,paint)}catch{}
 // walk the boards from the middle of the end wall outward
 const D=[0];path.forEach((p,i)=>{if(i)D.push(D[i-1]+Math.hypot(p[0]-path[i-1][0],p[1]-path[i-1][1]))});let mid=0;path.forEach((p,i)=>{if(p[1]==-3.35&&p[0]<0)mid=D[i]-p[0]});
 const at=d=>{let i=1;while(i<D.length-1&&D[i]<d)i++;const k=clamp((d-D[i-1])/(D[i]-D[i-1]||1),0,1),a=path[i-1],b=path[i];return a.map((v,j)=>mix(v,b[j],k))};
 const P=[],U=[],K=[],I=[],step=3.05,wide=2.85;for(let n=Math.ceil((.8-mid)/step);;n++){const c=mid+n*step;if(c+wide/2>D[D.length-1]-.3)break;const a=((n%16)+16)%16,u0=(a%2)/2,v1=1-(a>>1)/8;for(let j=0;j<=6;j++){const p=at(c+(j/6-.5)*wide),o=-.022,k=.5+.5*Math.exp(-(p[0]*p[0]+(p[1]+3)**2)/90),e=P.length/3;for(const[y,v]of[[.27,v1-.125+.002],[.985,v1-.002]]){P.push(p[0]+p[2]*o,y,p[1]+p[3]*o);U.push(u0+.001+j/6*.498,v);K.push(k,k,k*1.05)}if(j)I.push(e-2,e,e-1,e,e+1,e-1)}}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setAttribute('uv',new T.Float32BufferAttribute(U,2));g.setAttribute('color',new T.Float32BufferAttribute(K,3));g.setIndex(I);const m=new T.Mesh(g,new T.MeshBasicMaterial({map:t,vertexColors:true,side:T.DoubleSide}));m.frustumCulled=false;world.add(m)}
""")
open('index.html','w').write(s)
