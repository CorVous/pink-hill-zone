# The spiral stair round the lantern's middle trunk, the deck with its windows, the bulb, and the smooth colliders for all of them. Local to the lantern.
import sys;sys.path[:0]=['weave']
from lantern import *
import numpy as np
RISE=11.;RC=1.95;RO=5.;FY=FL+.005;TURN=(DK-FY)/RISE;A0=d0+.25;A1=A0+TURN*2*np.pi;OPEN=np.radians(108)
ry=lambda a:FY+(a-A0)/(2*np.pi)*RISE
pol=lambda r,a,y:np.stack(np.broadcast_arrays(np.cos(a)*r,y,np.sin(a)*r),-1)
W_=[C['gold'],C['coral'],C['ivory']*.92,C['rose']*1.25,C['gold']*.85]
m=Mesh();LI=.2
def face(P,col,n=None,uv=None,layer=PLANK,lit=LI):
    P=np.asarray(P,float);k=len(P);f=np.cross(P[1]-P[0],P[2]-P[0]);f=nz(f);T=np.array([[0,i,i+1] for i in range(1,k-1)])
    if n is not None and f@n<0:T=T[:,::-1];f=-f
    m.add(P,np.tile(f,(k,1)),uv,layer,col,T,0.,lit)
# the middle trunk: twisted like the bristlecones, forking into six arms that hold the bulb
y=np.linspace(-.3,DK+2.2,230);th=np.clip((y-DK)/2.2,0,1);r=RC*(1-.28*th)+.0*y
m.tube(np.c_[0*y,y,0*y],r,CHAIN,C['ivory'],36,reps=1.,vlen=15.,flute=.13,lit=.18)
BY,BH=75.6,8.4
for k in range(6):
    a=k*np.pi/3+.3;K=[pol(.75,a,DK+1.2),pol(1.45,a+.1,DK+2.8),pol(3.0,a+.3,DK+4.6),pol(4.15,a+.55,DK+7.2),pol(3.95,a+.8,DK+9.7),pol(3.0,a+1.0,DK+11.6),pol(2.5,a+1.1,DK+12.2)];u=np.linspace(0,1,34);m.tube(cr(K,33),.62*(1-u)**.8+.05,CHAIN,C['ivory'],[14][0],reps=1.,vlen=4.5,flute=.15,lit=.5)
    K=[pol(3.6,a+.42,DK+5.8),pol(4.3,a+.1,DK+7.4),pol(4.0,a-.15,DK+9.2),pol(3.1,a-.2,DK+10.6)];u=np.linspace(0,1,16);m.tube(cr(K,15),.22*(1-u)**.8+.03,ROPE,C['cream'],6,vlen=1.2,lit=.5)
