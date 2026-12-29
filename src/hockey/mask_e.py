# one-off: turns the trial mask (mask2.py) into the chosen one, silver cat-eye cage on a blue shell with the owl's face
import re
s=open('mask_try.html').read()
def R(a,b,n=1):
  global s;assert s.count(a)==n,(a[:70],s.count(a));s=s.replace(a,b)
def cut(a,b,new):
  global s;i=s.index(a);j=s.index(b,i);s=s[:i]+new+s[j:]
R("        const MP = (window.MK || {}).paint || 'cream',\n          BASE = { cream: '#fff4e0', owl: '#2a5bd7', night: '#16283d' }[MP];\n        x.fillStyle = BASE;","        x.fillStyle = '#2a5bd7';")
R("        const C3 = { cream: ['#2a5bd7', '#ffb02e', '#1c3f9e'], owl: ['#fff4e0', '#ffb02e', '#fff4e0'], night: ['#2a5bd7', '#ffb02e', '#2a5bd7'] }[MP];","        const C3 = ['#fff4e0', '#ffb02e'];")
R("          [2, 0.03, 0.118, 142],","          [0, 0.03, 0.118, 142],")
cut("        // over the top: a stripe of the darker colour","        if (MP == 'owl') {","")
R("        if (MP == 'owl') {\n          // the owl's face","        {\n          // the owl's face")
R("          brow(MP == 'cream' ? '#2a5bd7' : MP == 'owl' ? '#1c3f9e' : '#fff4e0', 1);","          brow('#1c3f9e', 1);")
R("x.fillStyle = MP == 'night' ? '#ffb02e' : '#fff4e0';","x.fillStyle = '#fff4e0';")
R("    const MC = (window.MK || {}).cage || 'grid',\n      DARK = MC == 'cat',\n      CAGE = DARK ? '#2b3744' : '#dfe8ee',","    const CAGE = '#dfe8ee',")
R("N[i] *= DARK ? 0.12 : q > 0.005 ? 0.65 : 0.36;","N[i] *= q > 0.005 ? 0.65 : 0.36;")
R("      TOP = { grid: 0.221, cat: 0.223, chrome: 0.223, wide: 0.227 }[MC],\n      top = (t) => TOP - (MC == 'wide' ? 0.03 : 0.012) * t * t,\n      low = (t) => 0.018 + (MC == 'grid' ? 0.012 : 0.03) * t * t,\n      side = (y) => mix(0.62, MC == 'wide' ? 1.2 : 1.12, smooth(0.0, 0.16, y)),","      TOP = 0.223,\n      top = (t) => TOP - 0.012 * t * t,\n      low = (t) => 0.018 + 0.03 * t * t,\n      side = (y) => mix(0.62, 1.12, smooth(0.0, 0.16, y)),")
cut("    if (MC == 'grid') {","      // the cat's eye: a big almond hole","    {\n")
cut("    } else {\n      // the tall one","    // the fittings that hold it","    }\n")
assert not re.search(r'\bMC\b|\bMP\b|window\.MK',s)
open('index.html','w').write(s)
