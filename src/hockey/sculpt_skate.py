# The player's skate, with the blade holder and steel sculpted on their own at a finer step (the steel is 3 mm thick: at the boot's step it came out a lumpy wedge).
# Replaces only skate: in ./legs.js; the shin stays as it is.
src=open('sculpt_legs.py').read()
a=src.index("# holder: two towers");b=src.index("Sk=s.mesh(")
exec(src[:a]+"Sk0=s.mesh((-.075,.06,-.21),(.075,.39,.17),.0024,4700)\n")
h=Sculpt(.004,sw)
# towers: wide where they meet the sole, waisted, raked toward each other; a slim rail between them that grips the steel; a toe horn and a heel tail on the rail
for z,rk,hz in((-.098,.26,.033),(.076,-.24,.03)):
    h.box((0,.083,z),(.0185,.012,hz+.006),.009,CREAM,(rk,0,0),.014).box((0,.062,z-rk*.02),(.0105,.02,hz-.004),.008,CREAM,(rk,0,0),.014)
h.box((0,.0405,-.008),(.0058,.0068,.146),.0052,CREAM,k=.012)
h.box((0,.046,-.152),(.0052,.006,.016),.0046,CREAM,(.5,0,0),.01).box((0,.046,.136),(.0052,.006,.014),.0046,CREAM,(-.5,0,0),.01)
# the steel: thin, long, its ends rockered up by the warp
h.box((0,.018,-.008),(.00165,.0172,.166),.0015,ST,k=.0008)
Hm=h.mesh((-.03,-.006,-.2),(.03,.105,.175),.001,1500)
V=np.concatenate([Sk0[0],Hm[0]]);N=np.concatenate([Sk0[1],Hm[1]]);C=np.concatenate([Sk0[2],Hm[2]]);F=np.concatenate([Sk0[3],Hm[3]+len(Sk0[0])])
print('skate',len(V),len(F))
L=open('legs.js').read().split('\n');i=[k for k,l in enumerate(L) if l.startswith('skate:')][0];L[i]='skate:'+pack((V,N,C,F))+',';open('legs.js','w').write('\n'.join(L))
