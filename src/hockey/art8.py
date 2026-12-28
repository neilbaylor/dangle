s=open('index.html').read()
def r(a,b,n=1):
    global s
    assert a in s,a[:100]; s=s.replace(a,b,n)
r("bz-.66+out*.2*going","bz-.4+out*.2*going");r("bz-.84-lead*.17,k)","bz-.64-lead*.15,k)")
r("bz-.36+out*.1*going-k*(.02+lead*.08))","bz-.1+out*.1*going-k*(.06+lead*.06))")
r("bz+.2),knee","bz+.36),knee") if "bz+.2),knee" in s else r("bz+.12),knee","bz+.36),knee")
r("const lz=-.86+","const lz=-.66+");r("f=.92,x0=","f=.72,x0=")
r("S.br*(A<.8?.13:.1)","S.br*(A<.8?.1:.08)")
r("s.vertexShader='varying vec3 vI,vP;","s.vertexShader='varying float vH;varying vec3 vI,vP;");r("vP=position;","vP=position;vH=fract(sin(dot(vI.xz,vec2(12.99,78.2)))*437.5);")
r("s.fragmentShader='varying vec3 vI,vP;","s.fragmentShader='varying float vH;varying vec3 vI,vP;");r("float h=fract(sin(vI.x*12.99+vI.z*78.2)*437.5),y=vP.y;","float h=vH,y=vP.y;")
open('index.html','w').write(s)