# treads: split logs set into the trunk
n=int(round((DK-FY)/.2));da=(A1-A0)/n;rg=np.random.default_rng(6)
for k in range(n):
    a=A0+k*da;b=a+da*1.16;top=ry(a+da*.5)+.005;top=min(top,DK);th_=.17;ro=RO+.07*np.sin(k*2.3)+.04*np.sin(k*5.1);ri=RC-.25;col=W_[(k*7+k//5)%5]*rg.uniform(.9,1.08)
    pr=[(a+.012,top-th_),(a,top-.05),(a+.010,top),(b,top),(b,top-th_)];off=rg.uniform(0,1)
    for i in range(5):
        (p,yp),(q,yq)=pr[i],pr[(i+1)%5];Q=[pol(ri,p,yp),pol(ro,p,yp),pol(ro,q,yq),pol(ri,q,yq)];mid=(a+b)/2;c=pol(3.4,mid,top-th_/2);nn=np.mean(Q,0)-c;nn-=pol(1.,mid,0.)*(nn@pol(1.,mid,0.));uu=off+i*.13;w=.5*max(np.linalg.norm(Q[1]-Q[2]),.02);face(Q,col,nn,np.array([[uu,ri*.4+off],[uu,ro*.4+off],[uu+w,ro*.4+off],[uu+w,ri*.4+off]]))
    face([pol(ro,p,yp) for p,yp in pr],col*1.1,pol(1.,(a+b)/2,0.),np.array([[(p-a)/da*.3+.35,.5+(yp-top)*.8] for p,yp in pr]),END)
    if k%4==1 and k>3:
        K=[pol(RC-.1,a-.05,top-1.5),pol(2.7,a,top-1.05),pol(3.9,a+.03,top-.45),pol(RO-.1,a+.05,top-.2)];u=np.linspace(0,1,8);m.tube(cr(K,7),.15*(1-.55*u),ROPE,C['shell'],6,vlen=.8,lit=LI)
# rails: two stems twisted together, with a lattice of twigs like the net canopies
a=np.linspace(A0-.05,A1,int((A1-A0)*RO/.5));L_=[C['plum']*1.1,C['cream']*.9,C['rose']]
m.rope(pol(RO+.06,a,ry(a)-.16),.09,3,.085,1.9,ROPE,L_,5,.36,vlen=.7,lit=LI);m.rope(pol(RO+.02,a,ry(a)+1.0),.045,2,.055,.9,ROPE,[C['cream'],C['shell']],5,.22,vlen=.5,lit=LI)
def lattice(fp,n_):
    for k in range(n_):
        for sg in(0,1):
            u=np.linspace(0,1,4);q=fp((k+(u if sg else 1-u)*2-.5),u);m.tube(q,.026*(1+.3*np.sin(k*3.1)),ROPE,C['gold'] if sg else C['shell'],4,vlen=.5,lit=LI)
lattice(lambda s,u:pol(RO+.03+.05*np.sin(u*np.pi),np.clip(A0+s*da*1.5,A0-.05,A1),ry(np.clip(A0+s*da*1.5,A0-.05,A1))-.08+1.08*u),int(n/1.5))
def lamp(p,s=1.): m.lathe(np.array(p),[(.02,-.2*s),(.1*s,-.17*s),(.16*s,-.05*s),(.15*s,.07*s),(.07*s,.17*s),(.03,.2*s)],COIL,C['ivory'],8,2.,.3,glow=1.)
for k in range(8,n,12):
    aa=A0+k*da;m.tube(np.array([pol(RO+.02,aa,ry(aa)+.98),pol(RO+.16,aa,ry(aa)+1.3),pol(RO+.02,aa,ry(aa)+1.62),pol(RO-.14,aa,ry(aa)+1.56)]),.022,ROPE,C['plum'],4,vlen=.4,lit=LI);lamp(pol(RO-.14,aa,ry(aa)+1.34))
m.save('weave/stair_main.npz');print('stair',m.tris(),'steps',n,'turns %.2f'%TURN);MAIN=m
# deck
m=Mesh();RW=float(np.hypot(*surf(np.array([0.]),np.array([DK/TH]),-1.)[0][0][[0,2]]));RR=[1.6,5.15,7.3,9.5,11.7,13.9,RW+.15];NA=180;th=A1+np.arange(NA+1)*2*np.pi/NA;nop=int(round(OPEN/(2*np.pi/NA)));OPEN=nop*2*np.pi/NA;isop=lambda ring,j:ring==0 and j>=NA-nop
for q in range(6):
    step=[6,4,3,3,2,2][q];r0,r1=RR[q],RR[q+1]
    for j in range(0,NA,step):
        js=[i for i in range(j,j+step) if not isop(q,i)]
        if not js:continue
        a0,a1=th[js[0]],th[js[-1]+1];A_=np.linspace(a0,a1,len(js)+1);col=W_[(j//step*3+q*2+(j*7)//11)%5]*rg.uniform(.88,1.08);o_=rg.uniform(0,1,2);U=lambda r,a:np.array([(a-a0)*(r0+r1)/2*.35+o_[0],r*.36+o_[1]])
        for c0,c1 in zip(A_[:-1],A_[1:]):
            g=.0 if c0>a0 else .0;Q=[(r0,c0),(r1,c0),(r1,c1),(r0,c1)];face([pol(r,a,DK) for r,a in Q],col,np.array([0,1,0]),np.array([U(r,a) for r,a in Q]));face([pol(r,a,DK-.28) for r,a in Q],col*.6,np.array([0,-1,0]),np.array([U(r,a) for r,a in Q]),lit=.3)
def curb(P,nrm): 
    for p,q in zip(P[:-1],P[1:]): f=p+[0,-.28,0];h=q+[0,-.28,0];face([p,q,h,f],C['gold']*.8,nrm(p),np.array([[0,0],[0,np.linalg.norm(q-p)*.4],[.14,np.linalg.norm(q-p)*.4],[.14,0]]))
ao=np.linspace(A1-OPEN,A1,nop+1);curb(pol(5.15,ao,DK),lambda p:-p*[1,0,1]);e0=A1-OPEN;er=np.linspace(1.6,5.15,5);tan=np.array([-np.sin(e0),0,np.cos(e0)]);curb(pol(er,e0,DK),lambda p:tan)
m.rope(pol(5.22,ao,DK+1.05),.05,2,.06,.9,ROPE,[C['cream'],C['shell']],5,.2,vlen=.5,lit=LI);e2=e0-.02;m.rope(pol(np.linspace(1.9,5.22,14),e2,DK+1.05),.05,2,.06,.9,ROPE,[C['cream'],C['shell']],5,.2,vlen=.5,lit=LI)
lattice(lambda s,u:pol(5.22,np.clip(A1-OPEN+s*.066,A1-OPEN,A1),DK+1.05*u),int(OPEN/.066));lattice(lambda s,u:pol(np.clip(1.95+s*.34,1.95,5.22),e2,DK+1.05*u),9)
for aa,rr in((A1,5.22),(e2,5.22)): m.tube(np.array([pol(rr,aa,DK-.3),pol(rr,aa,DK+.6),pol(rr,aa,DK+1.3)]),[.13,.1,.08],CHAIN,C['ivory'],8,vlen=1.6,cap=True,lit=LI);lamp(pol(rr,aa,DK+1.5),1.15)
# arms that grow in from the wall and carry the deck
for i in range(11):
    a=d0+(i+.5)*SP;p=lambda y,o,da_=0.:surf(np.array([a+da_]),np.array([y/TH]),-1.+o)[0][0]
    K=[p(50,.35),p(55,-.05),p(60,-.55),p(64.5,-1.9),pol(11.2,a+.05,68.6),pol(8.4,a+.1,70.2),pol(6.2,a+.1,DK-.35)];u=np.linspace(0,1,26);m.tube(cr(K,25),.5*(1-.72*u)*(.12+.88*np.clip(u/.22,0,1)**.7),CHAIN,C['ivory'],12,reps=1.,vlen=4.5,flute=.15,lit=.35)
    for sg in(-1,1): K=[p(62.5,-1.2),pol(12.9,a+sg*.09,67.5),pol(12.3,a+sg*.2,69.6),pol(11.2,a+sg*.26,DK-.3)];u=np.linspace(0,1,12);m.tube(cr(K,11),.26*(1-.6*u),ROPE,C['shell'],7,vlen=1.2,lit=.35)
# window sills, the thickness of the wall
aw=np.linspace(0,2*np.pi,133)
for y_,s_ in((W0,1),(W1,-1)):
    o=surf(aw,np.full(133,y_/TH),.12)[0];q=surf(aw,np.full(133,y_/TH),-1.1)[0];o[:,1]=q[:,1]=y_+.02*s_
    for j in range(132): v=aw[j:j+2]*14*.36;face([q[j],o[j],o[j+1],q[j+1]],W_[(j//4)%2]*.95,np.array([0,s_,0]),np.array([[0,v[0]],[.45,v[0]],[.45,v[1]],[0,v[1]]]),lit=.3)
    m.rope(q[:-1]+[0,.02*s_,0],.08,3,.08,1.5,ROPE,L_,5,.5,closed=True,vlen=.7,lit=.3)
# seats round the deck: log slices
for k in range(16):
    a=k*2*np.pi/16+.1;s_=.5+.08*np.sin(k*2.7);c=pol(12.6+.9*np.sin(k*4.1),a,DK);m.lathe(c,[(s_*1.03,0),(s_,.2),(s_*1.02,.43)],COIL,W_[k%5]*.6,14,2.,.9,lit=LI);m.disc(c+[0,.43,0],s_*1.02,W_[(k+2)%5],lit=LI)
m.save('weave/stair_deck.npz');print('deck',m.tris(),'wall r %.2f'%RW)
# leaves at the bulb's foot
g=Mesh()
for k in range(6): a=k*np.pi/3+.9;tuft(g,pol(1.9,a,DK+3.6),[np.cos(a),.8,np.sin(a)],.9,'sage' if k%2 else 'red',k)
g.save('weave/stair_leaf.npz')
# the bulb
g=Mesh();pt=np.array([(0,.35),(.05,1.2),(.14,2.35),(.27,3.15),(.40,3.35),(.54,3.0),(.67,2.2),(.78,1.3),(.88,.62),(.96,.22),(1,.02)]);from scipy.interpolate import PchipInterpolator as PI
t=np.linspace(0,1,49);A_=np.linspace(0,2*np.pi,97);f=PI(*pt.T)(t)[:,None]*(1-.06*(1-np.abs(np.cos(5*(A_[None]+t[:,None]*.9)))**.6)*np.sin(np.pi*t)[:,None]);V=np.stack([np.cos(A_)*f,np.broadcast_to(BY+BH*t[:,None],f.shape),np.sin(A_)*f],-1)
du=np.gradient(V,axis=1);e_=(V[:,1]-V[:,-2])/2;du[:,0]=e_;du[:,-1]=e_;Nn=np.cross(np.gradient(V,axis=0),du);Nn*=np.sign((Nn*(V-[0,BY+BH/2,0])).sum());Nn=nz(Nn);i,j=np.mgrid[0:48,0:96];q=(i*97+j).ravel();T=np.r_[np.c_[q,q+97,q+1],np.c_[q+1,q+97,q+98]];X=V.reshape(-1,3);fn=np.cross(X[T[:,1]]-X[T[:,0]],X[T[:,2]]-X[T[:,0]])
if (fn*Nn.reshape(-1,3)[T[:,0]]).sum()<0:T=T[:,::-1]
g.add(X,Nn.reshape(-1,3),np.stack(np.broadcast_arrays(A_[None]/(2*np.pi),t[:,None]),-1).reshape(-1,2),0,[1,1,1],T);g.save('weave/stair_bulb.npz');print('bulb',g.tris())
from PIL import Image
from scipy import ndimage as nd
N_=1024;yy,xx=np.mgrid[0:N_,0:N_]/N_;v=1-yy;r_=np.random.default_rng(2);w=nd.gaussian_filter(r_.standard_normal((N_,N_)),(40,12),mode=('nearest','wrap'));w/=w.std();ve=np.zeros((N_,N_))
for k,(nn_,wd,am) in enumerate(((10,.05,.55),(40,.09,.3))): ph=xx*nn_+.9*nn_/(2*np.pi)*v+.10*w*(1+k);ve=np.maximum(ve,am*np.exp(-((ph%1-.5)/wd)**2))
ph=v*46+3.2*np.abs((xx*10+.9*10/(2*np.pi)*v)%1-.5)*2+.35*w;ve=np.maximum(ve,.20*np.exp(-((ph%1-.5)/.11)**2));g_=np.stack([np.interp(v,[0,.2,.45,.8,1],c) for c in([.95,1,1,1,1],[.55,.80,.93,.80,.55],[.22,.42,.62,.40,.22])],-1);im_=g_*(1-ve[...,None]*np.array([.25,.5,.75]))*(.94+.04*w[...,None]);Image.fromarray((np.clip(im_,0,1)*255).astype('u1')).save('weave/LanternBulb.png')
# ---- colliders: plain, smooth surfaces ----
def col(name,quads): 
    P=np.array([p for q in quads for p in q],float);n_=len(quads);b=np.arange(n_)[:,None]*4;T=np.concatenate([b+[0,1,2],b+[0,2,3]]);g=Mesh();g.add(P,np.tile([0,1.,0],(len(P),1)),np.zeros((len(P),2)),0,[1,1,1],T);g.save(f'weave/{name}.npz');print(name,g.tris())
def q_(Q,n): Q=[np.asarray(p,float) for p in Q];return Q if np.cross(Q[1]-Q[0],Q[2]-Q[0])@n>0 else Q[::-1]
R=[];aa=np.linspace(A0-.14,A1,int((A1-A0)/np.radians(4)));yy=np.where(aa<A0,FY-.35,ry(aa));yy=ry(aa)
for a,b,ya,yb in zip(aa[:-1],aa[1:],yy[:-1],yy[1:]): R.append(q_([pol(RC-.2,a,ya),pol(RO+.1,a,ya),pol(RO+.1,b,yb),pol(RC-.2,b,yb)],np.array([0,1,0])));R.append(q_([pol(RC-.2,a,ya-.24),pol(RO+.1,a,ya-.24),pol(RO+.1,b,yb-.24),pol(RC-.2,b,yb-.24)],np.array([0,-1,0])))
for q in range(6):
    for j in range(0,NA,3 if q else 1):
        if isop(q,j):continue
        a,b=th[j],th[min(j+(3 if q else 1),NA)];R.append(q_([pol(RR[q],a,DK),pol(RR[q+1],a,DK),pol(RR[q+1],b,DK),pol(RR[q],b,DK)],np.array([0,1,0])));R.append(q_([pol(RR[q],a,DK-.28),pol(RR[q+1],a,DK-.28),pol(RR[q+1],b,DK-.28),pol(RR[q],b,DK-.28)],np.array([0,-1,0])))
col('stair_colwalk',R)
R=[];both=lambda Q,n:R.extend([q_(Q,n),q_(Q,-n)])
for a,b in zip(aa[:-1],aa[1:]):
    if a<A0-.02:continue
    both([pol(RO,a,ry(a)-.24),pol(RO,b,ry(b)-.24),pol(RO,b,ry(b)+1.35),pol(RO,a,ry(a)+1.35)],pol(1.,a,0.))
for a,b in zip(ao[:-1],ao[1:]): both([pol(5.2,a,DK-.28),pol(5.2,b,DK-.28),pol(5.2,b,DK+1.35),pol(5.2,a,DK+1.35)],pol(1.,a,0.))
both([pol(1.6,e2,DK-.28),pol(5.2,e2,DK-.28),pol(5.2,e2,DK+1.35),pol(1.6,e2,DK+1.35)],tan)
cc=np.linspace(0,2*np.pi,33)
for a,b in zip(cc[:-1],cc[1:]): R.append(q_([pol(RC+.03,a,0.),pol(RC+.03,b,0.),pol(RC+.03,b,DK+3.),pol(RC+.03,a,DK+3.)],pol(1.,a,0.)))
cc=np.linspace(0,2*np.pi,61)
for a,b in zip(cc[:-1],cc[1:]): R.append(q_([pol(RW-.1,a,DK-.2),pol(RW-.1,b,DK-.2),pol(RW-.1,b,DK+9.),pol(RW-.1,a,DK+9.)],-pol(1.,a,0.)))
col('stair_colrail',R);json.dump(dict(A0=float(A0),A1=float(A1),FY=float(FY),RISE=RISE,DK=DK,OPEN=float(OPEN),RW=RW),open('weave/stair.json','w'))
