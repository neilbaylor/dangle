# The app icons (the owner's choice: the Dangle logo on navy, no puck). Run again if the logo changes: python3 icons/make.py
import re,io,os
from playwright.sync_api import sync_playwright
from PIL import Image
D=os.path.dirname(os.path.abspath(__file__))
page=open(os.path.join(D,'..','out','index.html')).read()
logo=re.search(r'(<svg class="logo".*?</svg>)',page,re.S)[1];logo=re.sub(r'<g class="pk">.*?</g></g>','',logo,flags=re.S)
def html(n,w,round_=False):
    # w: how much of the width the logo takes (a maskable icon keeps it inside the middle 4/5, which is all some launchers show)
    return f'<body style="margin:0;background:#0000"><div style="width:{n}px;height:{n}px;{"border-radius:22.5%;" if round_ else ""}background:linear-gradient(#1b2b3d,#0f1924);display:grid;place-items:center;overflow:hidden"><div style="width:{int(n*w)}px;transform:rotate(-4deg)">{logo}</div></div></body>'
with sync_playwright() as p:
    b=p.chromium.launch()
    for name,n,w in(('icon-192.png',192,.96),('icon-512.png',512,.96),('icon-maskable-512.png',512,.74),('apple-touch-icon.png',180,.94)):
        pg=b.new_page(viewport={'width':n,'height':n});pg.set_content(html(n,w));pg.screenshot(path=os.path.join(D,name),omit_background=True);pg.close();print(name)
    b.close()
