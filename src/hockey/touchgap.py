# (dangle13) how near the DRAWN blade comes to the puck at each touch the play makes (stickgap.py V=1, grouped into touches): touchgap.py FILE[,FILE2] scene,scene [HZ]
# per scene and hand: the closest approach at each touch (cm of clear ice; below 0 the blade is drawn inside the puck), then how many touches never came within 3 cm, and the worst.
import sys,os,subprocess,re
D=os.path.dirname(os.path.abspath(__file__));files=sys.argv[1].split(',');sc=sys.argv[2].split(',');hz=(sys.argv+['60'])[3]
for f in files:
  tot=far=0;worst=-9;deep=9;rows=[]
  for s in sc:
    o=subprocess.run(['python3',D+'/stickgap.py',f,s],env=dict(os.environ,V='1',HZ=hz),capture_output=True,text=True).stdout
    ep=[];cur=None;last=-9;prev=1e9
    for i,l in enumerate(o.split('\n')):
      m=re.match(r'\s*(?:\S+\s+[LR]\s+)?(\d+) (\w+) side (\S+) u (\S+) gap (\S+) up (\S+) (on|free)',l)
      if not m: continue
      n=int(m.group(1))
      if n<prev-5 and prev<1e9: ep.append('|');cur=None   # the other hand begins
      prev=n
      if m.group(7)=='on' and m.group(2)!='drag' and float(m.group(5))<100:
        g=float(m.group(5))
        if cur is None or i-last>2: cur=[g];ep.append(cur)
        else: cur[0]=min(cur[0],g)
        last=i
    v=[e[0] for e in ep if e!='|'];tot+=len(v);far+=sum(x>3 for x in v);worst=max([worst]+v);deep=min([deep]+v)
    rows.append(f'{s:8} '+' '.join('|' if e=='|' else f'{e[0]:.1f}' for e in ep))
  print('=====',f,hz,'Hz: touches',tot,' never within 3 cm:',far,' furthest %.1f cm, deepest %.1f cm'%(worst,deep));print('\n'.join(rows))
