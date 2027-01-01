# Dangle's own fonts, so it looks the same on every device and without a connection ("Let's host all fonts ourselves in both games"). fonts.py OUTDIR, called by build.py before the build gets its name.
# DG: Inter (SIL Open Font License), 500 to 800 the text cut, 900 the display cut. DGSerif: Gelasio (as wide as Georgia), DGSlab: Rokkitt, DGScript: Pinyon Script (all SIL OFL), DGMark: Permanent Marker
# (Apache 2.0). Licences in fonts/lic. Each stands first; what was asked for before stays behind it.
import sys,os,shutil,glob
O=sys.argv[1];H='/home/claude/duo/fonts/';os.makedirs(O+'fonts',exist_ok=True)
for f in glob.glob(H+'*.woff2'): shutil.copyfile(f,O+'fonts/'+os.path.basename(f))
FACES=[('DG',500,'normal','i5'),('DG',600,'normal','i6'),('DG',700,'normal','i7'),('DG',800,'normal','i8'),('DG',900,'normal','d9'),('DG',900,'italic','d9i'),('DGSerif',700,'normal','serif7'),('DGSerif',700,'italic','serif7i'),('DGSlab',700,'normal','slab7'),('DGScript',400,'normal','script'),('DGMark',400,'normal','mark')]
if os.path.exists(O+'fonts/d8.woff2'): os.remove(O+'fonts/d8.woff2')
q='"Segoe UI"'
RULES=[]
for Q in ('"','\\"'):
    RULES+=[('system-ui,-apple-system,%sSegoe UI%s'%(Q,Q),'DG,system-ui,-apple-system,%sSegoe UI%s'%(Q,Q)),('%sArial Black%s'%(Q,Q),'DG,%sArial Black%s'%(Q,Q)),('%sMarker Felt%s'%(Q,Q),'DGMark,%sMarker Felt%s'%(Q,Q)),('%sSnell Roundhand%s'%(Q,Q),'DGScript,%sSnell Roundhand%s'%(Q,Q))]
RULES+=[('Rockwell,Georgia','DGSlab,Rockwell,Georgia'),('Rockwell,"Rockwell Std"','DGSlab,Rockwell,"Rockwell Std"'),('px Georgia,','px DGSerif,Georgia,'),('px system-ui,','px DG,system-ui,'),('Inter,system-ui','DG,system-ui')]
n={}
for f in ['index.html']+[os.path.relpath(p,O) for p in glob.glob(O+'*.js')+glob.glob(O+'*/*.js')]:
    if f in('three.min.js','sw.js','rink.js') or f.startswith('music/'): continue
    s=t=open(O+f).read()
    for a,b in RULES:
        k=t.count(a)
        if k: t=t.replace(a,b);n[a]=n.get(a,0)+k
    t=t.replace('DG,DG,','DG,')
    if t!=s: open(O+f,'w').write(t)
for a in ('"Arial Black"','"Marker Felt"','"Snell Roundhand"','Rockwell,"Rockwell Std"','px Georgia,'): assert n.get(a),('no longer asked for?',a)
h=open(O+'index.html').read()
css=''.join("@font-face{font-family:%s;font-weight:%d;font-style:%s;font-display:block;src:url(fonts/%s.woff2) format('woff2')}"%(a,w,s,f) for a,w,s,f in FACES)
i=h.index('<style>');h=h[:i]+''.join('<link rel="preload" as="font" type="font/woff2" crossorigin href="fonts/%s.woff2">'%f for f in('i7','i8','d9'))+'\n<style>'+css+'</style>\n'+"<script>/* the rinks paint words on canvases: they wait for these (4 s at most) */window.DANGLEFONTS=document.fonts?Promise.race([Promise.all(%s.map(f=>document.fonts.load(f))),new Promise(r=>setTimeout(r,4000))]).catch(()=>0):0</script>\n"%str(['%s%d 40px %s'%('italic ' if s=='italic' else '',w,a) for a,w,s,f in FACES])+h[i:]
open(O+'index.html','w').write(h)
p=O+'shell.js';s=open(p).read();a=".then(() => window.DANGLESND?.up)";assert s.count(a)==1
open(p,'w').write(s.replace(a,".then(() => window.DANGLEFONTS) // its own fonts are in before anything is painted with them\n        "+a))
print('fonts',n)
