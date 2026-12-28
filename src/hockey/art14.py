h=open('index.html').read()
def r(a,b):
    global h
    assert a in h,a[:110]; h=h.replace(a,b,1)
# fine scratches near the player, tiled; fades out before it could shimmer
r("const ice=new T.Mesh(","""const scuff=canvasTex(1024,1024,(x,W)=>{x.fillStyle='#808080';x.fillRect(0,0,W,W);x.lineCap='round';let q=11;const n=()=>(q=(q*16807)%2147483647)/2147483647;
 for(let i=0;i<150;i++){const a=n()*W,b=n()*W,d=n()*6.283,l=60+n()*330,k=(n()-.5)*1.1,lt=n()<.62,w=.7+n()*1.9,al=.10+n()*.30;x.strokeStyle=lt?`rgba(255,255,255,${al})`:`rgba(58,92,120,${al*.8})`;x.lineWidth=w;
  for(const ox of[-W,0,W])for(const oy of[-W,0,W]){x.beginPath();x.moveTo(a+ox,b+oy);x.quadraticCurveTo(a+ox+Math.cos(d)*l*.5,b+oy+Math.sin(d)*l*.5,a+ox+Math.cos(d+k)*l,b+oy+Math.sin(d+k)*l);x.stroke()}}
 for(let i=0;i<520;i++){const a=n()*W,b=n()*W,s=.6+n()*1.8;x.fillStyle=n()<.7?'rgba(255,255,255,.34)':'rgba(70,104,132,.22)';x.fillRect(a,b,s,s)}});scuff.wrapS=scuff.wrapT=T.RepeatWrapping;scuff.colorSpace=T.NoColorSpace;
const ice=new T.Mesh(""")
r("uS:{value:new T.Vector2(1,1)}}","uS:{value:new T.Vector2(1,1)},tD:{value:scuff}}")
r("uniform sampler2D tM;","uniform sampler2D tM,tD;")
r("li=mix(li,li*vec3(1.5,.45,.45)+vec3(.12,0.,0.),uGoal*.75);","li=mix(li,li*vec3(1.4,.62,.62)+vec3(.08,0.,0.),uGoal*.5);float fd=1.-smoothstep(3.5,10.,-vE.z);if(fd>0.)li*=1.+(texture2D(tD,vW*.31).r-.5)*.62*fd;")
# jersey cloth: mesh holes and stitched seams
r("const o=inked(g);o.g=g;o.r0=r0;","if(to===gear){const U=[];for(let i=0;i<=SR;i++)for(let j=0;j<SM;j++)U.push(ST[i],1-Math.abs(2*j/SM-1));g.setAttribute('uv',new T.Float32BufferAttribute(U,2))}const o=inked(g,to===gear?cloth:toon);o.g=g;o.r0=r0;")
i=h.index("function sleeve(to=gear")
h=h[:i]+"""const cloth=lit(.18);cloth.map=canvasTex(1536,512,(x,W,H)=>{x.fillStyle='#fff';x.fillRect(0,0,W,H);x.fillStyle='rgba(30,14,30,.2)';for(let b=0,k=0;b<H;b+=9,k++)for(let a=(k%2)*5;a<W;a+=10){x.beginPath();x.arc(a,b,1.9,0,7);x.fill()}
 x.strokeStyle='rgba(20,10,20,.34)';x.lineWidth=2.4;x.setLineDash([9,6]);for(const t of[.692,.7075,.7375,.8075,.8375,.853,.938]){x.beginPath();x.moveTo(t*W,0);x.lineTo(t*W,H);x.stroke()}});cloth.map.anisotropy=4;
"""+h[i:]
open('index.html','w').write(h)
