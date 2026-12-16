import sys,json
sys.path.insert(0,'py/imptools')
from lib import *
from fit import envelope
n=sys.argv[1];pw=float(sys.argv[2]);pa=float(sys.argv[3]);acw,ach=int(sys.argv[4]),int(sys.argv[5])
f=[float(x) for x in open(f'imp/{n}.txt').read().split()];R,hc=f[:2];rg=[f[2:4],f[4:6],f[6:8]];y0,y1=f[8:10];scw,sch=int(f[10]),int(f[11])
def view(tag,cw,ch):
    c=np.asarray(Image.open(f'imp/{n}_{tag}_c.png')).astype(np.float32)/255;N=np.asarray(Image.open(f'imp/{n}_{tag}_n.png')).astype(np.float32)[...,:3]/255*2-1
    m=(c[...,3]>.5).astype(np.float32);k=c.shape[0]//ch;g=lambda x:x.reshape(ch,k,cw,k,-1).mean((1,3))
    a=g(m[...,None])[...,0];A=np.maximum(a,1e-4)[...,None];l=g(lin(c[...,:3])*m[...,None])/A;nn=g(N*m[...,None]);nn/=np.maximum(np.linalg.norm(nn,axis=-1,keepdims=True),1e-4)
    e=np.full((2,ch),np.nan);b=(a>.12)[::-1]
    for y in np.nonzero(b.any(1))[0]:
        x=np.nonzero(b[y])[0];e[0,y]=-(x[0]/cw-.5)*2*R;e[1,y]=((x[-1]+1)/cw-.5)*2*R
    return srgb(dilate(l,a,.2)),a,dilate(nn,a,.2)*.5+.5,e,b
def atlas(tags,cols,rows,cw,ch,p):
    C=np.zeros((ch*rows,cw*cols,4),np.float32);N=np.zeros((ch*rows,cw*cols,3),np.float32);E=[];B=[]
    for v,t in enumerate(tags):
        c,a,nn,e,b=view(t,cw,ch);r=ch*(rows-1-v//cols);q=cw*(v%cols)
        C[r:r+ch,q:q+cw,:3]=c;C[r:r+ch,q:q+cw,3]=1-(1-a)**p;N[r:r+ch,q:q+cw]=nn;E.append(e);B.append(b)
    return C,N,E,B
C,N,E,_=atlas([f's{i}' for i in range(8)],4,2,scw,sch,pw)
save(f'imp/out_{n}_Impostor.png',C);save(f'imp/out_{n}_Impostor_Normal.png',N)
B=128;s=sch//B;eb=np.array([[np.nanmax(np.where(np.isnan(e[i].reshape(B,s)),-99,e[i].reshape(B,s)),1) for i in(0,1)] for e in E]);eb[eb<-90]=np.nan
pos=(np.arange(B)+.5)/B*(y1-y0)+y0;ok=np.nonzero(np.isfinite(eb[:,0]).any(0))[0];lo,hi=y0+ok[0]*(y1-y0)/B,y0+(ok[-1]+1)*(y1-y0)/B;pad=2*R/scw*1.5;rng=np.random.default_rng(0)
def solve(k):
    W=np.array([[envelope(np.minimum(e[i],R*.985-pad),k,pos,pad,R*.995) for i in(0,1)] for e in eb])
    return W,(1e9 if np.isnan(W).any() else np.trapezoid(W.sum(1),k,axis=1).mean())
k=np.linspace(lo,hi,9);W,ar=solve(k)
for it in range(200):
    c=k.copy();i=rng.integers(1,8);c[i]+=rng.normal(0,(hi-lo)*.05*(1-it/300))
    if np.diff(c).min()<(hi-lo)*.02:continue
    W2,a2=solve(c)
    if a2<ar:k,W,ar=c,W2,a2
cut=[]
for v in range(8):
    a=C[sch*(1-v//4):sch*(2-v//4),scw*(v%4):scw*(v%4+1),3][::-1];yy=(np.arange(sch)+.5)/sch*(y1-y0)+y0;xx=((np.arange(scw)+.5)/scw-.5)*2*R
    out=(xx[None]<np.interp(yy,k,-W[v,0])[:,None])|(xx[None]>np.interp(yy,k,W[v,1])[:,None])|(yy<k[0])[:,None]|(yy>k[-1])[:,None];cut.append(a[out].sum()/a.sum())
print(n,'side cut worst %.3f%%'%(100*max(cut)),'area',ar)
C2,N2,E2,B2=atlas([f'a{i}' for i in range(16)],4,4,acw,ach,pa)
save(f'imp/out_{n}_Above.png',C2);save(f'imp/out_{n}_Above_Normal.png',N2)
X=[];spans=[]
for ring,(i0,i1) in enumerate(((0,8),(8,15))):
    e=np.nanmax(np.where(np.isnan(E2[i0:i1]),-99,np.array(E2[i0:i1])),0);e[e<-90]=np.nan;a,b=rg[ring];p=(np.arange(ach)+.5)/ach*(b-a)+a
    ok=np.nonzero(np.isfinite(e).any(0))[0];l2,h2=a+ok[0]/ach*(b-a),a+(ok[-1]+1)/ach*(b-a);spans.append((l2,h2));pd=2*R/acw*1.5;K=np.linspace(l2,h2,9)
    w=[envelope(np.minimum(e[i],R*.985-pd),K,p,pd,R*.995) for i in(0,1)];assert not np.isnan(w).any();X.append([(-w[0]).tolist(),w[1].tolist()])
yy,xx=np.nonzero(B2[15]);rm=np.hypot((xx+.5)/acw-.5,(yy+.5)/ach-.5).max()*2*R+2*R/acw
z=np.linspace(-rm,rm,9);c=np.sqrt(np.maximum(rm**2-z**2,0));c=np.maximum(c,rm*.42*(np.abs(z)>rm*.99));c=np.minimum(c*1.04,R);X.append([(-c).tolist(),c.tolist()]);spans.append((-rm,rm))
L=[]
def add(*a):L.append(' '.join(repr(float(v)) for v in a))
add(R,y0,y1,hc,*rg[0],*rg[1],*spans[0],*spans[1],rm);add(*k);add(*(-W[:,0]).ravel());add(*W[:,1].ravel())
for r in range(3):add(*X[r][0]);add(*X[r][1])
open(f'imp/{n}_strip.txt','w').write('\n'.join(L))
def prev(C):return Image.fromarray(((C[...,:3]*C[...,3:]+.33*(1-C[...,3:]))*255).clip(0,255).astype(np.uint8))
im=Image.new('RGB',(1300,650),(90,90,90));im.paste(prev(C).resize((645,645)),(0,0));im.paste(prev(C2).resize((645,645)),(655,0));im.save(f'crit/atlas_{n}.png')
