# The app icons (the owner's choice, F5): the goalie's mask with the Dangle logo on a blue band under it. Run again if the logo or the mask changes: python3 icons/make.py
# (mask_art.jpg and mask_art_wide.jpg are the game's own goalie: hockey/maskview.py, VIEWS=front, ZM 3.1 and 2.4)
import re,io,os,base64
from playwright.sync_api import sync_playwright
D=os.path.dirname(os.path.abspath(__file__))
page=open(os.path.join(D,'..','out','index.html')).read()
logo=re.search(r'<svg class="logo"[^>]*>(.*?)</svg>',page,re.S)[1];logo=re.sub(r'<g class="pk">.*?</g></g>','',logo,flags=re.S)
b64=lambda f:'data:image/jpeg;base64,'+base64.b64encode(open(os.path.join(D,f),'rb').read()).decode()
def svg(art,x,y,w,band,lw,ly):
    # art: picture, its corner and width; band: height of the blue band's edge at the sides; lw, ly: the logo's width and top (all in a 512 square)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="100%" viewBox="0 0 512 512"><image href="{b64(art)}" x="{x}" y="{y}" width="{w}" height="{w*1182/1200:.1f}"/>
<path d="M0 {band}V512H512V{band}Q256 {band+66} 0 {band}Z" fill="#1c3f9e"/><path d="M-10 {band}Q256 {band+66} 522 {band}" fill="none" stroke="#ffb02e" stroke-width="9"/>
<g transform="translate({256-lw/2-1} {ly}) scale({lw/3793}) translate(130 960)">{logo}</g></svg>'''
FULL=svg('mask_art.jpg',-94,-92,700,330,470,318)
SAFE=svg('mask_art_wide.jpg',-49,-42,610,298,300,302) # a maskable icon: some launchers cut a circle out of it and show only the middle four fifths
if __name__=='__main__':
    with sync_playwright() as p:
        b=p.chromium.launch()
        for name,n,s in(('icon-192.png',192,FULL),('icon-512.png',512,FULL),('icon-maskable-512.png',512,SAFE),('apple-touch-icon.png',180,FULL)):
            pg=b.new_page(viewport={'width':n,'height':n});pg.set_content(f'<body style="margin:0;background:#1c3f9e">{s}');pg.screenshot(path=os.path.join(D,name));pg.close();print(name)
        b.close()
