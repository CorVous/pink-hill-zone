# choose light probes from the traced light, near floors only; the rest of the island keeps its own light
import numpy as np,json,sys;sys.path.insert(0,'tl');from pack_all import vol,B
out=[];n=[0,0,0]
taken=set()
for i,b in enumerate(B):
    X,Y,Z=b['n'];_,V,ok=vol(i);fl=np.fromfile(f'tl/fl{i}.bin','u1').reshape(Z,Y,X);L=V[...,:3].mean(-1)
    near=fl<100;d=np.where(near,fl/10.,np.where(fl<255,(fl.astype(float)-100)/10,99));z,y,x=np.indices(ok.shape)
    low=(d<1.0)|((d>=1.0)&(y==0))      # the cell whose middle is within a metre of the floor
    mid=(d>=1.0)&(d<2.0);even=(x%2==0)&(z%2==0)
    diff=np.zeros(ok.shape,bool)
    for ax in(0,2):
        for s in(1,-1):
            q=np.roll(L,s,ax);k=np.roll(ok,s,ax);diff|=k&(np.maximum(L,q)>1.6*np.minimum(L,q)+.03)
    a=ok&near&mid&(even|diff);c=ok&near&(x%4==0)&(z%4==0)&((d<.6)|((d>=2.4)&(d<3.2)));e=ok&~near&(fl<255)&((d<1)|((d>2)&(d<3)))
    s=a|c|e;n[0]+=int(a.sum());n[1]+=int((c&~a).sum());n[2]+=int((e&~a&~c).sum())
    for zz,yy,xx in np.argwhere(s):
        p=(b['o'][0]+xx,b['o'][1]+yy,b['o'][2]+zz)
        if p in taken:continue
        taken.add(p);out.append([p[0]+.5,p[1]+.5,p[2]+.5]+V[zz,yy,xx].tolist())
isl=np.fromfile('tl/island.f32','f4').reshape(-1,15)
a=np.vstack([np.array(out,'f4'),isl]);a.astype('f4').tofile('tl/pts.f32');print('chest height',n[0],'low and high',n[1],'open ground',n[2],'island',len(isl),'all',len(a))
