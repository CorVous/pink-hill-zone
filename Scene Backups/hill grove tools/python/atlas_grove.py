import sys,json; sys.path.insert(0,'tools'); from lib import *; from fit import envelope
from PIL import ImageDraw
T='D:/Unity Projects/Pink Hill Zone/Assets/PinkHillZone/Forest/Game/Textures/'
OUT={}
for n in('Parasol','LaceParasol','NetCanopy','Bristlecone','SkeinParasol','YarnColumn','KnotTree','LoomBanyan'):
    R,y0,y1,cw,ch=[float(x) for x in open(f'imp/{n}.txt').read().split()]; cw,ch=int(cw),int(ch); AC=np.zeros((ch*2,cw*4,4),np.float32); AN=np.zeros((ch*2,cw*4,3),np.float32); ext=[]
    for v in range(8):
        c=np.asarray(Image.open(f'imp/{n}_{v}_c.png')).astype(np.float32)/255; N=np.asarray(Image.open(f'imp/{n}_{v}_n.png')).astype(np.float32)[...,:3]/255*2-1
        m=(c[...,3]>.5).astype(np.float32); k=c.shape[0]//ch; f=lambda x:x.reshape(ch,k,cw,k,-1).mean((1,3))
        a=f(m[...,None])[...,0]; A=np.maximum(a,1e-4)[...,None]; l=f(lin(c[...,:3])*m[...,None])/A/.96; nn=f(N*m[...,None]); nn/=np.maximum(np.linalg.norm(nn,axis=-1,keepdims=True),1e-4)
        r=ch*(1-v//4); q=cw*(v%4); AC[r:r+ch,q:q+cw,:3]=srgb(dilate(l,a,.2)); AC[r:r+ch,q:q+cw,3]=1-(1-a)**(1.5 if n in('LaceParasol','NetCanopy','LoomBanyan') else 1.25); AN[r:r+ch,q:q+cw]=dilate(nn,a,.2)*.5+.5
        b=a>.12; e=np.full((2,ch),np.nan)
        for y in np.nonzero(b.any(1))[0]: x=np.nonzero(b[y])[0]; e[0,y]=-((x[0])/cw-.5)*2*R; e[1,y]=((x[-1]+1)/cw-.5)*2*R
        ext.append(e[:,::-1])
    # bin rows, search shared heights
    B=128; s=ch//B; eb=np.array([[np.nanmax(np.where(np.isnan(e[i].reshape(B,s)),-99,e[i].reshape(B,s)),1) for i in(0,1)] for e in ext]); eb[eb<-90]=np.nan
    pos=(np.arange(B)+.5)/B*(y1-y0)+y0; rows=np.nonzero(np.isfinite(eb[:,0]).any(0))[0]; lo,hi=y0+rows[0]*(y1-y0)/B,y0+(rows[-1]+1)*(y1-y0)/B; pad=2*R/cw*1.5; rng=np.random.default_rng(0)
    def solve(k): 
        W=np.array([[envelope(np.minimum(e[i],R*.985-pad),k,pos,pad,min(np.nanmax(e[i])+pad*2,R*.995)) for i in(0,1)] for e in eb]); bad=np.isnan(W).any(); return W,(1e9 if bad else np.trapezoid(W.sum(1),k,axis=1).mean())
    k=np.linspace(lo,hi,9); W,ar=solve(k); start=ar
    for it in range(260):
        c=k.copy(); i=rng.integers(1,8); c[i]+=rng.normal(0,(hi-lo)*.05*(1-it/300)); 
        if np.diff(c).min()<(hi-lo)*.02: continue
        W2,a2=solve(c)
        if a2<ar: k,W,ar=c,W2,a2
    OUT[n]=dict(R=R,y0=y0,y1=y1,rows=k.round(4).tolist(),left=(-W[:,0]).round(4).tolist(),right=W[:,1].round(4).tolist())
    save(T+f'{n}_Impostor.png',AC); save(T+f'{n}_Impostor_Normal.png',AN)
    un=[]
    for v in range(8):
        a=AC[ch*(1-v//4):ch*(2-v//4),cw*(v%4):cw*(v%4+1),3][::-1]; yy=(np.arange(ch)+.5)/ch*(y1-y0)+y0; xx=((np.arange(cw)+.5)/cw-.5)*2*R; L=np.interp(yy,k,-W[v,0]); Rr=np.interp(yy,k,W[v,1]); out=(xx[None]<L[:,None])|(xx[None]>Rr[:,None])|(yy<k[0])[:,None]|(yy>k[-1])[:,None]; un.append(a[out].sum()/a.sum())
    print(n,'cut off: worst view %.3f%%'%(100*max(un)))
    im=Image.fromarray((AC[...,:3]*AC[...,3:]*255+60*(1-AC[...,3:])).clip(0,255).astype(np.uint8)); d=ImageDraw.Draw(im)
    for v in range(8):
        ox,oy=cw*(v%4),ch*(1-v//4); P=lambda x,y:(ox+(x/(2*R)+.5)*cw,oy+ch-(y-y0)/(y1-y0)*ch)
        for i in range(9):
            d.line([P(-W[v,0,i],k[i]),P(W[v,1,i],k[i])],fill='yellow',width=2)
            if i<8: [d.line([P(sg*W[v,j,i],k[i]),P(sg*W[v,j,i+1],k[i+1])],fill='yellow',width=2) for j,sg in((0,-1),(1,1))]
    im.save(f'imp/{n}_fit.png'); cov=AC[...,3].mean()*(2*R)*(y1-y0); print(n,AC.shape,'strip area %.1f m2 (bounding box %.1f, old crossed squares %s), tree covers %.1f'%(ar,2*R*(hi-lo),'3x',cov),'even rows',round(start,1))
json.dump(OUT,open('imp/strips_grove.json','w'))
