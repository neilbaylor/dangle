# The picture shown when the link is posted (1200x630): A was chosen. python3 share/make.py A -> share/share_A.html, share_A.png and icons/share-1200x630.png (build.py sends it out).
# Whenever the picture changes, raise SHAREV in build.py: chat apps remember old pictures by their address.
#   The art beside this file is the game's own (film frames, maskview.py).
import os,re,sys
from playwright.sync_api import sync_playwright
D=os.path.dirname(os.path.abspath(__file__))
page=open(os.path.join(D,'..','out','index.html')).read()
logo=re.search(r'<svg class="logo"[^>]*>(.*?)</svg>',page,re.S)[1];logo=re.sub(r'<g class="pk">.*?</g></g>','',logo,flags=re.S)
LOGO=lambda w:f'<svg class="logo" width="{w}" viewBox="-130 -960 3793 1530" style="overflow:visible">{logo}</svg>'
CSS='''*{box-sizing:border-box;margin:0}body{width:1200px;height:630px;overflow:hidden;position:relative;background:#14202b;font-family:Inter,sans-serif;color:#fff}
.l{position:absolute;left:64px;top:0;height:630px;display:flex;flex-direction:column;justify-content:center;align-items:flex-start;z-index:5}.logo{filter:drop-shadow(0 10px 18px #0007)}
.fr{display:flex;align-items:center;gap:16px;font-weight:700;font-size:26px;color:#dfe8ee}.fr b{font-weight:900;font-size:27px;color:#14202b;background:#ffb02e;border-radius:9px;padding:6px 15px 7px}.url{position:absolute;left:64px;bottom:0;height:62px;line-height:60px;font-weight:900;font-size:33px;letter-spacing:.01em;color:#fff;z-index:5}
h1{font-weight:900;font-size:46px;line-height:1.12;letter-spacing:-.015em;margin:24px 0 26px;text-shadow:0 3px 14px #0009}p{font-weight:800;font-size:25px;color:#14202b;background:#ffb02e;border:4px solid #f3f6f8;border-radius:99px;padding:12px 26px;box-shadow:0 0 0 4px #14202b,0 12px 26px #0008}
.ph{position:absolute;width:276px;height:532px;border-radius:42px;background:#0a1119;padding:11px;box-shadow:0 0 0 2.5px #3a4a5a,0 30px 60px #000a}.ph div{width:100%;height:100%;border-radius:32px;background-size:cover;background-position:50% 30%}'''
RINK='''<svg style="position:absolute;inset:0" width="1200" height="630" fill="none" stroke-width="7"><rect width="1200" height="630" fill="#14202b"/><rect x="-40" y="34" width="1280" height="900" rx="170" stroke="#fff" stroke-opacity=".16"/><path d="M0 128H1200" stroke="#ff5a52" stroke-opacity=".34"/><path d="M0 599H1200" stroke="#2350b8" stroke-width="62"/><circle cx="990" cy="300" r="120" stroke="#ff5a52" stroke-opacity=".28"/><path d="M520 128a80 80 0 0 0 160 0z" fill="#6fb4ff" fill-opacity=".14" stroke="#ff5a52" stroke-opacity=".34"/></svg>'''
V={
'A':RINK+f'''<div class="url">dangle.city</div><div class="l" style="height:568px">{LOGO(490)}<h1>Beat the tender<br>with the silkiest<br>of thumbs.</h1><div class="fr"><b>FREE</b>Plays in your browser</div></div>
<div class="ph" style="left:602px;top:40px;transform:rotate(-6deg)"><div style="background-image:url(phone_dangle.jpg)"></div></div><div class="ph" style="left:856px;top:62px;transform:rotate(6deg)"><div style="background-image:url(phone_goal.jpg)"></div></div>''',
'B':f'''<div style="position:absolute;left:560px;top:-8px;width:660px;height:650px;background:url(mask_modern.jpg) 0 0/660px"></div><div style="position:absolute;left:560px;top:-8px;width:660px;height:650px;background:url(mask_vintage.jpg) 15px 0/660px;clip-path:polygon(354px 0,100% 0,100% 100%,354px 100%)"></div>
<div style="position:absolute;left:910px;top:0;width:8px;height:630px;background:#ffb02e;box-shadow:0 0 0 3px #14202b"></div>
<svg style="position:absolute;inset:0" width="1200" height="630"><path d="M0 0H590Q690 315 560 630H0Z" fill="#1c3f9e"/><path d="M590 -5Q690 315 560 635" stroke="#ffb02e" stroke-width="10" fill="none"/></svg>
<div class="l">{LOGO(510)}<h1>Beat the goalie<br>with one thumb.</h1><p>Free · plays in your browser</p></div>''',
'C':f'''<div style="position:absolute;inset:0;background:url(wide.jpg) 0 0/1500px;background-position:145px -70px"></div><div style="position:absolute;inset:0;background:linear-gradient(90deg,#14202b 12%,#14202bf0 34%,#14202b88 52%,#14202b00 68%)"></div>
<div class="l">{LOGO(520)}<h1>Dangle, deke<br>and go top shelf.</h1><p>Free · plays in your browser</p></div>'''}
with sync_playwright() as p:
  b=p.chromium.launch()
  for k in sys.argv[1:] or ['A']:
    f=os.path.join(D,f'share_{k}.html');open(f,'w').write(f'<!DOCTYPE html><meta charset="utf-8"><style>{CSS}</style><body>{V[k]}')
    pg=b.new_page(viewport={'width':1200,'height':630});pg.goto('file://'+f);pg.evaluate("document.fonts.ready.then(()=>1)");pg.wait_for_timeout(300);pg.screenshot(path=os.path.join(D,f'share_{k}.png'));pg.close()
  b.close()
from PIL import Image
import imagequant
if os.path.exists(os.path.join(D,'share_A.png')): imagequant.quantize_pil_image(Image.open(os.path.join(D,'share_A.png')).convert('RGB').convert('RGBA'),dithering_level=1.0,max_colors=256).save(os.path.join(D,'..','icons','share-1200x630.png'),optimize=True)
