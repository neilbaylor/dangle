s=open('index.html').read()
def q(a,b):
    global s
    assert a in s,a[:100]; s=s.replace(a,b,1)
q("const iceU={uR:{value:1}};","// the mirror image is drawn small into its own picture, then softened and mixed into the ice\nconst MIR=new T.WebGLRenderTarget(4,4,{colorSpace:T.SRGBColorSpace,samples:0}),iceU={uR:{value:1},tM:{value:MIR.texture},uS:{value:new T.Vector2(1,1)}};")
q("q.uniforms.uR=iceU.uR;","Object.assign(q.uniforms,iceU);")
q("varying vec2 vW;uniform float uR,uGoal;","varying vec2 vW;uniform float uR,uGoal;uniform sampler2D tM;uniform vec2 uS;")
q("diffuseColor.a=mix(1.,mix(.9,.6,smoothstep(.45,.97,gz)),uR);","float keep=mix(1.,mix(.9,.6,smoothstep(.45,.97,gz)),uR);diffuseColor.a=1.;")
i=s.index("outgoingLight*=li;");s=s[:i]+"outgoingLight*=li;if(uR>.5){vec2 sc=gl_FragCoord.xy*uS;float by=uS.y*3.2;vec3 mr=texture2D(tM,sc).rgb*.4+texture2D(tM,sc+vec2(0.,by)).rgb*.3+texture2D(tM,sc-vec2(0.,by)).rgb*.3;outgoingLight=mix(mr,outgoingLight,keep);}"+s[i+len("outgoingLight*=li;"):]
import re
i=s.index("const ice=new T.Mesh(");j=s.index("}));",i);seg=s[i:j+4];print(seg)
s=s[:i]+seg.replace("transparent:true,opacity:.8","")+s[j+4:]
s=s.replace("ice.renderOrder=-5;","ice.renderOrder=4;",1).replace("m.renderOrder=-5;const l=","m.renderOrder=4;const l=",1)
i=s.index("R.info.render.frame++;");i=s.rindex("\n",0,i);j=s.index("trM.visible=S.mode=='play';R.shadowMap.needsUpdate=true;R.render(scene,cam)}",i)
print(s[i:j]);old=s[i:j]
s=s[:i]+"""
 if(Q.refl){R.info.render.frame++; // the shadow pass marks skinned meshes as current; without this the reflection lags a frame
  R.setRenderTarget(MIR);R.setClearColor('#7d9fc8');R.clear();world.scale.y=-1;ice.visible=shade.visible=trM.visible=snowM.visible=crowd.visible=stands.visible=glow.visible=TR.visible=halo.visible=skidM.visible=false;sheen.visible=true;cam.layers.disable(1);R.render(scene,cam);
  R.setRenderTarget(null);skidM.visible=S.mode=='play'&&S.sk0>0}
 R.setClearColor(INK);R.clear();cam.layers.enable(1);world.scale.y=1;ice.visible=shade.visible=snowM.visible=crowd.visible=stands.visible=glow.visible=TR.visible=halo.visible=true;sheen.visible=false;"""+s[j:]
q("snowM.material.uniforms.uH.value=h*R.getPixelRatio();","{const p=R.getPixelRatio();snowM.material.uniforms.uH.value=h*p;MIR.setSize(Math.max(2,Math.round(w*p*.5)),Math.max(2,Math.round(h*p*.5)));iceU.uS.value.set(1/Math.floor(w*p),1/Math.floor(h*p))}")
open('index.html','w').write(s)
