# The glowing bulb in the lantern's middle, shaped like the lantern itself, with the spiral stair wound round it, the deck with its windows, and the smooth colliders for all of them. Local to the lantern.
import sys;sys.path[:0]=['weave']
from lantern import *
import numpy as np
RISE=11.;WD=3.05;BT=83.;BS=.25;FY=FL+.005;TURN=(DK-FY)/RISE;A0=d0+.25;A1=A0+TURN*2*np.pi;OPEN=np.radians(108)
ry=lambda a:FY+(a-A0)/(2*np.pi)*RISE
BB=.5;bt=lambda y:np.clip((np.asarray(y,float)-FL)/(BT-FL),0,1);BR=lambda y:rad(bt(y))*(BS+(BB-BS)*sm(.36,.66,bt(y)))      # the bulb: the lantern's own outline, a quarter of its width at the neck and half of it at the belly
RI=lambda a:BR(np.minimum(ry(a),DK));RO=lambda a:RI(a)+WD                       # inner and outer edge of the stair
pol=lambda r,a,y:np.stack(np.broadcast_arrays(np.cos(a)*r,y,np.sin(a)*r),-1)
W_=[C['gold'],C['coral'],C['ivory']*.92,C['rose']*1.25,C['gold']*.85]
m=Mesh();LI=.3;LIT=[.62,.34,.34,.62]                             # how much of the bulb's light each end of a tread gets
def face(P,col,n=None,uv=None,layer=PLANK,lit=LI):
    P=np.asarray(P,float);k=len(P);f=np.cross(P[1]-P[0],P[2]-P[0]);f=nz(f);T=np.array([[0,i,i+1] for i in range(1,k-1)])
    if n is not None and f@n<0:T=T[:,::-1];f=-f
    m.add(P,np.tile(f,(k,1)),uv,layer,col,T,0.,lit)
# six stems, twisted like the bristlecones, climb the bulb, hold it and meet above it
ribA=lambda k,y:k*np.pi/3+.3-1.15*2*np.pi*(y-FL)/(BT-FL)
FK=lambda y:np.pi/6*sm(32,50,y)                                                 # six more part from them where the bulb swells
for k in range(6):
    y=np.linspace(31,BT+.3,92);a=ribA(k,y)+FK(y);m.tube(pol(BR(y)+.06,a,y),.25*np.clip((y-30)/7,.5,1)*np.clip((BT+2.2-y)/9,.2,1),CHAIN,C['ivory'],10,reps=1.,vlen=3.6,flute=.15,lit=.55)
    y=np.r_[np.linspace(-.5,FL+4,12)[:-1],np.linspace(FL+4,DK,90)[:-1],np.linspace(DK,BT+.5,34)];a=ribA(k,y);foot=np.clip((FL+2.6-y)/3.1,0,1);w=.33-.10*np.clip(y/BT,0,1)+.22*foot**1.5;w=w*np.clip((BT+2.2-y)/9,.25,1);P=pol(BR(y)+.10+.55*foot**2,a,y);P[-1]=[0,BT+1.0,0];m.tube(P,w,CHAIN,C["ivory"],12,reps=1.,vlen=4.2,flute=.15,lit=np.where(y<DK,.55,.6))
    for j in range(3):                                                       # thinner shoots that cross from stem to stem
        y0=12+k*3.1+j*21;y=np.linspace(y0,y0+9,16);q=(y-y0)/9;a=ribA(k,y)+np.pi/3*(q*q*(3-2*q))*(1 if (k+j)%2 else -1);m.tube(pol(BR(y)+.03,a,y),.10*(1-.45*q),ROPE,C['shell'],7,vlen=1.2,lit=.6)
