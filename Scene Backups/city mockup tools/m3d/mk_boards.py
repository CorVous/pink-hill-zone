# Throwaway: labelled boards, plain renders and the overview for the houses that stay.
import os,sys,json,re,subprocess,shutil
from concurrent.futures import ThreadPoolExecutor
HERE=os.path.dirname(os.path.abspath(__file__));OLD=os.path.join(HERE,'..','city_old');os.chdir(OLD);sys.path.insert(0,OLD)
from PIL import Image,ImageDraw,ImageFont
import homes
SRC=open('sheets.py',encoding='utf8').read()
OUT={4,9,32,40,44,58,63,69,80,91,94,95};W_=os.path.join(HERE,'boards');os.makedirs(W_,exist_ok=True);os.makedirs(W_+'/img',exist_ok=True)
SRC=SRC.replace("M = {h['n']: json.load(open(f\"m3d/out/{h['n']}.json\")) for h in H}","M = {h['n']: json.load(open(os.path.join(FD,f\"{h['n']}.json\"))) for h in H if h['n'] not in OUT and os.path.exists(os.path.join(FD,f\"{h['n']}.json\"))}").replace("{t} {e(H[t - 1][\"name\"])}</a>' for t in h['ties'])","{t} {e(H[t - 1][\"name\"])}</a>' for t in h['ties'] if t not in OUT)")
FD=os.path.join(HERE,'final');g=dict(__name__='sheets',OUT=OUT,FD=FD);exec(compile(SRC,'sheets','exec'),g);H=g['H']
EDITS=json.load(open(os.path.join(HERE,'edits.json'),encoding='utf8'))
for h in H:
    for k,v in EDITS.get(str(h['n']),{}).items():
        if k in h:h[k]=v
        elif h['n'] in g['M']:g['M'][h['n']][k]=v
import render,board
g['MAT']=['Root, wicker and folded rug','Cord bundle, reed and folded rug','Lifted rug, root and pink pile','Living mast, split stem, cord net and folded rug','Bent bristlecone, stained board and folded rug','Wound cord, whorl wood and folded rug','Loom post, warp cord and folded rug','Stilt bark, woven nest and folded rug']
slug=lambda h:f"{h['n']:02d}_"+re.sub('[^a-z0-9]+','_',h['name'].lower().replace("'",'')).strip('_')
P=os.path.join(HERE,'pub');[os.makedirs(os.path.join(P,x),exist_ok=True) for x in('Mockups','Renders')]
K=[h for h in H if h['n'] not in OUT];want=set(map(int,sys.argv[1:]));K=[h for h in K if not want or h['n'] in want]
def write(name,title,w,h,body):
    body=re.sub(r'/_blob/(h\d+)',r'img/\1.jpg',body)
    open(f'{W_}/{name}.html','w',encoding='utf8').write(f'<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Young+Serif&family=Figtree:wght@400;500;700&display=swap"><style>body{{margin:0;overflow:hidden}}a{{color:#8fe0d8}}</style></head><body><div style="width:{w}px;height:{h}px;{board.ROOT}{body}</div></body></html>')
g['write']=write;A={f"h{h['n']:02d}":f"h{h['n']:02d}" for h in H}
def one(h):
    n=h['n'];o=Image.new('RGB',(1200,1360),'#22173d');v=Image.open(f'{FD}/{n}_hero.png').convert('RGB');o.paste(v,(0,0))
    for kind,x,bg in (('cut',0,'#392a52'),('plan',600,'#2b1f45')):
        im=Image.open(f'{FD}/{n}_{kind}.png').convert('RGBA');b=Image.new('RGBA',im.size,bg);b.alpha_composite(im);o.paste(b.convert('RGB'),(x,900))
    o.save(f'{W_}/img/h{n:02d}.jpg',quality=92);d=os.path.join(P,'Renders',slug(h));os.makedirs(d,exist_ok=True);v.save(d+'/view.jpg',quality=92)
    for a,b in (('cut','cutaway'),('plan','plan'),('sprite','front')):shutil.copy(f'{FD}/{n}_{a}.png',f'{d}/{b}.png')
    g['house_board'](h,A);f=f'{W_}/House-{n:02d}';png=f+'.png'
    if os.path.exists(png):os.remove(png)
    subprocess.run([render.EDGE,'--headless=new','--disable-gpu','--hide-scrollbars','--no-first-run','--force-device-scale-factor=1','--virtual-time-budget=6000',f'--user-data-dir={os.path.join(W_,"prof%02d"%(n%6))}','--window-size=1920,1360',f'--screenshot={png}','file:///'+(f+'.html').replace('\\','/')],capture_output=True,timeout=120)
    Image.open(png).convert('RGB').save(os.path.join(P,'Mockups',slug(h)+'.jpg'),quality=88);return n
lanes=[[h for h in K if h['n']%6==i] for i in range(6)]
with ThreadPoolExecutor(6) as X_:print(sorted(sum(X_.map(lambda L:[one(h) for h in L],lanes),[])))
if not want:
    F=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',22);C=12;w,h_=256,192;R=-(-len(K)//C);o=Image.new('RGB',(C*(w+4)+4,R*(h_+36)+4),'#22173d');d=ImageDraw.Draw(o)
    for i,h in enumerate(K):
        x,y=4+i%C*(w+4),4+i//C*(h_+36);o.paste(Image.open(f"{FD}/{h['n']}_hero.png").convert('RGB').resize((w,h_),Image.LANCZOS),(x,y));t=f"{h['n']}. {h['name']}";f=F
        while d.textlength(t,f)>w-8:f=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',f.size-1)
        d.text((x+5,y+h_+3),t,'#f7e6d0',f)
    o.save(os.path.join(P,'16_all_houses.jpg'),quality=90)
