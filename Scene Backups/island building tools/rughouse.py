from common import *
import lived
import pads
X0,Z0_,FACE,Y0=pads.RUG;b=Build('RugHouse',X0,Z0_,FACE,Y0)
g0=lambda x,z:(lambda w:ground0(*w))(b.w(np.ravel(x),np.ravel(z))).reshape(np.shape(x))-Y0
W,H_,D=7.4,6.6,10.2
pw=lambda s,p:np.sign(s)*np.abs(s)**p
def E(a,o=0.):                                                               # the mouth: where the rug lifts. a 0..pi
    y=pw(np.sin(a),.78)*(H_+o);return np.stack([np.cos(a)*(W+o)*(1+.05*np.sin(a)),y,1.15-1.9*(y/H_)**1.4],-1)
def sheet(a,s):
    """the rug carried up over the house and back down onto the hill"""
    a,s=np.broadcast_arrays(a,s);P0=E(a,.55);c,n=np.cos(a),np.sin(a)
    O=np.stack([c*17.5,0*c,3.2-19.5*n],-1);O[...,1]=g0(O[...,0],O[...,2])-.12
    P1=P0+np.stack([c*2.2,.35+1.05*n,-3.4*n-.5*(1-n)],-1);P2=O*.62+P0*.38;P2[...,1]=np.maximum(g0(P2[...,0],P2[...,2])+.5+.9*n,O[...,1]+.25)
    t=s[...,None];P=P0*(1-t)**3+3*P1*t*(1-t)**2+3*P2*t*t*(1-t)+O*t**3
    g=g0(P[...,0],P[...,2])-.12*s;k=.9*np.minimum(1,(1-s)*3+.02)*np.minimum(1,s*6+.02);d=P[...,1]-g;P[...,1]=g+.5*(d+np.sqrt(d*d+k*k*.25));return P
def room(ph,e,o=0.):
    """inside of the house. ph 0..pi round the back, e 0 floor .. 1 the crown over the door"""
    ph,e=np.broadcast_arrays(ph,e);r=np.cos(e*np.pi/2)**.5;h=np.sin(e*np.pi/2)**.9;return np.stack([np.cos(ph)*(W-.2-o)*r,h*(H_-.15-o),.5-np.sin(ph)*(D-o)*r-1.1*(h**1.4)],-1)
