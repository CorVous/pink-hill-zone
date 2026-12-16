# npz to flat files for Unity: x stays, y and z swap, light folded into dye and lantern-light channels
import numpy as np,json,sys,math
A=dict(a.split('=') for a in sys.argv[1:]);AMB=float(A.get('amb',.55));SUN=float(A.get('sun',.75));LIT=float(A.get('lit',.42));GAIN=float(A.get('gain',1.12));FLOOR=float(A.get('floor',.30))
sun=np.array(json.load(open('w48/m.json'))['sun']);sw=lambda a:np.asarray(a)[:,[0,2,1]]
f=5.530972981672171;ox,oz=106.82638857,-197.80148517
tot=[]
for l in range(3):
    n=0
    for g in('wood','plant','rug'):
        d=np.load(f'w48/{g}{l}.npz');P,N,U,L,C,E,X,T,Q=(d[k] for k in 'PNULCEXTQ');n+=len(T);nd=np.clip((N@sun+.3)/1.3,0,1);sky,vis,lamp=Q.T
        full=AMB+SUN*nd;k=(AMB*np.clip(sky*1.15,0,1)+SUN*nd*vis)/full;k=FLOOR*.35+(1-FLOOR*.35)*k;k=np.where(E>.5,1,k)
        a=np.c_[sw(P),sw(N)]
        if g=='rug':                                                            # flat place on the rug, light, hem
            s,v,e=X.T;fx,fz=ox+s-7,oz+v-2.5;Z=np.where(e<.5,e*1.1/.17,99.)
            Tg=np.zeros_like(P);cnt=np.zeros(len(P))                                # which way the rug's x runs on the cloth
            for t in T:
                p=P[t];u=np.c_[s[t],v[t]];e1,e2=p[1]-p[0],p[2]-p[0];d1,d2=u[1]-u[0],u[2]-u[0];r=d1[0]*d2[1]-d2[0]*d1[1]
                if abs(r)>1e-9:
                    q=(e1*d2[1]-e2*d1[1])/r;b=(e2*d1[0]-e1*d2[0])/r;Tg[t]+=q
            Tg/=np.linalg.norm(Tg,axis=1)[:,None]+1e-9;TU,NU=sw(Tg),sw(N);B=np.zeros_like(P)
            for t in T:
                p=P[t];u=np.c_[s[t],v[t]];e1,e2=p[1]-p[0],p[2]-p[0];d1,d2=u[1]-u[0],u[2]-u[0];r=d1[0]*d2[1]-d2[0]*d1[1]
                if abs(r)>1e-9:B[t]+=(e2*d1[0]-e1*d2[0])/r
            w=np.sign((np.cross(TU,NU)*sw(B)).sum(1));print('rug frame',np.unique(w,return_counts=True))
            a=np.c_[a,TU,w,.5-fx/1200,.5-fz/1200,np.full(len(P),5.),np.zeros(len(P)),-.10*(1-sky),fx,fz,Z,s,vis,np.clip(sky*1.1,.15,1)]
        else:
            dye=np.clip(C*GAIN,0,1)*k[:,None];a=np.c_[a,U,L,np.where(E>.5,0,np.clip(lamp*LIT,0,1.6)),np.clip(dye,0,1)**(1/2.2),E]
        T=T[:,::-1]
        with open(f'w48/{g}{l}.bin','wb') as o:np.array([len(a),a.shape[1],T.size],'<i4').tofile(o);a.astype('<f4').tofile(o);T.astype('<i4').tofile(o)
    tot.append(n)
q=np.load('w48/col.npy');V=sw(q.reshape(-1,3));i=np.arange(len(q))[:,None]*4;T=np.r_[i+[0,1,2],i+[0,2,3],i+[2,1,0],i+[3,2,0]]
# share corners, drop slivers
R,inv=np.unique(np.round(V,3),axis=0,return_inverse=True);T=inv.ravel()[T];T=T[(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2])]
with open('w48/col.bin','wb') as o:np.array([len(R),3,T.size],'<i4').tofile(o);R.astype('<f4').tofile(o);T.astype('<i4').tofile(o)
print('tris',tot,'collider',len(T))
