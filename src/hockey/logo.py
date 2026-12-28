from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools import subset
import base64,io
src='fonts/node_modules/@fontsource/molle/files/molle-latin-400-italic.woff2'
f=TTFont(src);gs=f.getGlyphSet();cm=f.getBestCmap();upm=f['head'].unitsPerEm;k=1000/upm
x=0;d='';pos=[]
for ch in 'Dangle':
    g=cm[ord(ch)];p=SVGPathPen(gs,ntos=lambda v:str(round(v)));gs[g].draw(TransformPen(p,(k,0,0,-k,x,0)));d+=p.getCommands();pos.append(round(x));x+=gs[g].width*k
W=round(x);print('width',W,pos)
# tail: leaves the last letter, dips under the word and runs back to the puck
tail=f"M{W-60} -40C{W+110} -60 {W+150} 90 {W+20} 190C{W-330} 420 {W-1200} 330 {150} 372C{W-1150} 270 {W-420} 300 {W-110} 130C{W-20} 78 {W-10} 20 {W-60} -40Z"
puck=f'<g transform="translate(95 372) rotate(-7)"><ellipse cx="0" cy="0" rx="125" ry="54" fill="#14202b" stroke="#14202b" stroke-width="44"/><path d="M-125 0v48a125 54 0 0 0 250 0V0z" fill="#26313c"/><ellipse rx="125" ry="54" fill="#4a5a68"/><ellipse rx="86" ry="35" fill="#34424f"/></g>'
word=d+tail
svg=f'''<svg class="logo" viewBox="-130 -960 {W+350} 1640" role="img" aria-label="Dangle"><g transform="rotate(-5 {W//2} 0)" stroke-linejoin="round"><path d="{word}" fill="#0b141d" stroke="#0b141d" stroke-width="150" transform="translate(12 26)" opacity=".55"/><path id="lw" d="{word}" fill="#14202b" stroke="#14202b" stroke-width="140"/><path d="{word}" fill="#d92f35" stroke="#d92f35" stroke-width="84"/><path d="{word}" fill="#fff4e0" stroke="#fff4e0" stroke-width="10"/>{puck}</g></svg>'''
open('logo.svg','w').write(svg.replace('<svg ','<svg xmlns="http://www.w3.org/2000/svg" '))
o=subset.Options();o.flavor='woff2';o.layout_features=['kern','liga'];s=subset.Subsetter(o);s.populate(text='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz!0123456789 ');ff=TTFont(src);s.subset(ff);b=io.BytesIO();ff.flavor='woff2';ff.save(b);open('molle.b64','w').write(base64.b64encode(b.getvalue()).decode());print('font bytes',len(b.getvalue()),'svg',len(svg))
open('logo.inline','w').write(svg)