ca=np.linspace(0,np.pi,61)[None];cs=np.linspace(0,1,34)[:,None];SH=sheet(ca,cs)
w_=b.w(SH[...,0].ravel(),SH[...,2].ravel());np.savez('bin/RugHouse_sheet.npz',P=np.stack([w_[0].reshape(SH.shape[:2]),SH[...,1]+Y0,w_[1].reshape(SH.shape[:2])],-1))
# clearance between ceiling and rug
from scipy.interpolate import griddata
R=room(np.linspace(.1,np.pi-.1,21)[None],np.linspace(.02,.93,14)[:,None]).reshape(-1,3);hh=griddata(SH.reshape(-1,3)[:,[0,2]],SH.reshape(-1,3)[:,1],R[:,[0,2]]);q=hh-R[:,1];print('rug above ceiling',np.nanmin(q).round(2),'mean',np.nanmean(q).round(2))
cols=('coral','orange','sun','orange','coral','rose')
for l in range(3):
    b.lod(l)
    n=b.q(64,32,14)
    # rolled edge: a thick curl of the rug, hessian side out
    a=np.linspace(-.0,np.pi,n);c=E(a,.35);c[:,2]+=.35;c[0,1]=c[-1,1]=-.5;R_=.62+.5*np.sin(a)**.8
    tg=nz(np.gradient(c,axis=0));out=nz(np.stack([np.cos(a),np.sin(a),np.zeros(n)],-1));out=nz(out-tg*(out*tg).sum(-1,keepdims=True));fwd=np.cross(tg,out);fwd*=np.sign(fwd[:,2].mean())
    th=np.linspace(-2.6,3.9,b.q(26,16,8));rr=np.where(th<2.2,1.,1-.3*np.clip((th-2.2)/1.7,0,1));P=c[None]+(out[None]*np.sin(th)[:,None,None]-0*fwd[None]+fwd[None]*np.cos(th)[:,None,None])*(R_[None]*rr[:,None])[...,None]
    P+=.035*np.sin(a*23)[None,:,None]*out[None];b.grid(P,WICK,C['tan']*np.where(th>2.3,.55,.82)[:,None,None],1.5,1.5)
    ns=b.q(39,39,0)                                                          # blue blanket stitch over the roll
    for i in range(ns):
        k=(i+.7)/(ns+.4)*(n-1);j=int(k);f=k-j;L=lambda A:A[j]*(1-f)+A[min(j+1,n-1)]*f;ce,o_,fw,r_=L(c),L(out),L(fwd),L(R_)+.03
        t=np.linspace(-.35,2.5,b.q(9,5,3));b.m.tube(ce+(o_*np.sin(t)[:,None]+fw*np.cos(t)[:,None])*r_,.05,CORD,C['indigo'] if i%2 else C['blue'],b.q(6,4,3),vlen=.4,cap=True)
    # inside: cloth panels between bound ribs
    ph=np.linspace(-.02,np.pi+.02,b.q(57,29,13));e=np.linspace(0,.985,b.q(18,10,5));PP=room(ph[None],e[:,None]);PP[0,:,1]=-.4
    k=np.clip((ph/np.pi*12).astype(int),0,11);cc=np.array([C[cols[i%6]] for i in k])[None]*.9;b.grid(PP,HESS,cc*(.75+.35*e[:,None,None]),1.,1.,glow=np.broadcast_to((.10*np.sin(ph)[None]*np.exp(-((e-.45)/.35)**2)[:,None]),PP.shape[:2]),two=False,flip=True)
    for i in range(13):
        p=room(np.full(12,np.pi*i/12),np.linspace(0,.97,12),.16);p[0,1]=-.3;b.bundle(p,.1,3,.11,[C['fir'],C['brown']*1.3,C['gold']],pitch=3.,bands=[(t,c_) for t,c_ in((.2,'indigo'),(.42,'sun'),(.66,'indigo'))],n=26,bh=.22)
    for e_ in(.2,.5): p=room(np.linspace(0,np.pi,30),np.full(30,e_),.2);b.m.rope(p,.05,2,.055,.9,ROPE,[C['gold'],C['brown']*1.3],b.q(6,4,3),b.q(.3,.7,2.),vlen=.5)
    # round window at the back, glowing
    def roundel(c,nrm,r,big=.16,g=.9):
        c=np.asarray(c,float);nrm=nz(np.asarray(nrm,float));X=nz(np.cross(UP,nrm));Y=np.cross(nrm,X);t=np.linspace(0,2*np.pi,b.q(40,20,10),endpoint=False);ring=c+(X*np.cos(t)[:,None]+Y*np.sin(t)[:,None])*r
        b.m.disc(c+nrm*.04,r,srgb('#ffcf86'),nrm,n=b.q(28,16,8),layer=WEAVE,glow=g)
        b.m.rope(ring+nrm*.08,big*.7,4,big*.62,1.5,ROPE,[C['gold'],C['brown']*1.3,C['tan'],C['gold']*.8],b.q(6,4,3),b.q(.14,.35,1.2),closed=True,vlen=.5)
        for v in(X,Y): b.log([c-v*r+nrm*.1,c+v*r+nrm*.1],.07,.07,C['brown']*1.3,n=3,sides=7,layer=ROPE,ends=False)
    c_=room(np.array(np.pi/2),np.array(.24),.1);roundel(c_,[0,.12,1],.85)
    for a_,s_ in((.30,.36),(np.pi-.30,.36)):                                  # two on the hillside beside the door
        p=sheet(np.array(a_),np.array(s_));u=sheet(np.array(a_+.02),np.array(s_))-p;v=sheet(np.array(a_),np.array(s_+.02))-p;nn=np.cross(u,v);nn*=np.sign(nn[2]+nn[1]);roundel(p+nz(nn)*.05,nz(nn)+[0,0,.5],1.05,.2)
    # raised round floor of log planks, with a ringed rug and cushions
    b.planks(-W+.1,W-.1,-D+.4,1.2,.07,'z',w=.4,dim=.75,inside=lambda x:(-np.sqrt(max(1-(x/(W-.1))**2,0))*(D-.35)+.45,1.35) if abs(x)<W-.25 else None)
    rr=np.linspace(0,2.9,b.q(13,7,5));t=np.linspace(0,2*np.pi,b.q(49,25,13));ringc=np.array([C[c] for c in('cream','blue','cream','rose','cream','blue','sun','cream','rose','indigo','cream','rose','plum')])[np.linspace(0,12,len(rr)).astype(int)][:,None]
    b.grid(np.stack([rr[:,None]*np.cos(t)[None],np.full((len(rr),len(t)),.1)+.03*np.cos(rr[:,None]/2.9*1.4),rr[:,None]*np.sin(t)[None]-4.4],-1),WICK,ringc*np.ones((1,len(t),1)),.7,.7)
    for x,z,cl in((1.9,-2.6,'indigo'),(2.3,-4.4,'rose'),(-1.7,-2.5,'sun'),(1.4,-6.2,'teal')): b.cushion(x,z,.09,cl,.45,.3)
    for x,y,z in((-2.6,3.9,-4),(0,4.6,-5.2),(2.7,3.7,-3.6),(-1.3,4.2,-7),(1.6,4.1,-6.8)): b.lamp([x,y,z],[x*.8,min(6.2,y+1.6),z*.6],1.8)
    if l<2:                                                                   # loose wool hanging from the cut edge
        for i in range(b.q(90,40)):
            a_=.35+(np.pi-.7)*(i+.5)/b.q(90,40);p=E(a_,-.15);p[2]-=.25;ln=.5+.45*abs(np.sin(i*2.7))+.3*abs(np.sin(i*.9));q=p-UP*ln+[.12*np.sin(i*1.9),0,.1*np.cos(i*3.1)];b.m.tube(np.array([p,p-UP*ln*.5+[.08*np.cos(i*2.),0,0],q]),np.array([.02,.016,.006])*b.q(1,1.5),CORD,C[('cream','muhly','ivory','cream')[i%4]],b.q(4,3),vlen=.3)
    # chimney of bound stems on the back of the hill
    p=np.array([4.2,9.4,-5.5]);b.bundle([p-UP*1.2,p+UP*1.3,p+UP*3.2],.34,7,.2,[C['indigo'],C['char'],C['plum'],C['blue']],pitch=4.,bands=[(t,c_) for t,c_ in((.35,'sun'),(.55,'rose'),(.97,'rose'),(.9,'sun'))],n=18,bh=.36)
    for i in range(26):                                                       # plants that rode up with the rug
        a_=.25+2.65*((i*.618)%1);s_=.14+.6*((i*.377)%1);p=sheet(np.array(a_),np.array(s_));tuft(b.f,p-UP*.05,[.15*np.cos(i),1,.15*np.sin(i)],.55+.35*((i*.71)%1),('red','plum','red','olive')[i%4],i)
    if l==0:
        Q=room(np.linspace(0,np.pi,25)[None],np.array([0,.25,.45])[:,None],.12);b.solid(Q);b.solid(np.array([[[-W,.07,1.4],[W,.07,1.4]],[[-W,.07,-D],[W,.07,-D]]]))
        b.solid(np.stack([E(np.linspace(0,.5,5),-.2)+[0,0,i] for i in(-.6,1.4)]));b.solid(np.stack([E(np.linspace(np.pi-.5,np.pi,5),-.2)+[0,0,i] for i in(-.6,1.4)]))
    lived.rughouse(b,globals());b.done()
b.finish()
