# the still picture of each rink's opening view that stands in while the real one is being built (still_modern.jpg, still_vintage.jpg; build.py copies them to out/ERA/still.jpg).
# Taken 4 s into the camera's drift, phone-shaped, at twice a phone's points and sharp: it is what the loading screen shows behind its scoreboard, for seconds on a slow device.  still.py [seconds into the drift]
import sys,subprocess
from test import *
from step import CLOCK
T=float(sys.argv[1]) if len(sys.argv)>1 else 4
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for e in('modern','vintage'):
    pg=page(b,390,844,2,init=CLOCK+f"localStorage.setItem('dangle-era','{e}');localStorage.setItem('dangle-two','2,'+Date.now())");pg.wait_for_timeout(500)
    pg.add_style_tag(content='#ui,.bar,.still,#ld,#turn{display:none!important}');pg.evaluate("V.start()")
    for i in range(int(T*30)): pg.evaluate("V.step(1000/30)")
    f=f'/tmp/m2/still_{e}.png';pg.screenshot(path=f,timeout=120000)
    subprocess.run(['convert',f,'-resize','780x1688','-strip','-interlace','JPEG','-sampling-factor','4:2:0','-quality','80',f'/home/claude/duo/still_{e}.jpg']);pg.context.close()
  b.close()
import os;os._exit(0)
