s=open('index.html').read()
def r(a,b):
    global s
    assert a in s,a[:80]
    s=s.replace(a,b,1)
# rounder, slimmer cuffs tucked into the sleeve
a=s.index("function cuff(){");b=s.index("const held=p=>")
s=s[:a]+"""function cuff(){const p=new Part(),ring=(r0,r1,h,c,x)=>p.add(cyl(r1,r0,h,24),c,[x,0,0],[0,0,-Math.PI/2],[1,1,1]);
 p.add(ball(.054,16,12),RED,[.002,0,0],[0,0,0],[1,1.12,.86]);ring(.05,.066,.085,RED,.045);ring(.067,.07,.02,CREAM,.094);ring(.07,.069,.022,DKRED,.113);
 p.add(box(.046,.06,.012,.005),INK,[.05,0,.058],[0,-.18,0]).add(box(.032,.011,.012,.004),GOLD,[.05,.012,.063],[0,-.18,0]).add(box(.032,.011,.012,.004),GOLD,[.05,-.012,.063],[0,-.18,0]);return p}
"""+s[b:]
r("limb(.06,.092,RED","limb(.07,.092,RED");r("addScaledVector(x,.13*GS)","addScaledVector(x,.112*GS)")
r("V(bx+.27-ox*.24,.76+bob,bz-.62-oy*.6)","V(bx+.4-ox*.13,.74+bob,bz-.72-oy*.6)")
r("[0,1,.1],[.75,.6,-.1],[.6,-.1,.6]","[-.1,1,.1],[.35,.9,0],[.75,.15,.5]")
r("V(bx+.5-ox*.06,1.02,bz+.02)","V(bx+.5-ox*.06,.9,bz+.06)");r("V(bx-.42+ox*.12,.98,bz-.02)","V(bx-.4+ox*.14,.8,bz+.04)")
r("cam.fov=A<.8?80:","cam.fov=S.kick*7+(A<.8?81:");r("A<1.3?76:72;","A<1.3?76:72);")
# centre-ice start, real speed
r("for(let z=24;z>zb+r","for(let z=36;z>zb+r");r("z<=24;z+=1.5","z<=36;z+=1.5");r("if(a[1]>15)continue","if(a[1]>24)continue")
r("ice.renderOrder=-5;scene.add(ice);","ice.renderOrder=-5;scene.add(ice);\n{const g=new T.PlaneGeometry(26,11).rotateX(-Math.PI/2).translate(0,0,27.5),u=g.attributes.uv,q=g.attributes.position;for(let i=0;i<u.count;i++)u.setY(i,1-(44-q.getZ(i)+4)/26);const m=new T.Mesh(g,ice.material);m.renderOrder=-5;const l=new T.Mesh(new T.PlaneGeometry(26,.36).rotateX(-Math.PI/2).translate(0,.001,26.4),new T.MeshBasicMaterial({color:'#cf2f3a',transparent:true}));l.renderOrder=-4.5;ice.add(m,l)}")
r("new T.PlaneGeometry(26,26).rotateX(-Math.PI/2).translate(0,.002,9)","new T.PlaneGeometry(26,37).rotateX(-Math.PI/2).translate(0,.002,14.5)")
r("mode:'play',user:false","v:0,kick:0,go:0,mode:'play',user:false")
r("bx:0,bz:S.user?15.5:13,","bx:0,bz:S.user?28.2:22,v:3,go:S.t,")
r("S.bz-=mix(2.1,6.2,smooth(3.5,12,g))*dt*(S.user&&!S.hold?.55:1);}","const top=mix(3.3,11.5,smooth(4.5,14,g));S.v+=(top-S.v)*(1-Math.exp(-dt*(top>S.v?2.2:9)));S.bz-=S.v*dt}\n S.kick+=((S.phase=='skate'&&S.mode=='play'?smooth(4,11,S.v):0)-S.kick)*(1-Math.exp(-dt*5));\n if(S.kick>.2&&Math.random()<S.kick*.8)spray(S.bx+(Math.random()<.5?-1:1)*(.5+Math.random()*1.3),.1+Math.random()*1.3,S.bz-3.5-Math.random()*2,0,.2,2,1);")
r("clamp(.45+S.bz*.13,.6,1.7)","clamp(.45+S.bz*.13,.6,1.7)")
r("S.bz=Math.max(2.35,S.bz-dt*1.1)","S.v*=Math.exp(-dt*1.1);S.bz=Math.max(2.3,S.bz-dt*S.v)")
r("stride+=dt*S.ts*3.1*going","stride+=dt*S.ts*(3+S.v*.55)*going")
r("Math.sin(stride*2)*.012","Math.sin(stride*2)*(.012+S.kick*.012)");r("Math.sin(stride*2)*.014","Math.sin(stride*2)*(.012+S.kick*.022)")
r("cam.rotation.set(A<.8?-.5:-.52,yaw,roll,'YXZ')","cam.rotation.set(A<.8?-.5:-.52,yaw,roll+Math.sin(stride)*.012*S.kick,'YXZ')")
r("p*.2*going,y=","p*.2*going,y=") if "p*.2*going,y=" in s else None
open('index.html','w').write(s)
