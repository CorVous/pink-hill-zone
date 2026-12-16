# Throwaway: town plan board and the eight quarter boards for the houses that stay.
import os,sys,json,re,subprocess
HERE=os.path.dirname(os.path.abspath(__file__));P2=os.path.join(HERE,'..','plan2')
from html import escape as e
from PIL import Image,ImageDraw,ImageFont
sys.path.insert(0,os.path.join(HERE,'..','city_old'));import render,board
OUT={4,9,32,40,44,58,63,69,80,91,94,95};J=json.load(open(HERE+'/homes.json'));H=J['H'];ED=json.load(open(HERE+'/edits.json',encoding='utf8'))
for h in H:h.update({k:v for k,v in ED.get(str(h['n']),{}).items() if k in h})
os.chdir(P2);g={};exec(compile(open('draw84.py').read().split("a=crop(old()")[0],'draw','exec'),g);T=g['T'];px=g['px'];I=g['new']();W=HERE+'/boards/';OUTD=HERE+'/pub/City/';os.makedirs(OUTD,exist_ok=True)
COL=g['COL'];COL[5]='#f0ede6';MAT=['Root, wicker and folded rug','Cord bundle, reed and folded rug','Lifted rug, root and pink pile','Living mast, split stem, cord net and folded rug','Bent bristlecone, stained board and folded rug','Wound cord, whorl wood and folded rug','Loom post, warp cord and folded rug','Stilt bark, woven nest and folded rug']
WHERE=['Along the top of the main street, below the fog column','On the rope lane from the Bundle Hall down to the market','On the lane west of the market square','Round the market square and the lane east of it','On the trail by the Hoop Loom in the south-west','Round the square by the Spindle Towers','Along the south-east trail and the rim','By the Pier Loom and along the east rim']
def numbered(x0,z0,x1,z1,w,qs=None,fs=20):
    c=I.crop((*map(int,px([x0,z1])[0]),*map(int,px([x1,z0])[0])));s=w/c.width;c=c.resize((w,round(c.height*s)),Image.LANCZOS);D=ImageDraw.Draw(c);f=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',fs);k=w/(x1-x0)
    from math import cos,sin
    done=[]
    for m in T['put']:
        if qs is None or m['q'] in qs:
            b=g['SIZE'][m['n']][1]/2*k+fs*1.1;best=None
            side=g['SIZE'][m['n']][0]/2*k+fs;a=m['face'];C_=[(-cos(a)*(b+d),sin(a)*(b+d)) for d in (0,8)]+[(sg*-sin(a)*side,-sg*cos(a)*side) for sg in (1,-1)]+[(-cos(a)*(b+d),sin(a)*(b+d)) for d in (16,26)]
            for p_ in C_:
                X,Y=(m['x']-x0)*k+p_[0],(z1-m['z'])*k+p_[1]
                if all(abs(X-p)>fs*1.5 or abs(Y-q)>fs*1.15 for p,q in done):break
            best=(0,X,Y)
            done.append(best[1:]);D.text(best[1:],str(m['n']),font=f,fill=COL[m['q']],anchor='mm',stroke_width=4,stroke_fill='#24123a')
    return c
def shot(name,w,h,body):
    f=W+name;open(f+'.html','w',encoding='utf8').write(f'<!doctype html><meta charset="utf-8"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Young+Serif&family=Figtree:wght@400;500;700&display=swap"><style>*{{box-sizing:border-box}}body{{margin:0;width:{w}px;height:{h}px;overflow:hidden;background:#22173d;color:#f7e6d0;font:20px/1.4 Figtree}}h1,h2{{font-family:"Young Serif";font-weight:400;margin:0;line-height:1.05}}h1{{font-size:72px}}p{{margin:0}}img{{display:block}}</style>{body}')
    if os.path.exists(f+'.png'):os.remove(f+'.png')
    subprocess.run([render.EDGE,'--headless=new','--disable-gpu','--hide-scrollbars','--no-first-run','--force-device-scale-factor=1','--virtual-time-budget=6000',f'--user-data-dir={W}prof00',f'--window-size={w},{h}',f'--screenshot={f}.png','file:///'+(f+'.html').replace('\\','/')],capture_output=True,timeout=120)
    im=Image.open(f+'.png').convert('RGB')
    if 'quarter' in name:
        from PIL import ImageChops
        bb=ImageChops.difference(im,Image.new('RGB',im.size,im.getpixel((3,im.height-3)))).getbbox();im=im.crop((0,0,im.width,min(im.height,bb[3]+50)))
    im.save(OUTD+name+'.jpg',quality=88);print(name,flush=True)
