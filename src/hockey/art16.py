h=open('index.html').read()
def r(a,b,n=1):
    global h
    assert a in h,a[:100]; h=h.replace(a,b) if n==0 else h.replace(a,b,n)
i=h.index("  x.textAlign='center';x.textBaseline='middle';x.font='900 74px");j=h.index("  // stitching and mesh",i);h=h[:i]+h[j:]
r("if(to===gear){const U=[]","{const U=[]");r("inked(g,to===gear?cloth:toon)","inked(g,cloth)")
# lettering: let the phone lift each letter once and slide it, instead of repainting it every frame
r("#call s{display:inline-block;","#call s{will-change:transform,opacity;display:inline-block;");r("#call b{display:grid;","#call b{will-change:transform;display:grid;")
open('index.html','w').write(h)
