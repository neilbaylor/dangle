import sys
from pose import run
k=sys.argv[1]
if k=='L': run(['index.html'],'pL')
if k=='R': run(['index.html'],'pR',-1)
if k=='W': run(['index.html'],'pW',1,(760,390))