numbered(-260,-560,600,180,1650,fs=15).save(W+'img/plan.jpg',quality=90)
K=[h for h in H if h['n'] not in OUT];cnt=lambda q:sum(h['q']==q for h in K)
rows=''.join(f'<div style="display:flex;gap:14px"><i style="flex:none;width:34px;height:34px;border-radius:17px;background:{COL[q["q"]]}"></i><div><h2 style="font-size:25px">{"ABCDEFGH"[q["q"]]}. {e(q["name"])}</h2><p style="font-size:18px;color:#d9c8d8">{cnt(q["q"])} houses. {WHERE[q["q"]]}</p></div></div>' for q in J['Q'])
shot('01_plan',2260,1500,f'<div style="display:flex;gap:44px;padding:40px"><img src="img/plan.jpg" width="1650" height="1420"><div style="display:flex;flex-direction:column;gap:22px"><h1>Thrum</h1><p style="font-size:21px">One town along a flat valley, from the fog column down to the Spindle Towers, with a market square halfway. Three outposts stand where their work is, on the trails the island already has.</p><p style="font-size:21px;color:#e3b75c">84 households, 449 people, {len(T["sheds"])} sheds and {round(sum(sum(((a[0]-b[0])**2+(a[1]-b[1])**2)**.5 for a,b in zip(T["lanes"][k]["p"],T["lanes"][k]["p"][1:])) for k in ("main","rope","pile","knot","spin"))/100)/10} km of new lanes</p>{rows}</div></div>')
ns='abcdefgh'
for q in J['Q']:
    k=q['q'];hs=[h for h in K if h['q']==k];pts=[m for m in T['put'] if m['q']==k];xs=[m['x'] for m in pts];zs=[m['z'] for m in pts];cx,cz=(min(xs)+max(xs))/2,(min(zs)+max(zs))/2;u=max(max(xs)-min(xs)+50,(max(zs)-min(zs)+50)*1.5,110)
    numbered(cx-u/2,cz-u/3,cx+u/2,cz+u/3,690,[k],20).save(f'{W}img/q{k}.jpg',quality=90)
    cells=''
    for h in hs:
        Image.open(f'{HERE}/final/{h["n"]}_hero.png').convert('RGB').resize((640,480),Image.LANCZOS).save(f'{W}img/s{h["n"]}.jpg',quality=90)
        t=', '.join(f'{i} {e(H[i-1]["name"])}' for i in h['ties'] if i not in OUT)
        cells+=f'<div style="display:flex;flex-direction:column;gap:7px"><img src="img/s{h["n"]}.jpg" width="502" height="376" style="border-radius:8px"><h2 style="font-size:27px;color:#f0c777">{h["n"]}. {e(h["name"])}</h2><p style="font-size:18px;color:#8fe0d8">{h["count"]} {"person" if h["count"]==1 else "people"}: {e(h["who"])}</p><p style="font-size:18px">{e(h["story"])}</p><p style="font-size:17px;color:#eba7c3">From the street: {e(h["seen"])}</p>'+(f'<p style="font-size:16px;color:#bfb0c8">Tied to: {t}</p>' if t else '')+'</div>'
    r=-(-len(hs)//4)
    shot(f'{7+k:02d}_quarter_{ns[k]}',2200,640+r*790,f'<div style="padding:50px 60px"><div style="display:flex;gap:56px;align-items:center;margin-bottom:40px"><div style="flex:1;display:flex;flex-direction:column;gap:20px"><h1>{"ABCDEFGH"[k]}. {e(q["name"])}</h1><p style="font-size:25px">{WHERE[k]}. {len(hs)} houses, {sum(h["count"] for h in hs)} people.</p><p style="font-size:25px;color:#e3b75c">{e(q["rule"])}</p><p>Made from {MAT[k][0].lower()+MAT[k][1:]}.</p><p>Shared: {e(q["places"])}</p></div><img src="img/q{k}.jpg" width="690" height="460" style="border-radius:8px"></div><div style="display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:34px 24px">{cells}</div></div>')
