import re
s=open('index.html').read()
def q(a,b,n=1):
    global s
    assert a in s,a[:100]; s=s.replace(a,b,n)
def cut(a,b,new):
    global s
    i=s.index(a);j=s.index(b,i);s=s[:i]+new+s[j:]
# ---------- sound out
cut("// ---------- sound, made on the spot","function step(raw){","")
q('<button id="snd" aria-pressed="false">Sound on</button>','')
cut("const sb=()=>$('snd')","$('hand').onclick","")
q("if(S.user||S.sndT)snd('tap',clamp(v*.16,.08,.8));if(S.user&&v>2.2)try{navigator.vibrate?.(7)}catch{}","")
q("snd('shot',1);","");q("snd(k=='goal'?'goal':'save',1);","");q("if(on&&!S.sk0)snd('stop',1);","");q("wake();if(S.mode","if(S.mode")
assert 'snd(' not in s and 'wake(' not in s
# ---------- richer light: soft three-tone ramp, sky rim, gloss on leather and shells
cut("const ramp=new T.DataTexture(","const ink=new T.ShaderMaterial","""const ramp=new T.DataTexture(new Uint8Array(Array.from({length:64},(_,i)=>{const x=i/63,f=(a,b)=>smooth(a,b,x);return 98+f(.44,.53)*66+f(.6,.7)*52+f(.8,1)*39})),64,1,T.RedFormat);ramp.minFilter=ramp.magFilter=T.LinearFilter;ramp.needsUpdate=true;
const lit=gloss=>{const m=new T.MeshToonMaterial({vertexColors:true,gradientMap:ramp});m.onBeforeCompile=q=>{q.uniforms.uG={value:gloss};q.fragmentShader='uniform float uG;\\n'+q.fragmentShader.replace('#include <opaque_fragment>',`{vec3 V=normalize(vViewPosition),U=normalize((viewMatrix*vec4(-.25,1.,.2,0.)).xyz);float e=1.-clamp(dot(normal,V),0.,1.),up=clamp(dot(normal,U)*.5+.5,0.,1.);
 outgoingLight+=vec3(.62,.8,1.)*pow(e,3.)*up*.3;                                   // cool arena light on the edges
 float h=max(dot(normal,normalize(U+V)),0.);outgoingLight+=uG*(smoothstep(.93,.985,h)*.16+pow(h,90.)*.3); // sheen
 outgoingLight*=mix(vec3(.86,.9,1.),vec3(1.),up);}                                 // ice-blue bounce underneath
#include <opaque_fragment>`)};m.customProgramCacheKey=()=>'lit';return m},toon=lit(.25),shiny=lit(1);
""")
q("build(line=true){","build(line=true,mat=toon){");q("new T.Group(),m=new T.Mesh(g,toon);m.castShadow=true;m.frustumCulled=false;G.add(m)","new T.Group(),m=new T.Mesh(g,mat);m.castShadow=true;m.frustumCulled=false;G.add(m)")
q("function inked(g){const G=new T.Group(),m=new T.Mesh(g,toon)","function inked(g,mat=toon){const G=new T.Group(),m=new T.Mesh(g,mat)")
q("head.add(p.build())","head.add(p.build(true,shiny))")
q("const o=inked(g);o.matrixAutoUpdate","const o=inked(g,shiny);o.matrixAutoUpdate")
q("inked(skateG)","inked(skateG,shiny)");q("inked(padG)","inked(padG,shiny)");q("inked(sculpted(GOALIE.mitt)),block=inked(sculpted(GOALIE.block))","inked(sculpted(GOALIE.mitt),shiny),block=inked(sculpted(GOALIE.block),shiny)")
q("function tube2(cuts,M,per){","function tube2(cuts,M,per,mat){");q("g.setIndex(I);const o=inked(g);\n o.shape","g.setIndex(I);const o=inked(g,mat);\n o.shape");q("tube2(c,12,42)","tube2(c,12,42,shiny)")
# ---------- ice: clearer reflection toward the horizon, like real ice
q("opacity:.8}));ice.renderOrder=-5;","opacity:.8}));const iceU={uR:{value:1}};ice.material.onBeforeCompile=q=>{q.uniforms.uR=iceU.uR;q.vertexShader='varying vec3 vE;\\n'+q.vertexShader.replace('#include <project_vertex>','#include <project_vertex>\\nvE=mvPosition.xyz;');q.fragmentShader='varying vec3 vE;uniform float uR;\\n'+q.fragmentShader.replace('#include <opaque_fragment>','float gz=1.-clamp(abs(dot(normalize(vE),normalize((viewMatrix*vec4(0.,1.,0.,0.)).xyz))),0.,1.);diffuseColor.a=mix(1.,mix(.9,.6,smoothstep(.45,.97,gz)),uR);outgoingLight*=mix(vec3(1.02),vec3(.9,.96,1.),gz*.6);\\n#include <opaque_fragment>')};ice.renderOrder=-5;")
q("Q.refl=false;ice.material.opacity=1","Q.refl=false;iceU.uR.value=0")
# ---------- LED ribbon round the bowl
q("const fans=[];","""const led=(()=>{const t=canvasTex(1024,64,(x,w,h)=>{x.fillStyle='#0c1722';x.fillRect(0,0,w,h);x.font='italic 900 44px Impact,"Arial Narrow",sans-serif';x.textBaseline='middle';x.fillStyle='#ffb02e';x.fillText('PENALTY SHOT',30,34);x.fillStyle='#ff5a52';x.fillText('MAKE SOME NOISE',390,34);x.fillStyle='#8fd0ff';x.fillText('DANGLE',800,34)});t.wrapS=T.RepeatWrapping;const P=[],U=[],I=[];let d=0;path.forEach(([x,z,a,b],i)=>{const o=10.6,X=x+a*o,Z=z+b*o;if(i){const p=path[i-1];d+=Math.hypot(X-p[0]-p[2]*o,Z-p[1]-p[3]*o)}P.push(X,6.55,Z,X-a*.05,7.35,Z-b*.05);U.push(d/13,0,d/13,1);if(i)I.push(i*2-2,i*2,i*2-1,i*2,i*2+1,i*2-1)});const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setAttribute('uv',new T.Float32BufferAttribute(U,2));g.setIndex(I);const m=new T.Mesh(g,new T.MeshBasicMaterial({map:t,side:T.DoubleSide}));m.frustumCulled=false;stands.add(m);return t})();
const fans=[];""")
q("cheer(S.t,S.cheer);","cheer(S.t,S.cheer);led.offset.x=(S.t*.05)%1;")
# crowd: fewer triangles, light falling off up the bowl
q("new T.CapsuleGeometry(.24,.36,1,6),headG=new T.SphereGeometry(.15,7,4)","new T.SphereGeometry(.25,6,4).scale(1,1.7,.9),headG=new T.SphereGeometry(.15,6,4)")
# ---------- no first-use hitches: draw everything once while the page is still loading
q("$('msg').remove();","{const hid=[];scene.traverse(o=>{if(!o.visible){hid.push(o);o.visible=true}});snowM.count=1;cam.layers.enable(1);cam.position.set(0,1.6,9);cam.updateMatrixWorld();for(const t of[iceTex,skidM.material.map,led])R.initTexture(t);R.shadowMap.needsUpdate=true;R.compile(scene,cam);R.render(scene,cam);hid.forEach(o=>o.visible=false)}\n$('msg').remove();")
q("#call{position:fixed;","#call{will-change:transform,opacity;position:fixed;")
# remember the quality level that suited this device
q("const Q={dpr:Math.min(devicePixelRatio||1,2),refl:true,","let q0={};try{q0=JSON.parse(localStorage.getItem('dangle-q')||'{}')}catch{}\nconst Q={dpr:Math.min(devicePixelRatio||1,q0.d||2),refl:true,")
q("R.setPixelRatio(1);size()}}","R.setPixelRatio(1);size()}else return;try{localStorage.setItem('dangle-q',JSON.stringify({d:Q.dpr}))}catch{}}")
# vignette
q("</style>\n</head>","#vig{position:fixed;inset:0;pointer-events:none;background:radial-gradient(ellipse at 50% 46%,#0000 58%,#0a162455 100%)}\n</style>\n</head>")
q('<div class="hud" id="top">','<div id="vig"></div>\n<div class="hud" id="top">')
open('index.html','w').write(s)
