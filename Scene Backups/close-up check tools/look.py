import numpy as np,subprocess,sys
from PIL import Image,ImageDraw
SP='WORKDIR/'
def rays(o,d,t,own=None):
    m=len(o);R=np.zeros((m,8),np.float32);R[:,:3]=o;R[:,3:6]=d;R[:,6]=t
    ow=np.full(m,-1,np.int32) if own is None else np.asarray(own,np.int32);R[:,7]=ow.view(np.float32)
    with open(SP+'rays.bin','wb') as f: np.int32(m).tofile(f);R.tofile(f)
    r=subprocess.run([SP+'ttb/tt.exe','rays',SP+'tt.bin',SP+'rays.bin',SP+'rays.out'],capture_output=True,text=True)
    if r.returncode: print(r.stderr[:500])
    b=open(SP+'rays.out','rb').read();return np.frombuffer(b[:4*m],np.float32),np.frombuffer(b[4*m:],np.int32)
def pick(C,size,lowbias=False):
    "camera spots: clear sight to the target from outside"
    n=len(C);rng=np.random.RandomState(1);K=64
    az=rng.rand(K)*2*np.pi;el=np.radians(rng.uniform(5,50,K));D=np.stack([np.cos(el)*np.cos(az),np.sin(el),np.cos(el)*np.sin(az)],1)
    dist=np.clip(size*1.6,.35,6);best=[]
    o=(C[:,None]+D[None]*0.0).reshape(-1,3)+np.tile(D,(n,1))*np.repeat(size*.02+.01,K)[:,None]
    t,_=rays(o,np.tile(D,(n,1)),np.repeat(dist+.15,K));t=np.where(t<0,99,t).reshape(n,K)
    t[:, :]-=np.degrees(el)[None]*0.0005
    k=t.argmax(1);free=np.minimum(t[np.arange(n),k],dist+.0);free=np.maximum(free-.05,.12)
    return C+D[k]*np.minimum(dist,free)[:,None]
def sheet(items,out,fov=60,cols=4,cams=None):
    "items: list of (label, target xyz, size)"
    C=np.array([i[1] for i in items],float);S=np.array([i[2] for i in items],float)
    P=pick(C,S) if cams is None else np.array(cams,float)
    with open(SP+'shots.txt','w') as f:
        for k in range(len(items)): f.write('s%d %s %s %g\n'%(k,' '.join('%.4f'%x for x in P[k]),' '.join('%.4f'%x for x in C[k]),fov))
    r=subprocess.run([sys.executable,SP+'phz.py',SP+'shot.cs'],capture_output=True,text=True,cwd=SP);print(r.stdout.strip()[:300])
    W,H=480,347;rows=(len(items)+cols-1)//cols;im=Image.new('RGB',(W*cols,H*rows));dr=ImageDraw.Draw(im)
    for k,i in enumerate(items):
        a=Image.open(SP+'shots/s%d.png'%k).resize((W,H));x,y=k%cols*W,k//cols*H;im.paste(a,(x,y));dr.text((x+4,y+3),i[0],fill=(255,255,0),stroke_width=2,stroke_fill=(0,0,0))
        dr.ellipse((x+W/2-3,y+H/2-3,x+W/2+3,y+H/2+3),outline=(0,255,255))
    im.save(SP+out,quality=88)
import pickle
_sheet=sheet
def sheet(items,out,fov=60,cols=4,cams=None):
    C=np.array([i[1] for i in items],float);S=np.array([i[2] for i in items],float)
    P=pick(C,S) if cams is None else np.array(cams,float)
    pickle.dump((items,P,fov,cols),open(SP+out+'.pkl','wb'));_sheet(items,out,fov,cols,P)
def again(out,new):
    items,P,fov,cols=pickle.load(open(SP+out+'.pkl','rb'));_sheet(items,new,fov,cols,P)
