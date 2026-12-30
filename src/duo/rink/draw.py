# a real rink, seen from above, in feet, centre ice at 0,0 (NHL: 200 x 85, corners 28, goal lines 11 from the ends, blue lines 25 from centre, circles of 15, dots 22 out and 20 from the goal line, neutral ones 5 inside the blue lines)
W,B,R='#ffffff','#6fb4ff','#ff8d84'
def end(s):
  f=lambda y:round(s*y,2);o=''
  o+=f'<path d="M-39.9 {f(89)}H39.9" stroke="{R}" stroke-width=".55"/>'
  o+=f'<path d="M-4 {f(89)}V{f(84.5)}A6 6 0 0 {0 if s<0 else 1} 4 {f(84.5)}V{f(89)}Z" fill="{B}" fill-opacity=".22" stroke="{R}" stroke-width=".5"/>'.replace(' 0 0 0 4',' 0 0 1 4') if s>0 else f'<path d="M-4 {f(89)}V{f(84.5)}A6 6 0 0 0 4 {f(84.5)}V{f(89)}Z" fill="{B}" fill-opacity=".22" stroke="{R}" stroke-width=".5"/>'
  o+=f'<path d="M-3 {f(89)}V{f(91.2)}Q-3 {f(92.4)} -1.8 {f(92.4)}H1.8Q3 {f(92.4)} 3 {f(91.2)}V{f(89)}" stroke="{R}" stroke-width=".9"/>'
  o+=f'<path d="M-11 {f(89)}L-14 {f(100)}M11 {f(89)}L14 {f(100)}" stroke="{R}" stroke-width=".4"/>'
  for x in(-22,22):
    y=f(69);o+=f'<circle cx="{x}" cy="{y}" r="15"/><circle cx="{x}" cy="{y}" r="1.1" fill="{R}" stroke="none"/>'
    o+=f'<path d="M{x-2} {y-4.75}V{y-1.6}H{x-5.5}M{x+2} {y-4.75}V{y-1.6}H{x+5.5}M{x-2} {y+4.75}V{y+1.6}H{x-5.5}M{x+2} {y+4.75}V{y+1.6}H{x+5.5}M{x-15} {y-2.9}h-2M{x-15} {y+2.9}h-2M{x+15} {y-2.9}h2M{x+15} {y+2.9}h2" stroke-width=".5"/>'
    o+=f'<circle cx="{x}" cy="{f(20)}" r="1.1" fill="{R}" stroke="none"/>'
  o+=f'<path d="M-42.5 {f(25)}H42.5" stroke="{B}" stroke-width="1.6"/>';return o
def rink(cls,box,par='xMidYMid meet',turn=0):
  t=' transform="rotate(90)"' if turn else ''
  return f'<svg class="rk {cls}" preserveAspectRatio="{par}" aria-hidden="true" viewBox="{box}" fill="none" stroke-linecap="butt" stroke-linejoin="round"><g{t} stroke="{R}" stroke-width=".6" opacity=".42">{end(-1)}{end(1)}<path d="M-42.5 0H42.5" stroke="{R}" stroke-width="1.6"/><circle r="15" stroke="{B}"/><circle r="1.1" fill="{B}" stroke="none"/><rect x="-42.5" y="-100" width="85" height="200" rx="28" stroke="{W}" stroke-opacity=".5" stroke-width="1"/></g></svg>'
