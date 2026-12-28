s=open('index.html').read()
def v(n,b,D,O,e,c,cap,re,sp):
    t=s
    for a,z in(("(0.57 + force * 0.16",f"({b} + force * 0.16"),("0.68 : 0.88) - tight * 0.22",f"{D} : {O}) - tight * 0.22"),("gl.set > 0 ? 20 : gap < 4.5 ? 18 : 11",e),("* 10, -3.2, 3.2)",c),("clamp(p, 0.06, 0.72)",f"clamp(p, 0.08, {cap})"),("(gl.set > 0 ? 0.06 : 0.14)",re),("* 7, -2.3, 2.3)",sp)):
        assert t.count(a)==1,a;t=t.replace(a,z)
    open(n,'w').write(t)
v('ea.html',.6,.7,.9,'gl.set > 0 ? 18 : gap < 4.5 ? 15 : 9','* 9, -2.8, 2.8)',.62,'(gl.set > 0 ? 0.09 : 0.18)','* 6, -1.8, 1.8)')
v('eb.html',.6,.72,.92,'gl.set > 0 ? 16 : gap < 4.5 ? 13 : 8','* 8, -2.4, 2.4)',.62,'(gl.set > 0 ? 0.12 : 0.22)','* 5, -1.4, 1.4)')
def h(n,m,a,b):
    t=open(n).read()
    for x,z in(("gl.set > 0 ? 14.25 : gl.bite > 0 ? 6 : 7.5",a),("(gl.set > 0 ? 0.27 : 0.22)",b)):
        assert x in t;t=t.replace(x,z)
    open(m,'w').write(t)
E='gl.set > 0 ? 18 : gap < 4.5 ? 16 : 10'
v('t1.html',.66,.72,.94,E,'* 9.5, -3, 3)',.64,'(gl.set > 0 ? 0.07 : 0.15)','* 6.5, -2.1, 2.1)');h('t1.html','ea.html','gl.set > 0 ? 11 : gl.bite > 0 ? 5 : 6.5','(gl.set > 0 ? 0.22 : 0.19)')
v('t1.html',.7,.75,.98,E,'* 9, -2.8, 2.8)',.66,'(gl.set > 0 ? 0.07 : 0.15)','* 6.5, -2.1, 2.1)');h('t1.html','eb.html','gl.set > 0 ? 9.5 : gl.bite > 0 ? 5 : 6','(gl.set > 0 ? 0.21 : 0.18)')
R='(gl.set > 0 ? 0.06 : 0.14)';Q='* 7, -2.3, 2.3)'
v('t1.html',.67,.73,.95,E,'* 9.5, -3, 3)',.65,R,Q);h('t1.html','ea.html','gl.set > 0 ? 11 : gl.bite > 0 ? 5 : 6.5','(gl.set > 0 ? 0.22 : 0.19)')
v('t1.html',.69,.74,.97,'gl.set > 0 ? 20 : gap < 4.5 ? 18 : 11','* 10, -3.2, 3.2)',.66,R,Q);h('t1.html','eb.html','gl.set > 0 ? 11 : gl.bite > 0 ? 5 : 7.5','(gl.set > 0 ? 0.22 : 0.2)')
