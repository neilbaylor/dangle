import glob
from playwright.sync_api import sync_playwright
F=[('bowlby-one',400,'normal'),('racing-sans-one',400,'normal'),('saira-extra-condensed',900,'normal'),('bungee',400,'normal'),('lilita-one',400,'normal'),('black-ops-one',400,'normal'),('graduate',400,'normal'),('barlow-condensed',900,'italic')]
h='<body style="background:#33475c;margin:10px;display:grid;grid-template-columns:1fr 1fr;gap:6px">'
for n,w,s in F:
  f=glob.glob(f'node_modules/@fontsource/{n}/files/{n}-latin-{w}-{s}.woff2')[0]
  h+=f'<style>@font-face{{font-family:"{n}";src:url({f})}}</style><div style="font:12px sans-serif;color:#fff">{n}<div style="font:80px/1 \'{n}\';color:#ffb02e;-webkit-text-stroke:9px #14202b;paint-order:stroke fill;transform:skewX(-8deg);padding-left:20px">GOAL! <span style="color:#8fd0ff">SAVE</span></div></div>'
open('t.html','w').write(h)
with sync_playwright() as p:
  b=p.chromium.launch();g=b.new_page(viewport={'width':1200,'height':480});g.goto('file:///home/claude/hockey/fonts/t.html');g.wait_for_timeout(500);g.screenshot(path='t.png');b.close()
