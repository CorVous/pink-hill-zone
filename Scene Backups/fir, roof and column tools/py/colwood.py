import numpy as np,sys
from scipy.interpolate import CubicHermiteSpline
TH=90.;FL=1.3;N=11;SP=2*np.pi/N;d0=np.arctan2(126.-134,-178.+314);TAU=2*np.pi
PR=np.array([(0,16.7),(.045,13.2),(.134,10),(.25,9),(.375,9.3),(.509,12.5),(.643,16.7),(.759,17.7),(.857,14.1),(.9375,7.1),(1,.4)])
sl=np.array([(PR[min(i+1,10),1]-PR[max(i-1,0),1])/(PR[min(i+1,10),0]-PR[max(i-1,0),0]) for i in range(11)]);HR=CubicHermiteSpline(PR[:,0],PR[:,1],sl)
rad=lambda t:HR(np.clip(t,0,1))
sm=lambda a,b,x:(lambda q:q*q*(3-2*q))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
nz=lambda a:a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
hexc=lambda h:np.array([int(h[i:i+2],16)/255 for i in(1,3,5)])
BT=83.;BS=.25;BB=.5;CW=np.pi/6
bt=lambda y:np.clip((np.asarray(y,float)-FL)/(BT-FL),0,1);BR=lambda y:rad(bt(y))*(BS+(BB-BS)*sm(.36,.66,bt(y)))   # the bulb, as in stair.py
rib0=lambda y:.3-1.15*TAU*(np.asarray(y,float)-FL)/(BT-FL);FK=lambda y:np.pi/6*sm(32,50,y)                     # where its twelve stems run
g=np.random.default_rng(12);YS=np.where(np.arange(12)%2==0,34.+g.random(12)*3.2,40.+g.random(12)*3.2);YS=np.r_[YS,YS[0]];LEN=8.5
knots=np.c_[g.random(26)*TAU,g.uniform(2,40,26),g.uniform(.3,.6,26),g.uniform(-.09,.08,26)]
BARK=[hexc(x) for x in('#644b40','#9d7a62','#c6a587','#d8bea2')]
rows=np.unique(np.r_[np.arange(-.6,5,.4),np.arange(5,30,.6),np.arange(30,55,.42),30.])
xs=np.array([0,.07,.2,.38,.5,.62,.8,.93,1.]);W=len(xs);P,UV,C,LI,T,HN=[],[],[],[],[],[];off=0;tops=np.array([max(YS[k],YS[k+1])+LEN+1.5 for k in range(12)])
edge=lambda x:np.sqrt(np.clip(1-(1-np.clip(x/.42,0,1))**2,0,1))
for k in range(12):
    top=tops[k];Y=np.r_[rows[rows<top-.15],top][:,None];R=BR(Y);r0=rib0(Y);A0=r0+(k-.5)*CW;A1=A0+CW;main=k%2==0
    sw=(.33-.10*np.clip(Y/BT,0,1)) if main else .25*np.clip((Y-30)/7,.5,1)
    c=np.clip(r0+(k//2)*np.pi/3+(0 if main else FK(Y)),A0+sw/R,A1-sw/R);qa,qb=[np.clip((Y-s)/LEN,0,1) for s in(YS[k],YS[k+1])]
    ea=A0+(c-sw/R-A0)*qa**.65;eb=A1+(c+sw/R-A1)*qb**.65;a=ea+(eb-ea)*xs;y=np.broadcast_to(Y,a.shape);q=a-r0
    lo=1-sm(24,34,Y);rel=lo*np.abs(np.cos(q*3))**.6*.17+(1-lo)*np.abs(np.cos(q*6))**.6*.15+.07*np.abs(np.sin(q*9+.23*y+.8*np.sin(q*4+.3*y)))**.6+.025*np.sin(q*21+.7*y+np.sin(q*5-.4*y))
    for ka,ky,kr,kh in knots:rel=rel+kh*np.exp(-((((q-ka+np.pi)%TAU-np.pi)*2.6)**2+((y-ky)*.5)**2)/kr**2)
    oa,ob=[np.maximum(sm(s-.3,s+1.4,Y),.45*sm(s-5,s,Y)) for s in(YS[k],YS[k+1])];roll=(1-oa*(1-edge(xs)))*(1-ob*(1-edge(1-xs)))
    foot=np.clip((FL+2.6-Y)/3.1,0,1)**2;base=.18+.28*foot+.12*sm(34,46,Y);rel=rel+foot*.55*np.abs(np.cos(q*3))**1.6;h=(base+rel)*roll-.02*R*(1-roll)*sm(34,40,Y)
    end=sm(top-2.5,top,Y);h=h*(1-end)+((.06 if main else .02)-.1*(1-edge(xs)*edge(1-xs)))*end
    rr=R+h;p=np.stack([np.cos(a)*rr,y,np.sin(a)*rr],-1);dr=(BR(Y+.2)-BR(Y-.2))/.4;n=nz(np.stack([np.cos(a),-np.broadcast_to(dr,a.shape),np.sin(a)],-1))
    g_=np.clip((rel+.01)/.24,0,1)[...,None];col=BARK[0]*(1-g_)+(BARK[1]*(1-g_)+BARK[2]*g_)*g_;col=col*(.6+.4*roll[...,None]);up=.45*sm(36,top,Y)[...,None];col=col+(BARK[2]-col)*up;col=col*(.94+.06*np.sin(k*2.4+y*.2))[...,None]
    glow=.14+np.maximum(sm(YS[k]-1.5,YS[k]+1.5,Y)*(1-edge(xs)),sm(YS[k+1]-1.5,YS[k+1]+1.5,Y)*(1-edge(1-xs)))*.5+.16*sm(36,top,Y)
    L=np.r_[0,np.cumsum(np.hypot(np.diff(Y[:,0]),np.diff(a[:,W//2])*R[1:,0]))];uv=np.stack(np.broadcast_arrays((k+xs)*5/12,L[:,None]/4.2),-1)
    i,j=np.mgrid[0:len(Y)-1,0:W-1];o=(i*W+j).ravel();tr=np.r_[np.c_[o,o+W,o+1],np.c_[o+1,o+W,o+W+1]]
    P.append(p.reshape(-1,3));HN.append(n.reshape(-1,3));UV.append(uv.reshape(-1,2));C.append(col.reshape(-1,3));LI.append(np.broadcast_to(glow,a.shape).ravel());T.append(tr+off);off+=a.size
P,UV,C,LI,T,HN=[np.concatenate(x) for x in(P,UV,C,LI,T,HN)];f=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]);fl=(f*HN[T].mean(1)).sum(1)<0;T[fl]=T[fl][:,::-1];f[fl]*=-1
w_=np.unique(np.round(P*1000).astype(np.int64),axis=0,return_inverse=True)[1].ravel();Ns=np.zeros((w_.max()+1,3))
for k in range(3):np.add.at(Ns,w_[T[:,k]],f)
Nn=Ns[w_];z=np.linalg.norm(Nn,axis=1)<1e-9;Nn[z]=HN[z];Nn=nz(Nn)
e1,e2=P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]];d1,d2=UV[T[:,1]]-UV[T[:,0]],UV[T[:,2]]-UV[T[:,0]];de=d1[:,0]*d2[:,1]-d2[:,0]*d1[:,1];de=np.where(abs(de)<1e-9,1e-9,de)[:,None]
tu=nz((e1*d2[:,1:]-e2*d1[:,1:])/de);tv=nz((e2*d1[:,:1]-e1*d2[:,:1])/de);A,B=np.zeros(P.shape),np.zeros(P.shape)
for k in range(3):np.add.at(A,T[:,k],tu);np.add.at(B,T[:,k],tv)
A=A-Nn*(Nn*A).sum(1)[:,None];z=np.linalg.norm(A,axis=1)<1e-7;A[z]=np.cross(Nn[z],[.3,.5,.8]);A=nz(A);sg=np.where((np.cross(Nn,A)*B).sum(1)<0,-1,1)
WV=np.c_[P,Nn,A,sg,UV,np.full(len(P),5.),LI.clip(0,1),C.clip(0,1)*255,np.zeros(len(P))].astype('f4')
# the stems above the split are the same wood; below it the trunk takes their place
b=open('data/lan/stair_main.bin','rb').read();nv,ni=np.frombuffer(b,'<i4',2);V=np.frombuffer(b,'<f4',nv*18,8).reshape(nv,18).copy();S=np.frombuffer(b,'<i4',ni,8+nv*72).reshape(-1,3)
m=np.rint(V[:,12])==2;st=m[S].all(1);p=V[S,:3].mean(1);r=np.hypot(p[:,0],p[:,2]);k=np.floor(((np.arctan2(p[:,2],p[:,0])-rib0(p[:,1]))%TAU)/CW+.5).astype(int)%12
hide=st&(p[:,1]<tops[k]-3.);low=(np.rint(V[S,12])==0).all(1)&(V[S,1].max(1)<37.5)&((np.hypot(V[S,0],V[S,2])-BR(V[S,1])).max(1)<.215);keep=S[~(hide|low)];print('stem tris',int(st.sum()),'hidden',int(hide.sum()),'max stem dist from bulb',float((r-BR(p[:,1]))[st].max().round(2)))
L=V[m,14:17]@np.array([.3,.59,.11]);q=np.clip((L/np.median(L)-1)*1.2+.6,.3,.9)[:,None];V[m,14:17]=255*(BARK[1]*(1-q)+BARK[2]*q);V[m,10]+=V[m,11]*.3;V[m,12]=5;V[m,13]=np.minimum(V[m,13],.4)
u=np.unique(keep);mp=np.zeros(nv,'i4');mp[u]=np.arange(len(u));NV=np.concatenate([V[u],WV]).astype('<f4');NT=np.concatenate([mp[keep],T+len(u)]).astype('<i4')
with open('data/colnew/stair_main.bin','wb') as f:np.array([len(NV),NT.size],'<i4').tofile(f);NV.tofile(f);NT.tofile(f)
print('trunk',len(T),'total',len(NT),'was',len(S),'verts',len(NV),'max thickness y 3-34',float((np.hypot(P[:,0],P[:,2])-BR(P[:,1]))[(P[:,1]>3.5)&(P[:,1]<34)].max().round(2)))
