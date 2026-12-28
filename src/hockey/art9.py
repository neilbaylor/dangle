s=open('sculpt_legs.py').read()
i=s.index("s=Sculpt(.005,sw)");j=s.index("# shin: sock over",i)
s=s[:i]+"""s=Sculpt(.005,sw)
# boot
s.box((0,.152,.07),(.045,.066,.058),.042,BK,k=.03).box((0,.232,.072),(.0445,.072,.05),.04,BK,(-.1,0,0),.04).box((0,.142,-.04),(.045,.042,.09),.038,BK,(-.1,0,0),.04).box((0,.19,-.02),(.037,.036,.07),.032,BK,(-.74,0,0),.04).box((0,.288,.105),(.024,.045,.0145),.014,BK,(.12,0,0),.035)
s.box((0,.118,-.128),(.0465,.034,.05),.034,SG,k=.004).box((0,.128,-.082),(.0455,.036,.004),.0038,INK,(-.25,0,0),.002)
s.box((0,.094,-.018),(.0385,.0085,.138),.008,INK,k=.004)
for q in(-1,1):
    s.box((q*.0425,.168,.08),(.0092,.05,.043),.0085,SG,(-.08,0,0),.004)
    s.box((q*.0462,.158,-.012),(.0062,.0075,.088),.006,RED,(-.2,q*.05,0),.002).box((q*.0462,.134,-.022),(.0058,.004,.07),.0038,CREAM,(-.2,q*.05,0),.002)
    s.box((q*.0425,.266,.074),(.0068,.0075,.038),.006,RED,(-.08,0,0),.002)
    s.box((q*.0238,.2195,-.0385),(.0085,.0075,.072),.0072,SG,(-.76,0,0),.004)
s.box((0,.3,.05),(.031,.007,.034),.0065,INK,(-.1,0,0),.004)
# tongue and laces
s.box((0,.286,-.006),(.0305,.043,.0135),.013,H('#e4ddcf'),(-.42,0,0),.006).box((0,.319,-.0225),(.029,.0125,.0145),.0122,RED,(-.5,0,0),.004)
for i in range(7): s.box((0,.177+i*.0158,-.0945+i*.0165),(.0285,.0044,.0056),.0042,CREAM,(-.76,.3*(-1)**i,0),.001)
# holder: two towers and a bridge you can see through, then the steel
s.box((0,.066,-.092),(.0165,.026,.034),.0125,CREAM,(.22,0,0),.012).box((0,.066,.078),(.0165,.026,.031),.0125,CREAM,(-.22,0,0),.012).box((0,.0415,-.008),(.0085,.0085,.148),.0075,CREAM,k=.02)
s.box((0,.0185,-.008),(.0026,.0175,.162),.0024,ST)
Sk=s.mesh((-.075,-.01,-.21),(.075,.39,.17),.0024,5600)
"""+s[j:]
i=s.index("l=Sculpt(.03)");s=s[:i]+"""tp=lambda q:(lambda t:np.stack([q[...,0]/t,q[...,1],(q[...,2]-.008)/t+.008],-1))(.74+.26*np.clip((q[...,1]-.02)/.17,0,1)**.8)
l=Sculpt(.03,tp)
"""+s[i+len("l=Sculpt(.03)\n"):]
i=s.index("Sh=bands(");j=s.index("open('legs.js'",i)
s=s[:i]+"""l.dist0=l.dist
Sh=l.mesh((-.1,-.09,-.12),(.1,.54,.12),.0045,1500)
"""+s[j:]
open('sculpt_legs.py','w').write(s)

h=open('index.html').read()
def r(a,b):
    global h
    assert a in h,a[:100]; h=h.replace(a,b,1)
