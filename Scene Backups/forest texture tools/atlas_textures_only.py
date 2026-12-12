import sys,json; sys.path.insert(0,'tools'); from lib import *; from fit import envelope
from PIL import ImageDraw
T='D:/Unity Projects/Pink Hill Zone/Assets/PinkHillZone/Forest/Game/Textures/'
OUT={}
for n in sys.argv[1:]:
    R,y0,y1,cw,ch=[float(x) for x in open(f'imp/{n}.txt').read().split()]; cw,ch=int(cw),int(ch); AC=np.zeros((ch*2,cw*4,4),np.float32); AN=np.zeros((ch*2,cw*4,3),np.float32); ext=[]
    for v in range(8):
        c=np.asarray(Image.open(f'imp/{n}_{v}_c.png')).astype(np.float32)/255; N=np.asarray(Image.open(f'imp/{n}_{v}_n.png')).astype(np.float32)[...,:3]/255*2-1
        m=(c[...,3]>.5).astype(np.float32); k=c.shape[0]//ch; f=lambda x:x.reshape(ch,k,cw,k,-1).mean((1,3))
        a=f(m[...,None])[...,0]; A=np.maximum(a,1e-4)[...,None]; l=f(lin(c[...,:3])*m[...,None])/A/.96; nn=f(N*m[...,None]); nn/=np.maximum(np.linalg.norm(nn,axis=-1,keepdims=True),1e-4)
        r=ch*(1-v//4); q=cw*(v%4); AC[r:r+ch,q:q+cw,:3]=srgb(dilate(l,a,.2)); AC[r:r+ch,q:q+cw,3]=1-(1-a)**(2.2 if n=='Fir' else 1.4 if n[0]=='F' else 1.2); AN[r:r+ch,q:q+cw]=dilate(nn,a,.2)*.5+.5
        b=a>.12; e=np.full((2,ch),np.nan)
        for y in np.nonzero(b.any(1))[0]: x=np.nonzero(b[y])[0]; e[0,y]=-((x[0])/cw-.5)*2*R; e[1,y]=((x[-1]+1)/cw-.5)*2*R
        ext.append(e[:,::-1])
    save(T+f'{n}_Impostor.png',AC); save(T+f'{n}_Impostor_Normal.png',AN)
    save('v.png',np.concatenate([AC[...,:3]*AC[...,3:]+.2*(1-AC[...,3:]),AN],1)[::2,::2])
