exec(open('base.py').read())
from PIL import Image,ImageDraw,ImageFont
N=2480;K=N/1240;px=lambda p:[((x+14+620)*K,(620-(z-9))*K) for x,z in np.atleast_2d(p)]
COL=['#79c7c0','#e3b75c','#e79bb0','#f3e3c8','#b9d7e8','#ffffff','#e8705e','#7f8ee6']
SIZE={int(l.split()[1]):json.loads(l[l.index('['):]) for l in open('audit.txt')}
base=Image.open('island_top.jpg').convert('RGB').resize((N,N));base=Image.blend(base,Image.new('RGB',base.size,(30,24,50)),.30)
F=lambda s:ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',s)
def bx(D,x,z,a,b,t,f,o='#24123a',w=2):
    u=np.array([math.cos(t),math.sin(t)]);v=np.array([-u[1],u[0]]);c=np.array([x,z]);D.polygon(px([c+u*i*a/2+v*j*b/2 for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]),fill=f,outline=o,width=w)
def old(num=False):
    I=base.copy();D=ImageDraw.Draw(I,'RGBA')
    for t in NET:D.line(px(t['p']),fill=(255,235,200,90),width=3)
    for s in P['streets']:D.line(px(s['p']),fill='#e6c58e',width=int(s['w']*K))
    for o in P['shared']:bx(D,*o[:5],'#8d7068')
    for L in P['lots']:
        for o in L['out']:bx(D,*o[:5],'#8d7068')
        w,d,_=SIZE[L['n']];bx(D,L['x'],L['z'],w,d,L['face']+math.pi/2,COL[L['q']])
    return I
KEEP=set(map(int,open('../roofs/keep.txt').read().split()))
import os
for n in KEEP:
    if os.path.exists(f'../roofs/final/{n}.json'):SIZE[n]=json.load(open(f'../roofs/final/{n}.json'))['dim']
T=json.load(open('town.json'))
def new(num=False):
    I=base.copy();D=ImageDraw.Draw(I,'RGBA')
    for t in NET:D.line(px(t['p']),fill=(255,235,200,150),width=4)
    for k in ('rope','pile','knot','spin','main'):D.line(px(T['lanes'][k]['p']),fill='#f2d9a6' if k=='main' else '#d9b98a',width=int(T['lanes'][k]['w']*K),joint='curve')
    for x,z,r in T['sq']:
        a,b=px([x,z])[0];r*=K;D.ellipse((a-r,b-r,a+r,b+r),fill='#f2d9a6')
    for s in T['sheds']:bx(D,*s[:5],'#8d7068')
    for m in T['put']:
        w,d,_=SIZE[m['n']];bx(D,m['x'],m['z'],w,d,m['face']+math.pi/2,COL[m['q']])
        if num:
            a,b=px([m['x'],m['z']])[0]
    return I
crop=lambda I,x0,z0,x1,z1:I.crop((*map(int,px([x0,z1])[0]),*map(int,px([x1,z0])[0])))
a=crop(old(),-260,-560,600,180);b=crop(new(),-260,-560,600,180);a.resize((1290,1110)).save('old_map.png');b.resize((1290,1110)).save('new_map.png')
def lab(I,box,items,s=3):
    c=crop(I,*box);c=c.resize((c.width*s,c.height*s),Image.LANCZOS);D=ImageDraw.Draw(c);f=F(34)
    for t,x,z in items:
        p=((x-box[0])*K*s,(box[3]-z)*K*s);D.text(p,t,font=f,fill='white',anchor='mm',stroke_width=5,stroke_fill='#24123a')
    return c
c=lab(new(),(-20,-420,360,90),[('Fog column',50,78),('Bundle Hall',52,52),('Market square',122,-212),('Spindle Towers',318,-403),('Main street',214,-296)],3);c=c.resize((1140,int(1140*c.height/c.width)));c.save('town_map.png');print(c.size)
