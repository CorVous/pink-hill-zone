# the plan, drawn over the real top-down render
import json, numpy as np, math
from PIL import Image, ImageDraw, ImageFont
P=json.load(open('plan.json')); N=2048; K=N/1240; SS=2
def px(p): p=np.atleast_2d(p); return [((x+14+620)*K*SS,(620-(z-9))*K*SS) for x,z in p]
COL=['#79c7c0','#e3b75c','#e79bb0','#f3e3c8','#b9d7e8','#f0ede6','#d9604f','#5766b8']
SIZE={int(l.split()[1]):json.loads(l[l.index('['):]) for l in open('m3d/audit.txt')}
B=Image.open('island_top.jpg').convert('RGB').resize((N*SS,N*SS))
m=Image.new('L',B.size,0); ImageDraw.Draw(m).polygon(px(P['poly']),fill=255)
dim=Image.blend(B,Image.new('RGB',B.size,(24,24,62)),.22); tint=Image.blend(B,Image.new('RGB',B.size,(200,140,150)),.18)
I=Image.composite(tint,dim,m); D=ImageDraw.Draw(I,'RGBA')
for w,c in ((0,(60,30,60,170)),(1,None)):
    for s in P['streets']:
        W=s['w']*K*SS
        D.line(px(s['p']),fill=c or ('#e6c58e' if s['kind']=='warp' else '#c9a179'),width=int(W if w else W+6),joint='curve')
def box(x,z,a,b,t,f):
    u=np.array([math.cos(t),math.sin(t)]);v=np.array([-u[1],u[0]]);o=np.array([x,z])
    q=[o+u*i*a/2+v*j*b/2 for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
    D.polygon(px([p+np.array([1.3,-.9]) for p in q]),fill=(25,15,45,120));D.polygon(px(q),fill=f,outline='#3a2148',width=3);D.line(px([o-u*a/2,o+u*a/2]),fill='#6d4860',width=3)
for o in P['shared']: box(*o[:5],'#a9826f')
for L in P['lots']:
    c=COL[L['q']]
    for o in L['out']: box(o[0],o[1],o[2],o[3],o[4],'#b98f78')
    w,d,_=SIZE[L['n']];box(L['x'],L['z'],max(w,8),max(d,7),L['face']+math.pi/2,c)
f=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',13*SS);F=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',23*SS)
for L in P['lots']:
    x,y=px([L['x'],L['z']])[0];D.text((x,y),str(L['n']),font=f,fill='#24123a',anchor='mm')
for c in P['civic']:
    x,y=px([c['x'],c['z']])[0];r=22*SS;D.ellipse((x-r,y-r,x+r,y+r),fill='#24123a',outline=COL[c['q']],width=10);D.text((x,y),'ABCDEFGH'[c['q']],font=F,fill='white',anchor='mm')
D.line(px(P['poly']+P['poly'][:1]),fill='#fff3d8',width=5,joint='curve')
I.resize((N,N),Image.LANCZOS).save('map.jpg',quality=90)
