import numpy as np,os,glob
from scipy.interpolate import RegularGridInterpolator
a=np.load('h.npy')[...,0]
def samp(T,N,x,z):
    u=np.clip((x+600)/1200*N-.5,0,N-1.001);v=np.clip((z+600)/1200*N-.5,0,N-1.001);i=u.astype(int);j=v.astype(int);fu=u-i;fv=v-j
    return (T[j,i]*(1-fu)+T[j,i+1]*fu)*(1-fv)+(T[j+1,i]*(1-fu)+T[j+1,i+1]*fu)*fv
P=[];TR=[];off=0
for n in('A1','A2','A3','B1','B3','C1','C2','C3','Centre'):
    f=f'../ln/m/{n}_new.bin';f=f if os.path.exists(f) else f'../ln/m/{n}.bin';r=open(f,'rb').read();nv,ni=np.frombuffer(r[:8],'<i4');A=np.frombuffer(r[8:8+nv*72],'<f4').reshape(nv,18);I=np.frombuffer(r[8+nv*72:8+nv*72+ni*4],'<i4').reshape(-1,3);P.append(A[:,:3].astype(float));TR.append(I+off);off+=nv
P=np.concatenate(P);TR=np.concatenate(TR);print('verts',len(P),'tris',len(TR))
def raster(N):
    """height at texel centres from the triangles themselves"""
    H=np.full((N,N),np.nan);g=(P[:,[0,2]]+600)/1200*N-.5;t=g[TR];lo=np.ceil(t.min(1)-1e-6).astype(int).clip(0,N-1);hi=np.floor(t.max(1)+1e-6).astype(int).clip(0,N-1);y=P[:,1][TR]
    span=(hi-lo+1);mx=span.max();d=(t[:,1,0]-t[:,0,0])*(t[:,2,1]-t[:,0,1])-(t[:,2,0]-t[:,0,0])*(t[:,1,1]-t[:,0,1]);ok=abs(d)>1e-9
    for dx in range(mx[0] if hasattr(mx,'__len__') else mx):
        for dy in range(mx):
            m=ok&(dx<span[:,0])&(dy<span[:,1])
            if not m.any():continue
            px=lo[m,0]+dx;py=lo[m,1]+dy;T=t[m];dd=d[m];w1=((px-T[:,0,0])*(T[:,2,1]-T[:,0,1])-(T[:,2,0]-T[:,0,0])*(py-T[:,0,1]))/dd;w2=((T[:,1,0]-T[:,0,0])*(py-T[:,0,1])-(px-T[:,0,0])*(T[:,1,1]-T[:,0,1]))/dd;q=(w1>=-1e-6)&(w2>=-1e-6)&(w1+w2<=1+1e-6);Y=y[m]
            H[py[q],px[q]]=(Y[:,0]*(1-w1-w2)+Y[:,1]*w1+Y[:,2]*w2)[q]
    return H
if __name__=='__main__':
    c=P[TR].mean(1);m=P;pts=np.concatenate([c[::3],m[::3]]);R=np.hypot(pts[:,0],pts[:,2])<500;pts=pts[R]
    for N in(512,1024,2048):
        T=raster(N);T0=np.where(np.isnan(T),-200,T);e=samp(T0,N,pts[:,0],pts[:,2])-pts[:,1];print(N,round(1200/N,2),'m/texel, error cm pct 1/5/50/95/99:',(np.percentile(e,[1,5,50,95,99])*100).round(1));np.save(f'g{N}.npy',T.astype(np.float32))
    e=samp(a,512,pts[:,0],pts[:,2])-pts[:,1];print('today texture, cm',(np.percentile(e,[1,5,50,95,99])*100).round(1))
