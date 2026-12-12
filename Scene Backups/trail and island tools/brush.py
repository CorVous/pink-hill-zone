# Clears plants off the trails and off the cut-away corners, then grows thicker underbrush along the trails.
import numpy as np, csv, json, rut, island
from scipy import ndimage as nd
from scipy.spatial import cKDTree
rng=np.random.default_rng(5); H=np.fromfile('height.bin','<f4').reshape(1201,1201); gz,gx=np.gradient(H)
T=np.array([(float(r[1]),float(r[3]),float(r[6])) for r in csv.reader(open('trees.csv'))]); T=T[island.sd(T[:,:2])>=6]; kt=cKDTree(T[:,:2])
den=np.zeros_like(H); np.add.at(den,(np.clip(T[:,1].round().astype(int)+600,0,1200),np.clip(T[:,0].round().astype(int)+600,0,1200)),1); den=nd.gaussian_filter(den,12)*(2*np.pi*144)
at=lambda F,q:nd.map_coordinates(F,[q[:,1]+600,q[:,0]+600],order=1,mode='nearest')
R={'Oxalis':.65,'Muhly':.55,'Sundew':.45}; old={}; new={}
def xd(q): return rut.profile(q)[0]
for k in R:
    a=np.fromfile(k+'_inst.bin','<f4').reshape(-1,12); q=a[:,[3,11]].astype(float); s=np.linalg.norm(a[:,[1,5,9]],axis=1); r=R[k]*s; S=island.sd(q); x=xd(q)
    f={'Oxalis':.78,'Muhly':.75,'Sundew':.6}[k]; keep=(S>r*.5+.3)&(x>.85+f*r/.85); a=a[keep]; S=S[keep]; a[:,7]+=island.droop(S); old[k]=a; print(k,len(keep),'off island',(S*0).size and (island.sd(q)<=r*.5+.3).sum(),'on trails',((x<=.85+f*r/.85)&(S.size>0)).sum(),'left',len(a))
def noise(sig,seed): a=nd.gaussian_filter(np.random.default_rng(seed).standard_normal((1201,1201)),sig); return a/a.std()
thick=noise(7,1); mix=noise(9,2)
cand=[]
for t in rut.NET:
    p=t['p']; tg=np.gradient(p,axis=0); tg/=np.linalg.norm(tg,axis=1)[:,None]+1e-9; nr=np.c_[-tg[:,1],tg[:,0]]; cand.append((p,nr,t['W']))
P=np.concatenate([c[0] for c in cand]); NR=np.concatenate([c[1] for c in cand]); W=np.concatenate([c[2] for c in cand])
ss=lambda v:np.clip(v,0,1)**2*(3-2*np.clip(v,0,1)); FO=lambda q:ss((at(den,q)-.7)/1.8)  # forest only: no extra plants where the trail crosses open hills
fo=FO(P)
def grow(k,rate,smin,smax,gap,reach,tilt,sel,sink,order):
    n=rng.poisson(rate*2*.5*2.2*fo*np.clip(.9+.55*at(thick,P),.12,1.9)*sel(at(mix,P))); i=np.repeat(np.arange(len(P)),n); m=len(i); s=rng.uniform(smin,smax,m); side=rng.choice([-1,1],m); r=R[k]*s
    d=W[i]*1.0+r*.72+np.minimum(rng.exponential(reach,m),7); q=P[i]+NR[i]*(side*d)[:,None]+rng.normal(0,.2,(m,2))
    f={'Oxalis':.62,'Muhly':.62,'Sundew':.5}[k]; ok=(xd(q)>.9+f*r/.85)&(island.sd(q)>3); dd,ti=kt.query(q); ok&=(at(den,q)>.7)&(dd<14); ok&=dd>T[ti,2]+(.1 if k=='Oxalis' else .35); q,s=q[ok],s[ok]
    ke=cKDTree(old[k][:,[3,11]]); ok=ke.query(q)[0]>gap; q,s=q[ok],s[ok]; pr=cKDTree(q); dead=np.zeros(len(q),bool)
    for j in range(len(q)):
        if dead[j]: continue
        for o in pr.query_ball_point(q[j],gap):
            if o>j: dead[o]=True
    q,s=q[~dead],s[~dead]; m=len(q); N=np.stack([-at(gx,q)*tilt,np.ones(m),-at(gz,q)*tilt],1)+np.c_[rng.normal(0,.05,m),np.zeros(m),rng.normal(0,.05,m)]; N/=np.linalg.norm(N,axis=1)[:,None]
    y=rng.uniform(0,2*np.pi,m); X=np.stack([np.cos(y),np.zeros(m),np.sin(y)],1); X-=N*(X*N).sum(1)[:,None]; X/=np.linalg.norm(X,axis=1)[:,None]; Z=np.cross(X,N)
    M=np.zeros((m,3,4)); M[:,:,0]=X*s[:,None]; M[:,:,1]=N*s[:,None]; M[:,:,2]=Z*s[:,None]; M[:,0,3]=q[:,0]; M[:,2,3]=q[:,1]; M[:,1,3]=at(H,q)-sink; assert (np.linalg.det(M[:,:,:3])>0).all()
    new[k]=M.reshape(-1,12).astype('<f4'); print('added',k,m,'per metre of trail',round(m/(len(P)*.5),2)); return
sg=lambda a:lambda v:1/(1+np.exp(-a*v))*1.6
grow('Muhly',1.5,.7,1.5,.55,1.2,.5,lambda v:.35+sg(2.2)(v)*.7,.09,0)
grow('Sundew',.8,.7,1.3,.5,.8,.7,lambda v:.25+sg(-2.5)(v)*.9,.06,0)
grow('Oxalis',2.2,.6,1.6,.55,.9,1.,lambda v:.6+.25*v**0,.02,0)
for k in R: np.concatenate([old[k],new[k]]).astype('<f4').tofile('newinst/'+k+'_inst.bin')
U=np.array([[float(v) for v in r[:4]] for r in csv.reader(open('hummocks.csv'))]); q=U[:,[0,2]]; bad=(island.sd(q)<7)|(xd(q)<.8+.9*U[:,3]/.85); U[bad][:,:3].astype('<f4').tofile('newinst/hummocks_gone.bin'); print('hummocks gone',bad.sum(),'of which trail',(bad&(island.sd(q)>=7)).sum())
A=np.array([(float(r[1]),float(r[2]),float(r[3])) for r in csv.reader(open('trees.csv'))]); g=island.sd(A[:,[0,2]])<6; A[g].astype('<f4').tofile('newinst/trees_gone.bin'); print('trees gone',g.sum())
