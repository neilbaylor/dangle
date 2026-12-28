s=open('index.html').read()
def v(n,b,D,O,e,c):
    t=s
    for a,z in(("(0.57 + force * 0.16",f"({b} + force * 0.17"),("0.68 : 0.88) - tight * 0.22",f"{D} : {O}) - tight * 0.24"),("gl.set > 0 ? 20 : gap < 4.5 ? 18 : 11",e),("* 10, -3.2, 3.2)",c)):
        assert t.count(a)==1,a;t=t.replace(a,z)
    open(n,'w').write(t)
v('ea.html',.62,.71,.93,'gl.set > 0 ? 18 : gap < 4.5 ? 16 : 10','* 9.5, -3, 3)')
v('eb.html',.67,.74,.98,'gl.set > 0 ? 17 : gap < 4.5 ? 15 : 9','* 9, -2.8, 2.8)')
v('ec.html',.72,.8,1.06,'gl.set > 0 ? 17 : gap < 4.5 ? 15 : 9','* 9, -2.8, 2.8)')
v('ed.html',.76,.84,1.12,'gl.set > 0 ? 16 : gap < 4.5 ? 14 : 9','* 8.5, -2.7, 2.7)')