m.lathe([0,BT-.15,0],[(.55,0),(.62,.25),(.45,.6),(.5,.85),(.2,1.25),(.03,1.7)],COIL,C['gold'],14,3.,.6,lit=.5)
# two ropes wound round the bulb: one under the treads' inner ends, one for the feet of their brackets
a=np.linspace(A0+.5,A1,900);m.rope(pol(RI(a)+.05,a,ry(a)-.20),.06,3,.075,1.2,ROPE,[C['plum']*1.2,C['shell'],C['cream']*.9],5,.3,vlen=.6,lit=.6)
a=np.linspace(A0+1.2,A1,900);m.rope(pol(BR(ry(a)-1.5)+.03,a,ry(a)-1.5),.04,2,.05,1.,ROPE,[C["cream"],C["shell"]],4,.5,vlen=.5,lit=.6)
# treads: split logs set into the trunk
n=int(round((DK-FY)/.2));da=(A1-A0)/n;rg=np.random.default_rng(6)
for k in range(n):
    nb=max(1,int(round(da*(RI(A0+k*da)+WD*.6)/.45)))
    for kb in range(nb):
        a=A0+k*da+da*kb/nb;b=a+da*(1.16/nb if nb==1 else (1/nb-.004 if kb<nb-1 else 1/nb+.12));ac=A0+(k+.5)*da
        top=ry(ac)+.005;top=min(top,DK);th_=.17;ro=RO(a)+.07*np.sin(k*2.3)+.04*np.sin(k*5.1);ri=RI(a)-.12;col=W_[(k*7+k//5+kb*2)%5]*rg.uniform(.9,1.08)
        pr=[(a+.012,top-th_),(a,top-.05),(a+.010,top),(b,top),(b,top-th_)];off=rg.uniform(0,1)
        for i in range(5):
            (p,yp),(q,yq)=pr[i],pr[(i+1)%5];Q=[pol(ri,p,yp),pol(ro,p,yp),pol(ro,q,yq),pol(ri,q,yq)];mid=(a+b)/2;c=pol((ri+ro)/2,mid,top-th_/2);nn=np.mean(Q,0)-c;nn-=pol(1.,mid,0.)*(nn@pol(1.,mid,0.));uu=off+i*.13;w=.5*max(np.linalg.norm(Q[1]-Q[2]),.02);face(Q,col,nn,np.array([[uu,ri*.4+off],[uu,ro*.4+off],[uu+w,ro*.4+off],[uu+w,ri*.4+off]]),lit=LIT)
        face([pol(ro,p,yp) for p,yp in pr],col*1.1,pol(1.,(a+b)/2,0.),np.array([[(p-a)/da*.3+.35,.5+(yp-top)*.8] for p,yp in pr]),END)
    a=A0+k*da
    if k%4==1 and k>3:
        b0=float(BR(top-1.5));i0=float(RI(a));K=[pol(b0-.05,a-.03,top-1.5),pol(i0+.8,a,top-1.05),pol(i0+1.95,a+.02,top-.45),pol(i0+WD-.1,a+.03,top-.2)];u=np.linspace(0,1,8);m.tube(cr(K,7),.15*(1-.55*u),ROPE,C['shell'],6,vlen=.8,lit=LI)
# rails: two stems twisted together, with a lattice of twigs like the net canopies
a=np.linspace(A0-.05,A1,900);L_=[C['plum']*1.1,C['cream']*.9,C['rose']]
m.rope(pol(RO(a)+.06,a,ry(a)-.16),.09,3,.085,1.9,ROPE,L_,4,.5,vlen=.7,lit=LI);m.rope(pol(RO(a)+.02,a,ry(a)+1.0),.045,2,.055,.9,ROPE,[C['cream'],C['shell']],5,.22,vlen=.5,lit=LI)
def lattice(fp,n_):
    for k in range(n_):
        for sg in(0,1):
            u=np.linspace(0,1,4);q=fp((k+(u if sg else 1-u)*2-.5),u);m.tube(q,.026*(1+.3*np.sin(k*3.1)),ROPE,C['gold'] if sg else C['shell'],4,vlen=.5,lit=LI)
as_=np.linspace(A0-.05,A1,3000);ls_=np.r_[0,np.cumsum(RO(as_[1:])*np.diff(as_))];LQ=.62;cl=lambda s:np.interp(s*LQ,ls_,as_);lattice(lambda s,u:pol(RO(cl(s))+.03+.05*np.sin(u*np.pi),cl(s),ry(cl(s))-.08+1.08*u),int(ls_[-1]/LQ))
def lamp(p,s=1.): m.lathe(np.array(p),[(.02,-.2*s),(.1*s,-.17*s),(.16*s,-.05*s),(.15*s,.07*s),(.07*s,.17*s),(.03,.2*s)],COIL,C['ivory'],8,2.,.3,glow=1.)
for k in range(8,n,12):
    aa=A0+k*da;q=float(RO(aa));m.tube(np.array([pol(q+.02,aa,ry(aa)+.98),pol(q+.16,aa,ry(aa)+1.3),pol(q+.02,aa,ry(aa)+1.62),pol(q-.14,aa,ry(aa)+1.56)]),.022,ROPE,C['plum'],4,vlen=.4,lit=LI);lamp(pol(q-.14,aa,ry(aa)+1.34))
m.save('weave/stair_main.npz');print('stair',m.tris(),'steps',n,'turns %.2f'%TURN);MAIN=m
# deck
m=Mesh();RW=float(np.hypot(*surf(np.array([0.]),np.array([DK/TH]),-1.)[0][0][[0,2]]));BD=float(BR(DK));RR=[BD-.12,None,12.9,14.6,RW+.15];NR_=len(RR)-1;NA=180;th=A1+np.arange(NA+1)*2*np.pi/NA;nop=int(round(OPEN/(2*np.pi/NA)));OPEN=nop*2*np.pi/NA;isop=lambda ring,j:ring==0 and j>=NA-nop
def edge(a):                                                                   # the stairwell's rim follows the stair below it, then eases back round the bulb
    a=(np.asarray(a,float)-A1)%(2*np.pi);e=float(RO(A1-OPEN))+.15;f=float(RO(A1))+.15;full=2*np.pi-OPEN;return np.where(a<=full,f+(e-f)*a/full,RO(A1-2*np.pi+a)+.15)
ER=lambda q,a:edge(np.where(np.abs(a-A1-2*np.pi)<1e-6,A1-1e-9,a)) if q==1 else np.broadcast_to(RR[q],np.shape(a))
for q in range(NR_):
    step=2;r0,r1=[float(np.mean(ER(i,th))) for i in(q,q+1)]
    for j in range(0,NA,step):
        js=[i for i in range(j,j+step) if not isop(q,i)]
        if not js:continue
        a0,a1=th[js[0]],th[js[-1]+1];A_=np.linspace(a0,a1,len(js)+1);col=W_[(j//step*3+q*2+(j*7)//11)%5]*rg.uniform(.88,1.08);o_=rg.uniform(0,1,2);U=lambda r,a:np.array([(a-a0)*(r0+r1)/2*.35+o_[0],r*.36+o_[1]])
        for c0,c1 in zip(A_[:-1],A_[1:]):
            g=.0 if c0>a0 else .0;Q=[(float(ER(i,c)),c) for i,c in((q,c0),(q+1,c0),(q+1,c1),(q,c1))];face([pol(r,a,DK) for r,a in Q],col,np.array([0,1,0]),np.array([U(r,a) for r,a in Q]));face([pol(r,a,DK-.28) for r,a in Q],col*.6,np.array([0,-1,0]),np.array([U(r,a) for r,a in Q]),lit=.3)
def curb(P,nrm): 
    for p,q in zip(P[:-1],P[1:]): f=p+[0,-.28,0];h=q+[0,-.28,0];face([p,q,h,f],C['gold']*.8,nrm(p),np.array([[0,0],[0,np.linalg.norm(q-p)*.4],[.14,np.linalg.norm(q-p)*.4],[.14,0]]))
ao=np.linspace(A1-OPEN,A1,nop+1);ao[-1]-=1e-9;curb(pol(edge(ao),ao,DK),lambda p:-p*[1,0,1]);e0=A1-OPEN;E0=float(edge(e0));er=np.linspace(BD-.12,E0,5);tan=np.array([-np.sin(e0),0,np.cos(e0)]);curb(pol(er,e0,DK),lambda p:tan)
m.rope(pol(edge(ao)+.07,ao,DK+1.05),.05,2,.06,.9,ROPE,[C['cream'],C['shell']],5,.2,vlen=.5,lit=LI);e2=e0-.02;m.rope(pol(np.linspace(BD+.05,E0+.07,14),e2,DK+1.05),.05,2,.06,.9,ROPE,[C['cream'],C['shell']],5,.2,vlen=.5,lit=LI)
ce=lambda s:np.clip(A1-OPEN+s*.055,A1-OPEN,A1-1e-9);lattice(lambda s,u:pol(edge(ce(s))+.07,ce(s),DK+1.05*u),int(OPEN/.055));lattice(lambda s,u:pol(np.clip(BD+.1+s*.34,BD+.1,E0+.07),e2,DK+1.05*u),9)
ac=np.linspace(0,2*np.pi,61)[:-1];m.rope(pol(BD+.06,ac,DK+.05),.07,3,.075,1.1,ROPE,[C['plum']*1.2,C['shell'],C['cream']*.9],5,.3,closed=True,vlen=.6,lit=.55)
for aa,rr in((A1,float(edge(A1-1e-9))+.07),(e2,E0+.07)): m.tube(np.array([pol(rr,aa,DK-.3),pol(rr,aa,DK+.6),pol(rr,aa,DK+1.3)]),[.13,.1,.08],CHAIN,C['ivory'],8,vlen=1.6,cap=True,lit=LI);lamp(pol(rr,aa,DK+1.5),1.15)
# arms that grow in from the wall and carry the deck
for i in range(11):
    a=d0+(i+.5)*SP;p=lambda y,o,da_=0.:surf(np.array([a+da_]),np.array([y/TH]),-1.+o)[0][0]
    K=[p(50,.35),p(55,-.05),p(60,-.45),p(64.5,-1.2),pol(14.3,a+.04,68.6),pol(12.8,a+.07,70.1),pol(11.75,a+.08,DK-.33)];u=np.linspace(0,1,26);m.tube(cr(K,25),.5*(1-.72*u)*(.12+.88*np.clip(u/.22,0,1)**.7),CHAIN,C['ivory'],12,reps=1.,vlen=4.5,flute=.15,lit=.35)
    for sg in(-1,1): K=[p(62.5,-.8),pol(14.7,a+sg*.09,67.5),pol(14.0,a+sg*.17,69.6),pol(13.1,a+sg*.21,DK-.3)];u=np.linspace(0,1,12);m.tube(cr(K,11),.26*(1-.6*u),ROPE,C['shell'],7,vlen=1.2,lit=.35)
# window sills, the thickness of the wall
aw=np.linspace(0,2*np.pi,133)
for y_,s_ in((W0,1),(W1,-1)):
    o=surf(aw,np.full(133,y_/TH),.12)[0];q=surf(aw,np.full(133,y_/TH),-1.1)[0];o[:,1]=q[:,1]=y_+.02*s_
    for j in range(132): v=aw[j:j+2]*14*.36;face([q[j],o[j],o[j+1],q[j+1]],W_[(j//4)%2]*.95,np.array([0,s_,0]),np.array([[0,v[0]],[.45,v[0]],[.45,v[1]],[0,v[1]]]),lit=.3)
    m.rope(q[:-1]+[0,.02*s_,0],.08,3,.08,1.5,ROPE,L_,5,.5,closed=True,vlen=.7,lit=.3)
# seats round the deck: log slices
for k in range(16):
    a=k*2*np.pi/16+.1;s_=.5+.08*np.sin(k*2.7);c=pol(14.1+.5*np.sin(k*4.1),a,DK);m.lathe(c,[(s_*1.03,0),(s_,.2),(s_*1.02,.43)],COIL,W_[k%5]*.6,14,2.,.9,lit=LI);m.disc(c+[0,.43,0],s_*1.02,W_[(k+2)%5],lit=LI)
m.save('weave/stair_deck.npz');print('deck',m.tris(),'wall r %.2f'%RW)
# a crown of leaves where the stems meet, and a few shoots down the stems
g=Mesh();tuft(g,[0,BT+1.2,0],[0,1,0],1.15,'red',1)
for k in range(5): a=k*2*np.pi/5+.3;tuft(g,pol(.45,a,BT+.75),[np.cos(a),.7,np.sin(a)],.8,'sage' if k%2 else 'red',k)
for k in range(6): y=DK+3.2+1.7*(k%3);a=ribA(k,y);tuft(g,pol(float(BR(y))+.32,a,y),[np.cos(a),.5,np.sin(a)],.42,('sage','red','olive')[k%3],k+7)
g.save('weave/stair_leaf.npz')
# the bulb: ribbed silk, drawn in a little between its ten seams
g=Mesh();ny,na=132,96;y=np.r_[np.linspace(FL-1.6,DK-8,84)[:-1],np.linspace(DK-8,BT,ny-83)];t=(y-FL)/(BT-FL);A_=np.linspace(0,2*np.pi,na+1);f=BR(y)[:,None]*(1-.035*(1-np.abs(np.cos(5*(A_[None]+t[:,None]*1.4)))**.6));V=np.stack([np.cos(A_)*f,np.broadcast_to(y[:,None],f.shape),np.sin(A_)*f],-1)
du=np.gradient(V,axis=1);e_=(V[:,1]-V[:,-2])/2;du[:,0]=e_;du[:,-1]=e_;Nn=np.cross(np.gradient(V,axis=0),du);Nn*=np.sign((Nn*(V*[1,0,1])).sum());Nn=nz(Nn);i,j=np.mgrid[0:len(y)-1,0:na];w_=na+1;q=(i*w_+j).ravel();T=np.r_[np.c_[q,q+w_,q+1],np.c_[q+1,q+w_,q+w_+1]];X=V.reshape(-1,3);fn=np.cross(X[T[:,1]]-X[T[:,0]],X[T[:,2]]-X[T[:,0]])
if (fn*Nn.reshape(-1,3)[T[:,0]]).sum()<0:T=T[:,::-1]
g.add(X,Nn.reshape(-1,3),np.stack(np.broadcast_arrays(A_[None]/(2*np.pi),np.clip(t,0,1)[:,None]),-1).reshape(-1,2),0,[1,1,1],T);g.save('weave/stair_bulb.npz');print('bulb',g.tris())
from PIL import Image
from scipy import ndimage as nd
# its picture: light strongest along the middle, seams, fine hoops, and the shadows of stems, shoots, treads and ropes against the silk
NX,NY=2048,4096;yy,xx=np.mgrid[0:NY,0:NX];v=1-(yy+.5)/NY;xx=(xx+.5)/NX;Y=FL+v*(BT-FL);r_=np.random.default_rng(2);w=nd.gaussian_filter(r_.standard_normal((NY,NX)),(60,28),mode=('nearest','wrap'));w/=w.std();R_=BR(Y[:,0])[:,None]
per=lambda d:((d+np.pi)%(2*np.pi)-np.pi)*R_                                    # angle apart -> metres along the silk
ph=xx*10+1.4*10/(2*np.pi)*v;ve=.40*np.exp(-((ph%1-.5)*2*np.pi/10*R_/.05)**2);hp=Y/.42+1.1*np.abs(ph%1-.5)*2+.12*w;ve=np.maximum(ve,.20*np.exp(-((hp%1-.5)*.42/.035)**2))
sh=np.zeros_like(v);TA=xx*2*np.pi
for k in range(6):
    d=np.abs(per(TA-ribA(k,Y)));sh=np.maximum(sh,.62*np.exp(-(np.maximum(d-.16,0)/.30)**1.3));d=np.abs(per(TA-ribA(k,Y)-FK(Y)));sh=np.maximum(sh,(Y>31)*.58*np.exp(-(np.maximum(d-.12,0)/.28)**1.3))
k=np.round((Y-(FY+((TA-A0)%(2*np.pi))/(2*np.pi)*RISE))/RISE);dy=Y-(FY+((TA-A0)%(2*np.pi))/(2*np.pi)*RISE)-k*RISE;on=(Y<DK+.4)&(Y>FY-.3);sh=np.maximum(sh,on*.55*np.exp(-(np.maximum(np.abs(dy+.1)-.12,0)/.28)**1.2));sh=np.maximum(sh,on*.35*np.exp(-(np.abs(dy+1.5)/.14)**1.5));sh=np.maximum(sh,.5*np.exp(-(np.abs(Y-DK)/.25)**1.3))
g_=np.stack([np.interp(v,[0,.06,.3,.6,.86,.95,1],c) for c in([.92,1,1,1,1,1,.95],[.52,.70,.82,.88,.90,.78,.55],[.22,.34,.50,.58,.60,.42,.22])],-1);im_=g_*(1-ve[...,None]*np.array([.25,.5,.75]))*(1-sh[...,None]*np.array([.62,.80,.92]))*(.94+.04*w[...,None]);Image.fromarray((np.clip(im_,0,1)*255).astype('u1')).save('weave/LanternBulb.png')
# ---- colliders: plain, smooth surfaces ----
def col(name,quads): 
    P=np.array([p for q in quads for p in q],float);n_=len(quads);b=np.arange(n_)[:,None]*4;T=np.concatenate([b+[0,1,2],b+[0,2,3]]);g=Mesh();g.add(P,np.tile([0,1.,0],(len(P),1)),np.zeros((len(P),2)),0,[1,1,1],T);g.save(f'weave/{name}.npz');print(name,g.tris())
def q_(Q,n): Q=[np.asarray(p,float) for p in Q];return Q if np.cross(Q[1]-Q[0],Q[2]-Q[0])@n>0 else Q[::-1]
R=[];aa=np.linspace(A0-.14,A1,int((A1-A0)/np.radians(4)));yy=np.where(aa<A0,FY-.35,ry(aa));yy=ry(aa)
for a,b,ya,yb in zip(aa[:-1],aa[1:],yy[:-1],yy[1:]): R.append(q_([pol(RI(a)-.2,a,ya),pol(RO(a)+.1,a,ya),pol(RO(b)+.1,b,yb),pol(RI(b)-.2,b,yb)],np.array([0,1,0])));R.append(q_([pol(RI(a)-.2,a,ya-.24),pol(RO(a)+.1,a,ya-.24),pol(RO(b)+.1,b,yb-.24),pol(RI(b)-.2,b,yb-.24)],np.array([0,-1,0])))
for q in range(NR_):
    for j in range(0,NA,3 if q>1 else 1):
        if isop(q,j):continue
        a,b=th[j],th[min(j+(3 if q>1 else 1),NA)];R.append(q_([pol(float(ER(q,a)),a,DK),pol(float(ER(q+1,a)),a,DK),pol(float(ER(q+1,b)),b,DK),pol(float(ER(q,b)),b,DK)],np.array([0,1,0])));R.append(q_([pol(float(ER(q,a)),a,DK-.28),pol(float(ER(q+1,a)),a,DK-.28),pol(float(ER(q+1,b)),b,DK-.28),pol(float(ER(q,b)),b,DK-.28)],np.array([0,-1,0])))
col('stair_colwalk',R)
R=[];both=lambda Q,n:R.extend([q_(Q,n),q_(Q,-n)])
for a,b in zip(aa[:-1],aa[1:]):
    if a<A0-.02:continue
    both([pol(RO(a),a,ry(a)-.24),pol(RO(b),b,ry(b)-.24),pol(RO(b),b,ry(b)+1.35),pol(RO(a),a,ry(a)+1.35)],pol(1.,a,0.))
for a,b in zip(ao[:-1],ao[1:]): both([pol(edge(a)+.05,a,DK-.28),pol(edge(b)+.05,b,DK-.28),pol(edge(b)+.05,b,DK+1.35),pol(edge(a)+.05,a,DK+1.35)],pol(1.,a,0.))
both([pol(BD-.1,e2,DK-.28),pol(E0+.05,e2,DK-.28),pol(E0+.05,e2,DK+1.35),pol(BD-.1,e2,DK+1.35)],tan)
cc=np.linspace(0,2*np.pi,33)
yc=np.r_[0,np.linspace(FL,DK+4,38)]
for y0,y1 in zip(yc[:-1],yc[1:]):
    for a,b in zip(cc[:-1],cc[1:]): r0,r1=float(BR(y0))+.16,float(BR(y1))+.16;R.append(q_([pol(r0,a,y0),pol(r0,b,y0),pol(r1,b,y1),pol(r1,a,y1)],pol(1.,a,0.)))
cc=np.linspace(0,2*np.pi,61)
for a,b in zip(cc[:-1],cc[1:]): R.append(q_([pol(RW-.1,a,DK-.2),pol(RW-.1,b,DK-.2),pol(RW-.1,b,DK+9.),pol(RW-.1,a,DK+9.)],-pol(1.,a,0.)))
col('stair_colrail',R);json.dump(dict(A0=float(A0),A1=float(A1),FY=float(FY),RISE=RISE,DK=DK,OPEN=float(OPEN),RW=RW,WD=WD,BT=BT,BS=BS,BB=BB,R=[round(float(x),2) for x in BR(np.linspace(FL,BT,13))],belly=float(BR(np.linspace(FL,BT,400)).max()),edge=[float(edge(A1-OPEN)),float(edge(A1-1e-9))]),open('weave/stair.json','w'))
