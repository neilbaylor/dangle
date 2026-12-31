# the controls on the opening screen: a coach's board that draws the four moves. build.py puts html() in place of the old lines of text, and css() in the sheet
import json,os
PEN=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/pen.json')) # the pen that writes the title (penmake.py)
FF='system-ui,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif'
arrow=lambda k,x,y,a:f'<path class="a{k}" transform="translate({x} {y}) rotate({a})" d="M-7 -6L1 0L-7 6" fill="none" stroke="var(--c{k})" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/>'
line=lambda k,d:f'<path class="dr d{k}" pathLength="100" d="{d}" stroke="var(--c{k})" stroke-width="3.6"/>'
word=lambda k,x,y,a,b,e='start':f'<text x="{x}" y="{y}" text-anchor="{e}" fill="var(--c{k})">{a}<tspan class="s" x="{x}" dy="17">{b}</tspan></text>'
def html():
  sq='M160 150'+''.join(f'q{(-1)**i*13} -6 0 -12' for i in range(5))
  # two pictures, one exactly over the other: the board itself (it never changes, so its shadow is worked out once) and, on a layer of its own, the lines that
  # draw themselves with everything that lies over them (arrows, puck, words). Drawing a line then repaints only that layer, never the board and its shadow.
  return f'''<div id="moves" role="img" aria-label="Drag to dangle. Pull back to toe drag. Flick to shoot. Flick and hold to fake a shot. Hold wide to go right and left."><svg viewBox="0 0 320 178" aria-hidden="true"><rect x="4" y="4" width="312" height="170" rx="12" fill="var(--board)" stroke="var(--ink)" stroke-width="8"/><rect x="4" y="4" width="312" height="170" rx="12" fill="none" stroke="var(--frame)" stroke-width="4.5"/>
<g fill="none" stroke-linecap="round"><path d="M14 32H306" stroke="var(--bred)" stroke-width="2" stroke-opacity=".55"/><path d="M138 32a22 17 0 0 0 44 0" fill="var(--crease)" stroke="var(--bred)" stroke-width="2" stroke-opacity=".7"/><path d="M146 32V17H174V32" stroke="var(--bred)" stroke-width="3.4" stroke-linejoin="round"/></g></svg><svg class="mv" viewBox="0 0 320 178" aria-hidden="true"><g fill="none" stroke-linecap="round">
{line(1,sq)}{line(2,'M168 121C186 117 192 134 179 149')}{line(3,'M161 86L171 24')}{line(4,'M151 157C119 152 105 118 114 90C121 69 133 52 147 33')}</g>{arrow(2,179,149,131)}{arrow(3,171,24,-81)}{arrow(4,147,33,-50)}
<circle cx="160" cy="158" r="8" fill="var(--chalk)"/><text x="187" y="50" fill="var(--c3)">Flick<tspan class="s"> to shoot</tspan></text><text x="187" y="70" fill="var(--c5)">+ hold<tspan class="s"> to fake</tspan></text>{word(1,187,104,'Drag','to dangle')}{word(2,201,143,'Pull back','to toe drag')}<text x="103" y="92" text-anchor="end" fill="var(--c4)">Hold wide<tspan class="s" x="103" dy="17">to go right</tspan><tspan class="s" x="103" dy="16">and left</tspan></text></svg></div>'''
def css():
  draw=lambda k,a,b:f'@keyframes dr{k}{{0%,{a}%{{stroke-dashoffset:101}}{b}%,93%{{stroke-dashoffset:0;opacity:1}}98%,100%{{stroke-dashoffset:0;opacity:0}}}}'+('' if k==1 else f'@keyframes a{k}{{0%,{b-2}%{{opacity:0}}{b}%,93%{{opacity:1}}98%,100%{{opacity:0}}}}')
  return '''
/* the coach's whiteboard, white with the team's blue in the modern rink ("let's move the home instructions back to white"), cream with the barn's green in the old one: it draws the moves one after another. Taps go through it to the game */
#moves{--ink:#14202b;--board:#fbfdff;--frame:#2350b8;--bred:#e0685e;--crease:#d5e6fb;--chalk:#14202b;--c1:#2350b8;--c2:#c97a08;--c3:#d43a30;--c4:#1f8f5a;--say:#2350b8;--soft:#1c2a38;display:block;position:relative;flex:none;width:min(338px,88vw);height:auto;margin-top:11px}#moves>svg:first-child{filter:drop-shadow(0 8px 10px #0a162466)}#moves>.mv{position:absolute;left:0;top:0;will-change:transform}
[data-era=vintage] #moves{--ink:#f1e8d2;--board:#f1e8d2;--frame:#2f5a41;--bred:#a8402f;--crease:#dccfa9;--chalk:#2b1c13;--c1:#2f5a41;--c2:#a86a12;--c3:#a8402f;--c4:#3f7a55;--say:#2f5a41;--soft:#2b1c13}
#moves text{font:800 18px FF;fill:var(--say)}#moves .s{font-size:14.5px;font-weight:600;fill:var(--soft)}
.look:not(.title) #moves{animation:none}#ui.again #moves,#ui.again .logo{display:none}
.dr{stroke-dasharray:100 200;animation:11s ease-in-out infinite}.d1{animation-name:dr1}.d2{animation-name:dr2}.d3{animation-name:dr3}.d4{animation-name:dr4}.a2{animation:a2 11s infinite}.a3{animation:a3 11s infinite}.a4{animation:a4 11s infinite}.ld .dr,.play .dr{animation-name:none;stroke-dashoffset:101}.ld #moves [class^=a],.play #moves [class^=a]{animation:none;opacity:0}


/* the sound switch: a small round-ended button in the top corner of the opening screen, the speaker alone (lit when on, plain when off); the logo sits a little lower to leave air under it. The fill, the words and the speaker's waves ease between the two. */
#snd{--trk:#14202b;--on:#ffb02e}[data-era=vintage] #snd{--trk:#2b1c13;--on:#dca545}#snd{display:block;position:absolute;top:calc(env(safe-area-inset-top) + 9px);right:calc(env(safe-area-inset-right) + 11px);padding:3px;border-width:2.5px;border-radius:99px;pointer-events:auto}
#snd:before{inset:3px;width:auto;height:auto;border-radius:99px;transform:scaleX(.82)!important;opacity:0;transition:opacity .24s,transform .28s cubic-bezier(.3,1.4,.5,1)}#snd:has(button[aria-pressed=true]):before{opacity:1;transform:none!important}
#snd button{display:flex;flex-direction:row;align-items:center;gap:7px;padding:0 10px;height:27px;min-height:0;width:auto;transition:color .24s}
#snd svg{display:block;width:22px;height:17.6px;flex:none;overflow:visible}#snd b{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap}#snd b:after{content:' off'}#snd button[aria-pressed=true] b:after{content:' on'}
#snd .w,#snd .x{transition:opacity .22s,transform .22s;transform-box:fill-box;transform-origin:0 50%}#snd button[aria-pressed=true] .x,#snd button[aria-pressed=false] .w{opacity:0;transform:scale(.6)}
#ui#ui:not(.again) #moves{margin-top:24px}#ui#ui:not(.again) .logo{margin-top:22px}
.wait #snd,#ui.again #snd,.nosnd #snd{display:none}
@media(prefers-reduced-motion:no-preference){[data-in] #ui:not(.again):not(.back) #snd{animation-delay:var(--td,0s)}.play #ui:not(.again) #snd{animation:sup .38s cubic-bezier(.45,0,.9,.55) both}.title #ui.back #snd{animation:sup_ .32s .02s cubic-bezier(.15,.6,.4,1) both}}@keyframes sup{from{transform:translateY(0) scale(1);opacity:1}to{transform:translateY(-9vh) scale(.94);opacity:0}}@keyframes sup_{from{transform:translateY(-9vh) scale(.94);opacity:0}to{transform:translateY(0) scale(1);opacity:1}}.play #snd{pointer-events:none}
'''.replace('FF',FF)+draw(1,0,12)+draw(2,17,24)+draw(3,30,36)+draw(4,42,55)+'''
/* title right under the top of the screen (or the app's own bar); the open space falls between the toggles and 'Tap to start', where the goalie is */
#ui:not(.again){padding-top:calc(1.5vh + env(safe-area-inset-top));padding-bottom:calc(3vh + env(safe-area-inset-bottom))}#ui:not(.again) .logo{width:min(64vw,520px,60vh)}#ui:not(.again) #picks{margin-top:2px}
/* 'Tap to start' is a button to look at (the tap itself can land anywhere) */
#ui #go{padding:13px 34px;border-radius:999px;font-size:25px;-webkit-text-stroke:0;background:#ffb02e;color:#14202b;border:3px solid #f3f6f8;box-shadow:0 0 0 3px #14202b,0 8px 16px #0a162466}#ui.again #go{font-size:29px;padding:17px 0;width:min(84vw,360px)}[data-era=vintage] #ui #go{background:#dca545;color:#2b1c13;border-color:#efe2c4;box-shadow:0 0 0 3px #241a14,0 8px 16px #0a162466}
@media(max-height:700px){#moves{width:min(300px,88vw)}#ui:not(.again){padding-bottom:calc(2vh + env(safe-area-inset-bottom))}#ui:not(.again) .logo{width:min(64vw,42vh)}}
@media(max-height:640px){#moves{width:252px;margin-top:7px}#ui:not(.again) .logo{width:190px}}
@media(max-height:480px){#moves{width:178px;margin-top:5px}#ui:not(.again) .logo{width:190px}#ui:not(.again) #go{padding:6px 24px;font-size:20px;margin-bottom:0}}
/* upright phone: toggles, board and button are one column of equal width, the board above the button */
@media(min-height:481px){#ui:not(.again){--ew:calc(min(134px,17.500vh)*2 + 20px);--bw:min(90vw,calc(var(--ew)*1.2))}#ui:not(.again) #moves{order:1;width:var(--ew);margin-top:auto}#ui:not(.again) .logo{width:var(--bw)}#ui:not(.again) #go{order:2;margin-top:12px;width:calc(var(--bw) - 6px);padding-left:0;padding-right:0}#ui:not(.again){--ew:min(346px,92vw);--bw:var(--ew)}#ui:not(.again) #picks{flex-direction:row;align-items:stretch;--cw:min(80px,20.4vw);--ph:calc(var(--cw)*.8);gap:10px}#ui:not(.again) #hand img{height:var(--ph)}#ui:not(.again) .tog b{font-size:14px}#ui:not(.again) #go{padding:15.8px 0;font-size:31px;margin-top:0}#ui:not(.again) #moves{margin-top:min(3vh,24px);margin-bottom:auto}}@media(min-height:481px) and (max-height:612px){#ui:not(.again) .logo{width:66vw}#ui:not(.again) #moves{width:86vw;max-width:310px;margin-top:9px}#ui:not(.again) #go{padding:10px 0;font-size:27px}}
#ui h1{position:relative}.pko{position:absolute;inset:0;pointer-events:none}#ui h1>svg .pk{visibility:hidden}.pk,.pko,#ui h1:after{display:none!important}
.ld #ui{visibility:hidden!important}#ld{--o1:#2a5bd7;--o2:#ffb02e;--o3:#1c3f9e;--o4:#f4f8fb;--o5:#14202b;--lb:#101b2c;--lr:#ffb02e;--lt:#8fd0ff;--lg:#9adcff;position:fixed;inset:0;z-index:8;display:grid;place-items:center}#ld:before{content:"";position:absolute;inset:0;background:#14202b;transition:transform .62s cubic-bezier(.6,0,.9,.4)}
#ld.v{--o1:#2f5a41;--o2:#dca545;--o3:#1e3d2c;--o4:#f1e8d2;--o5:#2b1c13;--lb:#2b1c13;--lr:#dca545;--lt:#e9d9b4;--lg:#dca545}#ld.v:before{background:#2b1c13}
#ld .lb{position:relative;width:min(78vw,322px);box-sizing:border-box;margin-top:-6vh;padding:22px 22px 24px;border-radius:18px;background:var(--lb);border:5px solid var(--lr);box-shadow:inset 0 0 0 5px #0a131e,0 18px 40px #0009;text-align:center;font-family:system-ui,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;will-change:transform}
#ld svg{display:none}#ld b{display:block;font-size:13px;font-weight:800;letter-spacing:.22em;color:var(--lt)}
#ld em{display:block;font-style:normal;font-weight:900;font-size:58px;line-height:1;margin:6px 0 12px;color:var(--lr);font-variant-numeric:tabular-nums;text-shadow:0 0 18px color-mix(in srgb,var(--lr) 40%,#0000)}
#ld i{display:block;height:8px;border-radius:8px;background:#0a131e;overflow:hidden}#ld u{display:block;height:100%;background:var(--lg);box-shadow:0 0 12px var(--lg);transform:scaleX(0);transform-origin:0 50%;will-change:transform}
#ld.out{pointer-events:none}#ld.out:before{transform:translateY(102%)}#ver{position:absolute;left:calc(env(safe-area-inset-left,0px) + 28px);bottom:max(8px,calc(env(safe-area-inset-bottom,0px) - 8px));font:600 12px/1.4 Inter,system-ui,sans-serif;letter-spacing:.08em;color:#fff;opacity:.45;transition:opacity .3s}#ld.out #ver{opacity:0}#ld:before{z-index:-2}#ld svg.rk{display:block;position:absolute;inset:0;margin:0 auto;width:min(100%,70vh);height:100%;overflow:hidden;z-index:-1;transition:transform .62s cubic-bezier(.6,0,.9,.4)}#ld.out .rk{transform:translateY(102%)}#ld.v .rk{filter:sepia(.9) saturate(.7) hue-rotate(-12deg) brightness(1.1)}#ld>.logo{position:fixed;display:block;margin:0;z-index:1;pointer-events:none;visibility:hidden;transform:translateY(var(--dy,0px))}#ld.out>.logo{animation:dkl .95s both}html.lgo .look .logo{visibility:hidden!important}html.lg1 [data-in] #ui:not(.again):not(.back) .logo{animation:none!important}
@keyframes dkl{0%{transform:translateY(var(--dy,0px));animation-timing-function:cubic-bezier(.5,0,.25,1)}46%{transform:translateY(-7px) skewX(-11deg);animation-timing-function:cubic-bezier(.4,0,.4,1)}68%{transform:translateY(3px) skewX(6deg);animation-timing-function:cubic-bezier(.4,0,.4,1)}86%{transform:translateY(0) skewX(-1.6deg);animation-timing-function:ease-in-out}100%{transform:none}}#ld.out .lb{transform:translateY(105vh) rotate(3deg);transition:transform .55s cubic-bezier(.55,0,.85,.35)}
@media(prefers-reduced-motion:reduce){#ld.out .lb{transition:none;transform:none}}
@media(hover:hover) and (pointer:fine) and (min-width:700px) and (min-height:481px){
#ui#ui#ui{left:0;top:0;right:auto;bottom:auto;width:calc(100vw / var(--dk,1));height:820px;transform:scale(var(--dk,1));transform-origin:0 0;padding:26px 20px 40px;--cw:128px;--ph:110px;--ew:276px;--bw:330px}
#ui#ui#ui h1,#ui#ui#ui .logo{width:330px;margin:0}
#ui#ui#ui #picks{margin:20px 0 0;gap:14px}
#ui#ui#ui #moves{width:330px;margin:20px 0 0}
#ui#ui#ui #go{margin:auto 0 0;width:330px;box-sizing:border-box}
#ui#ui#ui.again #picks{position:absolute;left:0;right:0;top:auto;bottom:150px;margin:0;--cw:104px;--ph:64px}
#ui#ui#ui.again #hand button{width:var(--cw);box-sizing:border-box}
#ui#ui#ui #go{width:362px;box-sizing:border-box;font-size:32px;padding:19px 0}
#ui#ui#ui.again #go{width:453px}
#ui#ui#ui #moves{width:362px;box-sizing:border-box}
}
@media(hover:hover) and (pointer:fine) and (min-width:1001px) and (min-height:481px){
html,body{background:#090e14}
body:before{content:"";position:fixed;inset:-50px;z-index:0;pointer-events:none;background:url(modern/still.jpg) 50% 70%/cover;filter:blur(26px) brightness(.45)}
body:has(.look[data-on][data-era=vintage]):before{background-image:url(vintage/still.jpg)}
.look.look{outline:5px solid #ffb02e}.look.look[data-era=vintage]{outline-color:#dca545}
.look.look{left:50%;right:auto;width:1000px;margin-left:-500px;contain:layout;overflow:hidden}
#ui#ui#ui{width:calc(1000px / var(--dk,1))}
#inst#inst{left:calc(50% - 489px)}
/* the loading screen keeps to the same 1000 as the game, between the same gold rails, with a rink drawn for that width */
#ld:before{left:50%;right:auto;width:1000px;margin-left:-500px}#ver{left:calc(50% - 456px);bottom:16px}
}
#inst{position:fixed;z-index:5;top:calc(env(safe-area-inset-top) + 9px);left:calc(env(safe-area-inset-left) + 11px);box-sizing:border-box;height:38px;min-height:0;min-width:0;margin:0;padding:0 14px 0 10px;display:flex;align-items:center;gap:7px;font:800 14px system-ui,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;color:#14202b;background:#ffb02e;border:2.5px solid #f3f6f8;border-radius:99px;box-shadow:0 0 0 2.5px #14202b,0 8px 16px #0a162455;opacity:0;transform:translateY(-150%);pointer-events:none;transition:opacity .2s,transform .28s cubic-bezier(.3,0,.8,.4)}
#inst svg{display:block;width:19px;height:19px;flex:none}
html:not(.ld) body:has(.look[data-on].title) #inst.can{opacity:1;transform:none;pointer-events:auto;transition:opacity .3s .45s,transform .42s .45s cubic-bezier(.2,.8,.3,1)}
body:has(.look[data-on][data-era=vintage]) #inst{color:#241a14;background:#dca545;border-color:#efe2c4;box-shadow:0 0 0 2.5px #2b1c13,0 8px 16px #1a100a55}
@media(prefers-reduced-motion:reduce){#inst{transition:opacity .2s!important;transform:none!important}}
/* tips: a puck with a few words (shell.js, TIP), small and up against the glass, clear of the ice. It drops in and falls away */
.tips{--ln:#fbfdff;--bg:#fbfdff;--tx:#14202b;--st:#2350b8;--ed:#2350b8;--ou:#fbfdff;position:absolute;left:0;right:0;top:calc(13.6% + var(--sat));z-index:4;display:flex;justify-content:center;pointer-events:none}.look[data-era=vintage] .tips{--bg:#2f5a41;--tx:#fff8e6;--st:#ffd98a;--ed:#f1e8d2;--ou:#1b3325;--ln:#17301f}
.tip{display:flex;align-items:center;max-width:calc(100% - 16px);animation:tipin .34s cubic-bezier(.25,.6,.35,1) both;will-change:transform,opacity}
.tip i{flex:none;width:52px;height:52px;border-radius:50%;background:radial-gradient(circle at 38% 30%,#3a434c,#171c22 62%);border:3.5px solid #0c1116;box-shadow:inset 0 0 0 2.5px #2b333b,0 5px 10px #0a162455;display:grid;place-items:center;z-index:1;color:#8fd0ff}.tip i.r{color:#ff8d84}.tip i.y{color:#ffc65a}.tip i.p{color:#c9b2ff}.tip i.g{color:#7fe0a8}
.look[data-era=vintage] .tip i{color:#9cc3b0}.look[data-era=vintage] .tip i.r{color:#e08a72}.look[data-era=vintage] .tip i.y{color:#e3b45c}.look[data-era=vintage] .tip i.p{color:#d9c6a5}.look[data-era=vintage] .tip i.g{color:#a9c27c}
.tip svg{width:32px;height:32px;display:block;fill:none;stroke:currentColor;stroke-width:5.5;stroke-linecap:round;stroke-linejoin:round}
.tip span{margin-left:-20px;padding:8px 15px 8px 26px;background:var(--bg);color:var(--tx);border:2px solid var(--ed);box-shadow:0 0 0 2px var(--ou),0 5px 10px #0a162440;border-radius:0 99px 99px 0;font:800 min(17px,4.3vw)/1.15 system-ui,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;white-space:nowrap}.tip b{font-weight:900;color:var(--st)}
.tip span{display:flex;align-items:center}.tip em{flex:none;display:grid;place-items:center;height:1.2em;margin-right:.46em;padding:0 .36em;border-radius:.27em;background:var(--st)}.tip em svg{width:1.42em;height:.54em;fill:var(--bg);stroke:none}.tip u{text-decoration:none;display:block;paint-order:stroke;-webkit-text-stroke:3.5px var(--ln);letter-spacing:.01em}.tip span:has(br){font-size:min(15.5px,4vw);padding-top:6px;padding-bottom:6px;border-radius:26px} /* the word TIP is drawn, not set in type: every phone's own font sits at another height, and it has to be in the very middle of its box */
.tip span{animation:tipbar .42s .17s cubic-bezier(.4,.1,.25,1) backwards}.tip em,.tip u{animation:tipword .32s .26s cubic-bezier(.25,.6,.35,1) both}.tip u{animation-delay:.32s} /* the puck drops in, the bar rolls out from behind it, then the words (unhurried: with a quick start it looked as if it did not move at all) */
.tips.out .tip{animation:tipout .34s cubic-bezier(.5,0,.9,.55) both}
@keyframes tipin{from{opacity:0;transform:translateY(-34px)}}@keyframes tipbar{from{clip-path:inset(-4px 100% -4px 0 round 0 40px 40px 0)}to{clip-path:inset(-4px -4px -4px 0 round 0 40px 40px 0)}}@keyframes tipword{from{opacity:0;transform:translateX(-18px)}}@keyframes tipout{35%{opacity:1}to{opacity:0;transform:translateY(60px) rotate(5deg)}}
@media(prefers-reduced-motion:reduce){@keyframes tipin{from{opacity:0}}@keyframes tipbar{from{opacity:0}}@keyframes tipword{from{opacity:0}}@keyframes tipout{to{opacity:0}}}
@keyframes ldin{from{transform:translateY(-70vh) rotate(-3deg);opacity:0}}@media(prefers-reduced-motion:no-preference){#ld:not(.out):not(.held) .lb{animation:ldin .5s cubic-bezier(.2,.85,.3,1) backwards}}
@media(prefers-reduced-motion:no-preference){.play #home{transition:opacity 0s .44s}.play #ui.fly:not(.again){transition:opacity .12s .46s,visibility 0s .58s}.play #ui.fly:not(.again) h1{animation:none!important}}
#ui{--gb:3vh}@media(max-height:700px){#ui{--gb:2vh}}#ui.again{padding-bottom:calc(var(--gb) + env(safe-area-inset-bottom))}
#ui #go{--ink:#14202b;--glo:#ffb02e;--rim:#f3f6f8;isolation:isolate}[data-era=vintage] #ui #go{--ink:#241a14;--glo:#dca545;--rim:#efe2c4}
/* The button's pulse, made only of things a phone moves without redrawing anything: the button swells (`scale`, a property of its own, so the entrances and exits
   that use `transform` simply go on top of it), and the ring that spreads from it and fades is a piece of its own (:before) that is stretched and faded.
   For the ring to lie under the button, the button's face (fill, pale rim, dark ring, shadow) is drawn by a second piece (:after) over it; both lie under the words.
   The ring starts exactly under the dark ring (3 px out) and ends 17 px out: 14 px more each way on a piece 346 x 80.8 px, hence the two numbers (a button a little
   wider or narrower is out by under 1 px, where the ring has all but faded). Its corner is drawn 44.8 px wide so that, stretched, it is round where it shows most.
   From 75% it shrinks back unseen and is in place again, hidden, when the next pulse starts: no frame in between shows it.
   While a look is being built ([data-hold]) the button is the 'Flooding the ice' label, drawn as before: no pulse, and its two pieces are the label and the shine. */
@keyframes beat{0%{scale:1}40%{scale:1.045}100%{scale:1}}
@keyframes ring{0%{transform:scale(1,1);opacity:1}75%{transform:scale(1.082,1.3465);opacity:0}99%{transform:scale(1,1);opacity:0}100%{transform:scale(1,1);opacity:1}}
@keyframes ringS{0%{transform:scale(1,1);opacity:1}75%{transform:scale(1.15,1.583);opacity:0}99%{transform:scale(1,1);opacity:0}100%{transform:scale(1,1);opacity:1}}
.look:not([data-hold]) #ui #go{position:relative;background:none;border-color:#0000;box-shadow:none}
.look:not([data-hold]) #ui #go:before,.look:not([data-hold]) #ui #go:after{content:"";position:absolute;z-index:-1;pointer-events:none}
.look:not([data-hold]) #ui #go:after{inset:-3px;border-radius:999px;background:var(--glo);border:3px solid var(--rim);box-shadow:0 0 0 3px var(--ink),0 8px 16px #0a162466}
.look:not([data-hold]) #ui #go:before{inset:-6px;border-radius:44.8px/50%;background:var(--glo)}
@media(prefers-reduced-motion:no-preference){.look:not([data-hold]) #ui #go:before{animation:ring 1.9s cubic-bezier(.4,0,.3,1) infinite}.look.play:not([data-hold]) #ui #go:before{animation-play-state:paused}}
@media(max-height:480px){.look:not([data-hold]) #ui:not(.again) #go:before{border-radius:28.2px/50%}}@media(prefers-reduced-motion:no-preference) and (max-height:480px){.look:not([data-hold]) #ui:not(.again) #go:before{animation-name:ringS}}
#ui #go{animation-duration:1.9s;animation-timing-function:cubic-bezier(.4,0,.3,1)}
/* ---- entrances ----
   The opening screen, once, when the page opens (the look that opened it carries data-in until the screen has been left, see shell.js): the two switches, the board and the button
   come up one after another. Only transform and opacity, so they run while the rink is still being built. If the game is started mid-way, the leaving animations (lift, sink, press)
   take over from wherever a piece has got to: the entrance stays in the list under them. Every keyframe names every property, with the same transform functions, and none is left
   implied: the plainest case for a browser to run off the main thread. The button only fades (its pulse owns transform, and it starts out as the 'Flooding the ice' label).
   Between shots (#ui.again gets `in` for half a second each time that screen comes up): switches and button slide up a little as the screen fades in;
   there the button's slide is `translate`, which its pulse does not touch (a browser without it just fades). */
/* The pieces that will leave when the game is started (title, switches, board, button), and the switches of the between-shots screen, are kept ready as layers of their own
   while their screen is up: the moment of the tap then only has to move them. Otherwise a phone first has to paint each of them afresh (shadows and dimmed pictures included)
   on the very frame the camera starts to move. */
.title #ui:not(.again) h1,.title #ui:not(.again) #picks,.title #ui:not(.again) #moves,.title #ui:not(.again) #go,.wait #ui.again #picks,.wait #ui.again #go{will-change:transform,opacity}
@keyframes pin{from{transform:translateY(20px) scale(.965);opacity:0}to{transform:translateY(0) scale(1);opacity:1}}@keyframes gfa{from{opacity:0}to{opacity:1}}@keyframes gsl{from{translate:0 22px}to{translate:0 0}}@keyframes win{from{transform:translateY(16px);opacity:0}to{transform:translateY(0);opacity:1}}
@media(prefers-reduced-motion:no-preference){
[data-in] #ui:not(.again):not(.back) .tog{animation:pin .46s calc(var(--td,0s) + .13s) cubic-bezier(.2,.8,.3,1) backwards}[data-in] #ui:not(.again):not(.back) #hand{animation-delay:calc(var(--td,0s) + .13s)}
[data-in].title #ui:not(.back) #moves{animation:pin .46s calc(var(--td,0s) + .28s) cubic-bezier(.2,.8,.3,1) backwards}[data-in].play #ui:not(.again) #moves{animation:pin .46s calc(var(--td,0s) + .8s) cubic-bezier(.2,.8,.3,1) backwards,sinki .38s .03s cubic-bezier(.45,0,.9,.55) both}
[data-in].title:not([data-hold]) #ui:not(.back) #go{animation:beat 1.9s cubic-bezier(.4,0,.3,1) infinite,gfa .4s calc(var(--td,0s) + .45s) ease-out backwards}
[data-in][data-hold].title #ui:not(.back) #go{animation:gfa .4s calc(var(--td,0s) + .45s) ease-out backwards}
.play #ui:not(.again) #go{animation:beat 1.9s cubic-bezier(.4,0,.3,1) infinite paused,press .42s cubic-bezier(.35,0,.7,.6) both;animation-composition:replace}.title #ui.back #go{animation:beat 1.9s cubic-bezier(.4,0,.3,1) infinite,sink_ .32s .06s cubic-bezier(.15,.6,.4,1) both;animation-composition:replace}
[data-in].play #ui:not(.again) #go{animation:beat 1.9s cubic-bezier(.4,0,.3,1) infinite paused,gfa .4s calc(var(--td,0s) + .45s) ease-out backwards,pressi .42s cubic-bezier(.35,0,.7,.6) both;animation-composition:replace}
#ui.again.in #picks{animation:win .32s cubic-bezier(.2,.8,.3,1) backwards}#ui.again.in #go{animation:beat 1.9s cubic-bezier(.4,0,.3,1) infinite,gfa .26s .05s ease-out backwards,gsl .36s .05s cubic-bezier(.2,.8,.3,1) backwards}
/* ---- the title's own entrance: test links #title-a to #title-d (shell.js puts t-a ... t-d on the page; without one the title stands still) ----
   a  the word comes in off the left wing, fakes right, cuts back and settles; the puck slides in along the line after it
   b  the word writes itself: a hidden pen (tips/penmake.py) shows the lettering stroke by stroke through a mask, then the line under it, pushing the puck home
   c  the word drops in hanging from above and swings to rest
   d  the word rises quietly; the puck comes down the line with a couple of dekes, and every so often does it again (the only one that keeps moving)
   The parts that move inside the picture (pen, puck) wait for `lv`: the rink is live then and the page is free to draw.
   None of them holds on after its end (every last keyframe is the resting state): a finished animation left in force keeps its piece on a layer of its own, and the picture is then not quite the still one. */
.t-a{--td:.45s}.t-b{--td:.1s}.t-c{--td:.62s}.t-d{--td:.22s}
.t-a [data-in] #ui:not(.again):not(.back) .logo{animation:dka 1.15s .08s backwards}
.t-c [data-in] #ui:not(.again):not(.back) .logo{transform-origin:50% -110%;animation:swc 1.5s .08s backwards}
.t-d [data-in] #ui:not(.again):not(.back) .logo{animation:rsd .55s .06s cubic-bezier(.2,.8,.3,1) backwards}
.t-b:not(.lv) [data-in] #ui .wr,.t-b:not(.lv) [data-in] #ui .pk,.t-d:not(.lv) [data-in] #ui .pk{visibility:hidden}
.pn{stroke-dashoffset:var(--l)}.t-b.lv .pn{animation:pn var(--d) var(--t) linear both}
.t-b.lv [data-in] #ui .pk{animation:ppk PKDs PKTs linear backwards}
.t-a [data-in] #ui:not(.again):not(.back) .pko{transform-origin:7% 91%;animation:pk2 1.05s .95s backwards}
/* the puck is dropped in from above, lit up as it falls, and bounces twice; a ring of light goes out from where it first lands (the owner: the bounce, but more obvious, with a flash) */
#ui h1:after{content:"";position:absolute;left:7%;top:91%;width:16%;aspect-ratio:2.3;translate:-50% -50%;border:3px solid #fff;border-radius:50%;opacity:0;pointer-events:none;box-shadow:0 0 14px #fff8,inset 0 0 10px #fff6}
.t-a [data-in] #ui:not(.again):not(.back) h1:after{animation:pkr .55s 1.41s ease-out backwards}
.t-a.pk-1 [data-in] #ui:not(.again):not(.back) .pko{animation:pko .95s 1.02s backwards}.t-a.pk-1 [data-in] #ui:not(.again):not(.back) h1:after{animation:none}
/* other ways for the puck to arrive, being tried: #puck-1 the old slide along the line, #puck-3 fired in from the left, #puck-4 flipped in like a coin (shell.js puts pk-2 ... on the page) */
.t-a.pk-3 [data-in] #ui:not(.again):not(.back) .pko{animation:pk3 .62s 1.05s backwards}
.t-a.pk-4 [data-in] #ui:not(.again):not(.back) .pko{transform-origin:7% 91%;animation:pk4 .8s 1s backwards}
.t-d.lv #ui .pk{animation:pki 9s 5s ease-in-out infinite}.t-d.lv [data-in] #ui .pk{animation:pkd 1.5s .15s backwards,pki 9s 5s ease-in-out infinite}.play #ui .logo .pk{animation-play-state:paused}
}
/* The exits (lift, sink, press) and the way home (lift_, sink_) with both ends written out, as the entrances are: the game's own sheet leaves the resting end implied and adds
   the button's exit on top of its pulse, both of which can keep a phone from moving the piece without redrawing it. The pulse no longer uses `transform`, so nothing is added.
   Started in the middle of the opening entrance, the board and the button leave from wherever they have got to: those two keep an implied start (sinki, pressi). */
@keyframes lift{from{transform:translateY(0) scale(1);opacity:1}to{transform:translateY(-30vh) scale(.92);opacity:0}}@keyframes sink{from{transform:translateY(0) scale(1);opacity:1}to{transform:translateY(9vh) scale(.94);opacity:0}}
@keyframes press{0%{transform:translateY(0) scale(1);opacity:1}26%{transform:translateY(0) scale(.9);opacity:1}to{transform:translateY(14vh) scale(.9);opacity:0}}
@keyframes lift_{from{transform:translateY(-30vh) scale(.92);opacity:0}to{transform:translateY(0) scale(1);opacity:1}}@keyframes sink_{from{transform:translateY(9vh) scale(.94);opacity:0}to{transform:translateY(0) scale(1);opacity:1}}
@keyframes sinki{to{transform:translateY(9vh) scale(.94);opacity:0}}@keyframes pressi{26%{transform:scale(.9);opacity:1}to{transform:translateY(14vh) scale(.9);opacity:0}}
@keyframes pn{to{stroke-dashoffset:0}}PPK
@keyframes dka{0%{transform:translateX(-62%) skewX(-16deg);opacity:0;animation-timing-function:cubic-bezier(.2,.6,.35,1)}44%{transform:translateX(7%) skewX(12deg);opacity:1;animation-timing-function:cubic-bezier(.4,0,.3,1)}70%{transform:translateX(-4.2%) skewX(-6.5deg);opacity:1;animation-timing-function:cubic-bezier(.4,0,.4,1)}88%{transform:translateX(1.1%) skewX(1.6deg);opacity:1;animation-timing-function:ease-in-out}100%{transform:translateX(0) skewX(0deg);opacity:1}}
@keyframes pko{0%{transform:translate(91.7%,-24.1%);opacity:0;animation-timing-function:cubic-bezier(.15,.6,.3,1)}12%{transform:translate(69.8%,-18.3%);opacity:1;animation-timing-function:cubic-bezier(.2,.5,.3,1)}62%{transform:translate(-1.05%,.21%);opacity:1;animation-timing-function:ease-in-out}82%{transform:translate(1.83%,-.49%);opacity:1;animation-timing-function:ease-in-out}100%{transform:translate(0%,0%);opacity:1}}
@keyframes pk2{0%{transform:translate(0,-190%) scale(1.7);opacity:0;filter:brightness(3.2) drop-shadow(0 0 16px #fff);animation-timing-function:cubic-bezier(.5,0,.9,.6)}6%{opacity:1}42%{transform:translate(0,0) scale(1.12,.86);opacity:1;filter:brightness(2.6) drop-shadow(0 0 22px #fff);animation-timing-function:cubic-bezier(.2,.6,.5,1)}58%{transform:translate(.5%,-46%) scale(1);filter:brightness(1.7) drop-shadow(0 0 10px #fff);animation-timing-function:cubic-bezier(.5,0,.8,.5)}74%{transform:translate(.7%,0) scale(1.06,.92);filter:brightness(1.5) drop-shadow(0 0 8px #fff);animation-timing-function:cubic-bezier(.2,.6,.5,1)}84%{transform:translate(.4%,-13%) scale(1);animation-timing-function:cubic-bezier(.5,0,.8,.5)}93%{transform:translate(0,0);filter:brightness(1.15) drop-shadow(0 0 3px #fff)}100%{transform:translate(0,0);opacity:1;filter:brightness(1) drop-shadow(0 0 0 #fff0)}}
@keyframes pkr{0%{transform:scale(.35);opacity:0}6%{transform:scale(.45);opacity:.95}100%{transform:scale(2.4);opacity:0}}
@keyframes pk3{0%{transform:translate(-40%,2.4%) skewX(-24deg);opacity:0;animation-timing-function:cubic-bezier(.1,.7,.2,1)}10%{opacity:1}46%{transform:translate(3.2%,-.4%) skewX(-6deg);opacity:1;animation-timing-function:ease-in-out}72%{transform:translate(-1.1%,.1%) skewX(2deg);animation-timing-function:ease-in-out}100%{transform:translate(0,0) skewX(0);opacity:1}}
@keyframes pk4{0%{transform:translate(0,-60%) scale(.2,.2) rotate(-40deg);opacity:0;animation-timing-function:cubic-bezier(.3,.5,.5,1)}10%{opacity:1}22%{transform:translate(0,-48%) scale(1.1,.2) rotate(-24deg)}36%{transform:translate(0,-30%) scale(1.15,1.6) rotate(-10deg)}50%{transform:translate(0,-12%) scale(1.1,.25) rotate(-2deg)}64%{transform:translate(0,0) scale(1.08,1.25) rotate(3deg);animation-timing-function:ease-out}82%{transform:translate(0,0) scale(.97,.9) rotate(-1deg)}100%{transform:none;opacity:1}}
@keyframes pka{0%{transform:translate(3500px,-90px);opacity:0;animation-timing-function:cubic-bezier(.15,.6,.3,1)}12%{opacity:1}62%{transform:translate(-40px,0);animation-timing-function:ease-in-out}82%{transform:translate(70px,-2px);animation-timing-function:ease-in-out}100%{transform:none}}
@keyframes swc{0%{transform:translateY(-70%) rotate(-10deg);opacity:0;animation-timing-function:cubic-bezier(.3,.6,.4,1)}24%{transform:translateY(0) rotate(4.4deg);opacity:1;animation-timing-function:ease-in-out}46%{transform:translateY(0) rotate(-2.6deg);opacity:1;animation-timing-function:ease-in-out}66%{transform:translateY(0) rotate(1.5deg);opacity:1;animation-timing-function:ease-in-out}84%{transform:translateY(0) rotate(-.6deg);opacity:1;animation-timing-function:ease-in-out}100%{transform:translateY(0) rotate(0deg);opacity:1}}
@keyframes rsd{from{transform:translateY(14px);opacity:0}to{transform:translateY(0);opacity:1}}
@keyframes pkd{0%{transform:translate(3100px,-80px);opacity:0;animation-timing-function:cubic-bezier(.3,.5,.4,1)}8%{opacity:1}34%{transform:translate(1500px,-38px);animation-timing-function:ease-in-out}48%{transform:translate(1820px,-46px);animation-timing-function:ease-in-out}64%{transform:translate(620px,-15px);animation-timing-function:ease-in-out}76%{transform:translate(860px,-21px);animation-timing-function:cubic-bezier(.4,0,.3,1)}100%{transform:none}}
@keyframes pki{0%,74%,100%{transform:none}81%{transform:translate(520px,-13px)}86%{transform:translate(330px,-8px)}92%{transform:translate(640px,-16px)}}
@media(prefers-reduced-motion:reduce){#moves *{animation:none!important}}'''.replace('PPK',PEN['pk']).replace('PKD',str(PEN['d'])).replace('PKT',str(PEN['t0']))