r("shinG=sculpted(LEGS.shin);","shinG=(()=>{const g=sculpted(LEGS.shin),y=k=>(a,b)=>b-k;g.deleteAttribute('color');return new Part().paint(g,[[y(.3),RED],[y(.252),CREAM],[y(.18),INK],[y(.132),CREAM]],RED).build().children[0].geometry})();")
# printed stick
r("const stickM=(()=>{","""const stickTex=canvasTex(4096,512,(x,W)=>{const P=t=>t*W;for(const row of[0,1]){x.save();x.beginPath();x.rect(0,row*256,W,256);x.clip();x.translate(0,row*256);
  const band=(a,b,c)=>{x.fillStyle=c;x.fillRect(P(a),0,P(b-a)+1,256)};
  band(0,.62,'#1d2731');let g=x.createLinearGradient(P(.33),0,P(.60),0);g.addColorStop(0,'#d92f35');g.addColorStop(.72,'#d92f35');g.addColorStop(1,'#8f1d28');x.fillStyle=g;x.fillRect(P(.325),0,P(.262),256);
  // slashes where the colours meet
  for(const[a,w,c]of[[.300,.012,'#fff4e0'],[.317,.007,'#ffb02e'],[.585,.010,'#fff4e0'],[.6,.005,'#ffb02e']]){x.fillStyle=c;x.beginPath();x.moveTo(P(a),0);x.lineTo(P(a+w),0);x.lineTo(P(a+w)+46,128);x.lineTo(P(a+w),256);x.lineTo(P(a),256);x.lineTo(P(a)+46,128);x.fill()}
  // pinstripe along the top edge
  x.fillStyle='#fff4e0';x.fillRect(P(.345),0,P(.225),15);x.fillStyle='#1d2731';for(let i=0;i<9;i++){x.beginPath();x.moveTo(P(.36+i*.023),0);x.lineTo(P(.366+i*.023),0);x.lineTo(P(.366+i*.023)+14,15);x.lineTo(P(.36+i*.023)+14,15);x.fill()}
  // name down both sides (second row is flipped for right-hand sticks)
  for(const[t,c]of[[.455,'#fff4e0'],[.215,'#5b6d7e']]){x.save();x.translate(P(t),128);x.scale(row?-.62:.62,1);x.fillStyle=c;x.font='italic 900 92px system-ui,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif';x.textAlign='center';x.textBaseline='middle';x.fillText('DANGLE',0,4);x.restore()}
  // grip tape, wrapped on a slant
  band(0,.105,'#f3e9d6');for(let i=0;i<10;i++){x.strokeStyle='#b9ad98';x.lineWidth=5;x.beginPath();x.moveTo(P(i*.0112),0);x.lineTo(P(i*.0112)+22,256);x.stroke();x.fillStyle='#ffffff55';x.fillRect(P(i*.0112)+16,0,9,256)}
  // hosel and blade: dark carbon, then white tape with overlaps, fuzz and puck marks
  band(.62,1,'#222d38');for(let i=0;i<120;i++){x.fillStyle=i%2?'#2b3845':'#1b252f';x.fillRect(P(.625)+(i*37%440),(i*53)%256,16,16)}
  band(.757,1,'#f6eddc');for(let i=0;i<11;i++){const a=P(.757+i*.0232);x.fillStyle='#d9cfbd';x.beginPath();x.moveTo(a,0);x.lineTo(a+7,0);x.lineTo(a+25,256);x.lineTo(a+18,256);x.fill();x.fillStyle='#ffffff90';x.beginPath();x.moveTo(a+8,0);x.lineTo(a+17,0);x.lineTo(a+35,256);x.lineTo(a+26,256);x.fill()}
  for(let i=0;i<34;i++){const a=P(.80+.15*((i*.618)%1)),b=70+120*((i*.377)%1);x.fillStyle='rgba(38,49,60,'+(.05+.09*((i*.73)%1))+')';x.beginPath();x.ellipse(a,b,18+30*((i*.29)%1),9+16*((i*.51)%1),i,0,7);x.fill()}
  x.restore()}});stickTex.wrapT=T.RepeatWrapping;stickTex.repeat.set(1,.5);
const stickMat=lit(.6);stickMat.map=stickTex;
const stickM=(()=>{""")
i=h.index("const o=tube2(c,12,46,shiny)");h=h[:i]+"for(const q of c)q[1]='#ffffff';"+h[i:].replace("tube2(c,12,46,shiny)","tube2(c,12,46,stickMat)",1)
r("g.setIndex(I);const o=inked(g,mat);","{const U=[];for(let i=0;i<R;i++)for(let j=0;j<M;j++)U.push(ST[i],1-Math.abs(2*((j/M+.25)%1)-1));g.setAttribute('uv',new T.Float32BufferAttribute(U,2))}g.setIndex(I);const o=inked(g,mat);")
r("function setHand(h){S.hand=h;","function setHand(h){S.hand=h;stickTex.offset.y=h>0?.5:0;")
r("w=mix(.0118,.0098,tp)+knob;h=mix(.0165,.0195,tp)+knob","w=mix(.0135,.0108,tp)+knob;h=mix(.0185,.0205,tp)+knob")
r("w=mix(w,.0098,q)","w=mix(w,.0108,q)")
# shin stands up out of the boot
r("bz-.1+out*.1*going-k*(.06+lead*.06))","bz-.36+out*.1*going-k*(.1+lead*.1))")
r("V(0,.2,.075).applyQuaternion","V(0,.225,.066).applyQuaternion")
open('index.html','w').write(h)
