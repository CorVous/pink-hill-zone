import random,math,sys
from homes import load
from art import *
import render
Q,H=load();CW,CH=520,370
def backdrop(h,x,y,rng):
    o=R(x,y,CW,CH,'url(#sky)');o+=D(f'M{x} {y+255} C{x+120} {y+205} {x+210} {y+262} {x+300} {y+240} S{x+470} {y+255} {x+520} {y+255} V{y+CH} H{x}Z','#c6849f')
    for i in range(9):
        xx=x+rng.uniform(5,CW-5)
        o+=G(firtree(0,0,rng.uniform(30,62),'#93a98f','#83997f') if h['q'] in (0,1,7) or i%3 else parasol(0,0,44,'#e8a8bc','#bd7d9c',rng),xx,y+256,1,'opacity=".6"')
    o+=D(f'M{x} {y+292} Q{x+130} {y+276} {x+260} {y+292} T{x+520} {y+292} V{y+CH} H{x}Z','#a9517f')
    for j in range(5):o+=D(f'M{x} {y+308+j*14} q90 {rng.uniform(-14,14)} 190 -2 t180 2 t150 0',st=('#c86a96','#7b4185','#d77aa5')[j%3],w=4,extra='opacity=".6"')
    for j in range(5):o+=tuft(x+rng.uniform(8,CW-8),y+rng.uniform(330,CH-4),13,rng)
    return o
DEFS='<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4aa5ae"/><stop offset=".55" stop-color="#9fd2cb"/><stop offset=".78" stop-color="#f7e6d0"/></linearGradient></defs>'
for q in [int(a) for a in sys.argv[1:]] or range(8):
    o=DEFS
    for i,h in enumerate([h for h in H if h['q']==q]):
        x,y=i%4*CW,i//4*CH;rng=random.Random(h['n']);b,g=compound(h)
        o+=f'<svg x="{x}" y="{y}" width="{CW}" height="{CH}" overflow="hidden">'+backdrop(h,0,0,rng)+G(b,CW/2,312,min(1.1,290/(-g['top']+14)))+E(27,27,19,19,'#22173d')+f'<text x="27" y="34" text-anchor="middle" font-family="Segoe UI" font-weight="700" font-size="19" fill="#f7e6d0">{h["n"]}</text></svg>'
    render.png(o,f'q{q}',4*CW,3*CH);print('q',q,flush=True)
