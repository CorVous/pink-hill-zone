import numpy as np,sys,os;from PIL import Image;from scipy.ndimage import distance_transform_edt as edt
from concurrent.futures import ProcessPoolExecutor
B='D:/VRChat Worlds/PinkHillZone/Scene Backups/2026-12-16 before LODs matched/Textures/'
s=lambda x:np.where(x<=.0031308,x*12.92,1.055*np.maximum(x,0)**(1/2.4)-.055)
def go(n):
    q=open(f'cap/{n}.txt').read().split();W,H,ss=int(q[3]),int(q[4]),int(q[5]);w,h=W//ss,H//ss;A=np.zeros((4*h,4*w),np.float32);C=np.zeros((4*h,4*w,3),np.float32);N=C.copy();Z=A.copy()
    for v in range(16):
        L=lambda k:np.fromfile(f'cap/{n}_{v}_{k}.bin',np.float16).reshape(H,W,4)[::-1].astype(np.float32)
        c,nn,z=L(0),L(1),L(2);m=(c[...,0]>-.5).astype(np.float32);b=lambda x:x.reshape(h,ss,w,ss,-1).mean((1,3));a=b(m)[...,0];k=np.maximum(a,1e-6)[...,None]
        col=b(c[...,:3]*m[...,None])/k;nr=b((nn[...,:3]*2-1)*m[...,None]);nr/=np.maximum(np.linalg.norm(nr,axis=-1,keepdims=True),1e-4);d=b(z[...,:1]*m[...,None])/k
        i=edt(a<.2,return_distances=False,return_indices=True);j=edt(a<=0,return_distances=False,return_indices=True)
        r=slice(h*(3-v//4),h*(4-v//4));u=slice(w*(v%4),w*(v%4+1));A[r,u]=a;C[r,u]=col[i[0],i[1]];N[r,u]=nr[i[0],i[1]]*.5+.5;Z[r,u]=d[j[0],j[1],0]
    return n,A,C,N,Z
if __name__=='__main__':
    P={'Fir':1.6,'LaceParasol':1.2,'NetCanopy':1.15,'LoomBanyan':1.2}
    os.makedirs('out',exist_ok=True);tot=sys.argv[2:] ;pw=dict(x.split('=') for x in tot)
    with ProcessPoolExecutor(6) as ex:
        for n,A,C,N,Z in ex.map(go,sys.argv[1].split(',')):
            p=float(pw.get(n,P.get(n,1.0)));f=lambda x:np.uint8(np.clip(x,0,1)*255+.5)
            Image.fromarray(np.dstack([f(s(C)),f(1-(1-A)**p)])).save(f'out/{n}_Impostor.png');Image.fromarray(np.dstack([f(N),f(Z)])).save(f'out/{n}_Impostor_Normal.png')
            o=np.asarray(Image.open(B+n+'_Impostor.png'))[...,3]/255.;print(n,A.shape,'cover>.4',((1-(1-A)**p)>.4).mean().round(4),'was',(o>.4).mean().round(4),'true >.5',(A>.5).mean().round(4),'mean',A.mean().round(4),flush=True)
