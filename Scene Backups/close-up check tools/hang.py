from G import *
import re
world();z=np.load('ana.npz');mn,mx,A=z['mn'],z['mx'],z['A'];comp=z['comp'];n=len(A);sz=mx-mn;ct=(mn+mx)/2;first=np.full(n,-1);first[comp[::-1]]=np.arange(len(comp))[::-1]
mp=[path[i] for i in range(n)] if len(path)>=n else None
def tr(c): return V[comp==c].reshape(-1,3).astype(float)
nq=len(q);near_=lambda s,t,tol:(np.abs(s-t)<tol).all(-1)
S2=np.sort(sz,1)
# skeins (.27 x .15 x .6-.75), cloth strips, brush heads, baskets
sk=np.nonzero((np.abs(sz[:,1]-.70)<.04)|(np.abs(sz[:,1]-.65)<.03))[0];sk=[c for c in sk if la[first[c]] in set(q.tolist()) and abs(S2[c,2]-sz[c,1])<1e-6 and abs(A[c]-(.429 if sz[c,1]>.675 else .4))<.012]
print('skeins',len(sk));add=0;st={}
hs=np.linspace(0,2*np.pi,16,endpoint=False);HD=np.stack([np.cos(hs),0*hs+.12,np.sin(hs)],1);HD/=np.linalg.norm(HD,axis=1)[:,None]
stub=np.nonzero(np.abs(A-.016)<.003)[0]
log=[]
for c in sk:
    v=tr(c);y=v[:,1].max();T=v[v[:,1]>y-.03].mean(0)
    j=stub[np.linalg.norm(ct[stub]-T,axis=1)<.12] if len(stub) else []
    if not len(j):
        W=np.repeat(v[v[:,1]>y-.03],len(SPH),0);d,h=rays(W,np.tile(SPH,(len(W)//len(SPH),1)),.5,np.full(len(W),la[first[c]]));d=np.where(h<0,9,d);kk=d.argmin();print('nostub',c,T.round(2),'near',d[kk].round(3),SPH[kk%300].round(2))
        if .008<d[kk]<.15: tube(W[kk]-SPH[kk%300]*.015,W[kk]+SPH[kk%300]*(d[kk]+.015),.009,first[c]);st['bridge']=st.get('bridge',0)+1
        continue
    j=j[np.linalg.norm(ct[j]-T,axis=1).argmin()];s=tr(j);T2=np.array([ct[j][0],mx[j][1]-.01,ct[j][2]]);own=la[first[j]]
    # does the stub's far end already touch something other than the skein?
    d,_h=rays(np.repeat(s,len(SPH[::4]),0),np.tile(SPH[::4],(len(s),1)),.5,np.full(len(s)*len(SPH[::4]),-7));
    lb=np.where(_h>=0,lab[np.maximum(_h,0)],-9);oth=(lb!=la[first[c]])&(lb!=own)&(_h>=0);dm=d[oth].min() if oth.any() else 9
    if dm<.012: st['ok']=st.get('ok',0)+1;continue
    O=np.repeat(T2[None],17,0);D=np.r_[[[0,1.,0]],HD];ow=np.full(17,-7);d,h=rays(O+D*.03,D,1.5,ow);d=np.where(h<0,9,d+.03)
    bad=np.isin(np.where(h>=0,lab[np.maximum(h,0)],-9),[la[first[c]]]);d[bad]=9
    k=d[1:].argmin()+1
    if d[k]<.36: tube(T2,T2+D[k]*(d[k]+.02),.013,first[j]);st['peg']=st.get('peg',0)+1;log.append((T2,T2+D[k]*d[k]))
    elif d[0]<1.4: tube(T2-[0,.02,0],T2+[0,d[0]+.02,0],.008,first[j]);st['cord']=st.get('cord',0)+1;log.append((T2,T2+[0,d[0],0]))
    else: st['none']=st.get('none',0)+1;print('none',c,T2)
print(st)
# hovering baskets: three cords to a knot, one up to the beam
for i in (451,453,655,656):
    c=comp[pts(q[i])[0]//3];v=tr(c);y=v[:,1].max();rim=v[v[:,1]>y-.02];o_=rim.mean(0);k=o_+[0,.38,0];ow=np.array([-7])
    d,h=rays(k[None],np.array([[0,1.,0]]),4.,ow);print('basket',i,'to',d,o_.round(2));a0=np.arctan2(rim[:,2]-o_[2],rim[:,0]-o_[0])
    for a in (0,2.1,4.2):
        r=rim[np.abs(np.angle(np.exp(1j*(a0-a)))).argmin()];tube(r-[0,.02,0],k,.008,first[c])
    tube(k-[0,.01,0],k+[0,float(d[0])+.02,0],.01,first[c]);log.append((o_,k))
# Last Puddle hoops: eight cords from the top hoop down to the lowest
hoop=[c for c in np.nonzero((sz[:,1]<.06)&(sz[:,0]>4.5)&(sz[:,2]>4.2)&(np.abs(ct-[84.9,8.5,-179.])[:,[0,2]].max(1)<.6)&(ct[:,1]>6)&(ct[:,1]<9.6))[0]];hoop.sort(key=lambda c:-ct[c,1]);print('hoops',len(hoop),ct[hoop][:,1].round(2),sz[hoop][:,0].round(1))
c0=ct[hoop].mean(0)
v0=tr(hoop[0]);an0=np.sort(np.arctan2(v0[:,2]-c0[2],v0[:,0]-c0[0]));cl=np.split(an0,np.nonzero(np.diff(an0)>.05)[0]+1);cl=[x.mean() for x in cl];print('hoop corners',len(cl))
for a in cl[::max(1,round(len(cl)/8))]:
    pt=[]
    for c in hoop:
        v=tr(c);an=np.angle(np.exp(1j*(np.arctan2(v[:,2]-c0[2],v[:,0]-c0[0])-a)));w=np.abs(an)<.06
        if w.sum()>1: pt.append(v[w].mean(0))
    up=pt[0]+[0,.6,0];d,h=rays(pt[0][None]+[0,.03,0],np.array([[0,1.,0]]),1.,np.array([-7]))
    if h[0]>=0: tube(pt[0]+[0,float(d[0])+.05,0],pt[0],.012,first[hoop[0]])
    for x,y in zip(pt[:-1],pt[1:]): tube(x,y,.012,first[hoop[0]])
# brushes in the Drum House: stick tops to the wall
from scipy.spatial import cKDTree
for i in (471,472):
    v=P[pts(q[i])];t_=v[v[:,1]>v[:,1].max()-.01].mean(0);D=HD;d,h=rays(np.repeat(t_[None],16,0)+D*.02,D,1.,np.full(16,q[i]));d=np.where(h<0,9,d);k=d.argmin();print('brush',i,t_.round(2),'wall',d[k]);tube(t_-D[k]*.015,t_+D[k]*(d[k]+.04),.012,pts(q[i])[0]//3)
for i in (456,459,467):
    v=P[pts(q[i])];W=np.repeat(v[v[:,1]>v[:,1].max()-.03],len(SPH),0);d,h=rays(W,np.tile(SPH,(len(W)//len(SPH),1)),.5,np.full(len(W),q[i]));d=np.where(h<0,9,d);kk=d.argmin();print('cloth',i,d[kk])
    if .008<d[kk]<.15: tube(W[kk]-SPH[kk%300]*.015,W[kk]+SPH[kk%300]*(d[kk]+.015),.009,pts(q[i])[0]//3)
# dolls onto the deck
DR=np.zeros((len(V),3,3));w=(ct-[109.,8.6,-166.8]);body=[c for c in np.nonzero((np.abs(sz-[.33,.34,.33]).max(1)<.02)&(np.abs(w).max(1)<2.2))[0]];gone=0
for b in body:
    m=np.nonzero((np.abs(ct[:,[0,2]]-ct[b][[0,2]]).max(1)<.2)&(ct[:,1]>mn[b,1])&(ct[:,1]<mn[b,1]+.62)&(sz.max(1)<.35)&(np.isclose(A,A[b],rtol=.02)|(np.abs(A-.168)<.004)|(np.abs(A-.022)<.002)))[0]
    d,h=rays(np.array([[ct[b][0]-.186*.08,mn[b,1]-.02,ct[b][2]+.98*.08+.06]]),np.array([[0,-1.,0]]),4.,np.array([-7]));print('doll',ct[b].round(2),'parts',len(m),'drop',d+.02);s_d=np.array([-.186*.08,-1.5 if abs(d[0]-1.48)>.2 else -(d[0]+.02),.98*.08])
    if abs(mn[b,1]-6.984)<.3: continue
    s_d[1]=6.982-mn[b,1]
    for c in m: DR[comp==c]=s_d
save_move(DR,'dolls.bin')
#: stick tops to the wall
for i in (471,472):
    v=P[pts(q[i])];log.append((v.min(0),v.max(0)))
np.save('hang_log.npy',np.array(log));np.save('hang_n.npy',len(rec))
save_add('hang.bin')
