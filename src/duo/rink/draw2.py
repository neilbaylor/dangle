# our half of the rink filling the screen, boards at the edges, the red line near the foot. Lengthwise everything sits where it does on a real rink between the end boards and the red line
# (goal line 11 of 100 feet, dots 31, blue line 75, neutral dots 80), whatever the screen's height; across, and in size, it goes by the width (85 feet between the boards)
W,B,R='#ffffff','#6fb4ff','#ff8d84'
T,C=1.9,94.8 # end boards and red line, % down
L,WD=3.6,92.8 # left board and width between the boards, % across
y=lambda ft:round(T+(C-T)*ft/100,2)
x=lambda ft:round(50+WD*ft/85,2)
pc=lambda ft:round(WD*ft/85,2)
def at(cx,cy,ft,inner): # a piece drawn in feet about its own middle, `ft` feet wide
  return f'<svg x="{round(cx-pc(ft)/2,2)}%" y="{cy}%" width="{pc(ft)}%" height="1" viewBox="{-ft/2} {-ft/2} {ft} {ft}" preserveAspectRatio="xMidYMid slice" overflow="visible" style="display:block">{inner}</svg>'
def rink2(r=15):
  k=r/15;f=lambda v:round(v*k,2)
  spot=f'<g stroke="{R}" stroke-width=".6"><circle r="{r}"/><circle r="1.1" fill="{R}" stroke="none"/><path stroke-width=".5" d="M-2 {f(-4.75)}V-1.6H-5.5M2 {f(-4.75)}V-1.6H5.5M-2 {f(4.75)}V1.6H-5.5M2 {f(4.75)}V1.6H5.5M{-r} -2.4h-2M{-r} 2.4h-2M{r} -2.4h2M{r} 2.4h2"/></g>'
  net=f'<g stroke="{R}"><path d="M-8.4 0A8.4 8.4 0 0 0 8.4 0Z" fill="{B}" fill-opacity=".22" stroke-width=".55"/><path d="M-5.6 -4.6H5.6M-5.6 -2.3H5.6M-2.8 -6.9V0M0 -6.9V0M2.8 -6.9V0" stroke="{W}" stroke-opacity=".5" stroke-width=".28"/><path d="M-5.6 0V-5.2Q-5.6 -6.9 -3.9 -6.9H3.9Q5.6 -6.9 5.6 -5.2V0" stroke-width="1"/></g>' # (the net and crease a little bigger than life, so they read as a net)
  dot=f'<circle r="1.1" fill="{R}"/>'
  line=lambda ft,c,w,o=1:f'<line x1="{L}%" x2="{L+WD}%" y1="{y(ft)}%" y2="{y(ft)}%" stroke="{c}" stroke-width="{w}"/>'
  return f'<svg class="rk" aria-hidden="true" fill="none" stroke-linejoin="round"><g opacity=".42"><line x1="{L+1.4}%" x2="{L+WD-1.4}%" y1="{y(11)}%" y2="{y(11)}%" stroke="{R}" stroke-width="2.5"/>'+at(50,y(11),12,net)+''.join(at(x(s),y(31),34,spot) for s in(-22,22))+''.join(at(x(s),y(80),4,dot) for s in(-22,22))+line(75,B,8)+line(100,R,8)+at(50,C,34,f'<circle r="15" stroke="{B}" stroke-width=".6"/><circle r="1.2" fill="{B}"/>')+f'<rect x="{L}%" y="{T}%" width="{WD}%" height="130%" rx="{pc(24)}%" stroke="{W}" stroke-opacity=".5" stroke-width="4"/></g></svg>'
