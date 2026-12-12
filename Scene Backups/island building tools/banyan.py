from common import *
import lived
from scipy.interpolate import PchipInterpolator as PI
b=Build('GiantBanyan',-124.,324.,235.);ss=lambda x:(lambda t:t*t*(3-2*t))(np.clip(x,0,1))
rad=PI([0,2,6,12,20,27,32],[12.6,10.8,8.2,6.3,5.3,5.9,7.6]);RISE=(2,6)
def cord(i):
    a=i*2*np.pi/9;y=np.array([0,1.6,4,8,13,19,25,30.]);f=lambda y:a+2.3*ss(y/31)*.95+.06*np.sin(i*2+y*.2)
    r=rad(y)*(1+.05*np.sin(i*2.1));X=np.c_[r*np.cos(f(y)),y,r*np.sin(f(y))];g=b.gh(X[:1,0],X[:1,2])[0];X[:3,1]+=g*np.array([1,.7,.3]);X[0,1]+=.7
    A=[];a_=f(0)-.10
    for k,(rr,dy) in enumerate(((22.5,-1.5),(17.2,-.35))): p=np.array([rr*np.cos(a_-.12*(1-k)),0,rr*np.sin(a_-.12*(1-k))]);p[1]=b.gh(p[0],p[2])[0]+dy;A.append(p)
    e=f(31)+.18;ln=20+3*np.sin(i*1.7) if i in RISE else 49+6*np.sin(i*2.6);top=62-2*(i==6) if i in RISE else 40.5+2.5*np.sin(i*1.9)
    u=np.array([.22,.45,.7,1.]);dr=8.2+(ln-8.2)*u;h=(32+(top-32)*np.array([.3,.6,.85,1.])) if i in RISE else 33.5+(top-33.5)*np.sin(u*np.pi/2)**.8;g=e+(.5 if i in RISE else .32)*u+.1*np.sin(u*7+i)
    return np.r_[A,X,np.c_[dr*np.cos(g),h,dr*np.sin(g)]]
CK=[cord(i) for i in range(9)];Cc=[cr(K,160) for K in CK]
pal=[[C['ivory'],C['tan'],C['ivory']*.88,C['pink']*.95,C['ivory']],[C['plum']*1.35,C['brown']*1.1,C['plum']*1.1,C['fir'],C['plum']*1.5],[C['indigo']*1.05,C['blue']*.85,C['indigo']*1.2,C['char'],C['indigo']]]
def at(c,u): x=u*(len(c)-1);k=np.minimum(x.astype(int),len(c)-2);f=(x-k)[:,None];return c[k]*(1-f)+c[k+1]*f
BR=[]                                                                         # side branches: start, curve, size
for i in range(9):
    c=Cc[i];n=5 if i in RISE else 8
    for k in range(n):
        u=.70+.28*(k+.5)/n if i not in RISE else .74+.24*(k+.5)/n;x=int(u*160);p=c[x];d=nz(c[x+1]-c[x-1]);sd=nz(np.cross(UP,d))*(1 if k%2 else -1);L=(8.5+3*np.sin(i*3+k*1.7))*(1.1-.5*(k/n)) if i not in RISE else 7.5+2*np.sin(k*2+i);q=p+sd*L*.5+d*L*.25+UP*L*.10;e=p+sd*L*.9+d*L*.55+UP*L*(.26 if i not in RISE else .1);BR.append((i,np.array([p,q,e]),.5*(1.15-.4*k/n)))
TIP=[np.r_[Cc[i][-1],i] for i in range(9)]+[np.r_[B[1][-1],B[0]] for B in BR]+[np.r_[cr(B[1],10)[6],B[0]] for B in BR]
rg=np.random.default_rng(11)
# five sheets of hanging roots, strung like warp between a limb and the ground
SH=[]
for i,a,th,R0,R1 in((0,2.8092,.15,20,31),(1,-2.6814,0.,16,27),(3,-1.3267,-.15,18,29),(5,-.0038,.15,20,31),(7,1.4978,0.,16,27)):     # clear of every root (bansearch.py)
    c=Cc[i];A,B=at(c,np.array([.76,.93]))
    g=lambda r,t:np.array([r*np.cos(t),b.gh(r*np.cos(t),r*np.sin(t))[0]-.15,r*np.sin(t)]);SH.append((A-UP*.6,B-UP*.4,g(R0,a-th*.2),g(R1,a+th)))
def warp(S,u,v):
    """v 0 ground .. 1 limb"""
    u,v=np.broadcast_arrays(u,v);A,B,D,E_=S;u=u[...,None];v=v[...,None];lo=D*(1-u)+E_*u;hi=A*(1-u)+B*u;return lo*(1-v)+hi*v
for l in range(3):
    b.lod(l);b.rg=np.random.default_rng(3)
    for i,K in enumerate(CK):
        n=b.q(150,64,26);c=cr(K,n);u=np.linspace(0,1,n+1);Rt=(2.25*(.16+.84*ss(u/.15)))*(1-.28*ss((u-.2)/.35))*(1-.82*ss((u-.52)/.48));P=pal[i%3]
        if l<2:
            b.m.rope(c,Rt*.62,5,Rt*.60,26.,(KNIT,WEAVE,KNIT)[i%3],[x*.93 for x in P],b.q(12,6),b.q(.62,1.5),vlen=4.2)
            for k in range(2):                                              # blue vines running the other way
                w=u*(30+6*k)*(-1)+i+k*3;tg=nz(np.gradient(c,axis=0));X=nz(np.cross(tg,[.3,.1,.94]));Y=np.cross(tg,X);f=slice(int(n*.05),int(n*.97));b.m.tube((c+(X*np.cos(w)[:,None]+Y*np.sin(w)[:,None])*(Rt*1.26)[:,None])[f],(.15*(1-.6*u))[f],ROPE,[C['blue'],C['gold']*.9][k] if i%3!=2 else [C['peri']*.8,C['gold']*.9][k],b.q(6,4),vlen=1.2)
        else: b.m.tube(c,Rt*1.12,KNIT,P[0]*.9,7,vlen=6.,reps=2.)
        for t in(.2,.33,.46): x=int(t*n);b.band(c[x],c[x+1]-c[x-1],Rt[x]*1.24,.75,('sun','rose','teal')[(i+int(t*10))%3])
        if l==0: b.coltube(cr(K,40)[:13],np.interp(np.arange(13)/40,u,Rt)*1.15,8)
    for i,B,r in BR: c=cr(B,b.q(10,6,3));b.m.tube(c,np.linspace(r,r*.3,len(c)),KNIT,pal[i%3][0]*.85,b.q(9,6,4),vlen=3.,cap=True)
    for i in range(b.q(60,60,60) if l==0 else 0): pass
    # crown: broad flat shelves of the banyan's own leaves
    if l==0:
        for j,(x,y,z,i) in enumerate(TIP):
            rise=int(i) in RISE
            for k in range(11 if j<9 else 8): a=k*2.4+j;d=(1.1+2.9*np.sqrt(k/9));tuft(b.f,[x+d*np.cos(a),y+.5-.05*d*d+.25*np.sin(k*3.),z+d*np.sin(a)],[.35*np.cos(a),1,.35*np.sin(a)],2.5+.7*((k*.618+j*.3)%1),('red','plum','red','olive','plum','red','sage')[(j*3+k//4)%7],k+j,3)
    # threads hanging from the crown
    m=b.q(520,240,90)
    for k in range(m): T=TIP[(k*7)%len(TIP)];a=k*2.4;d=3.6*np.sqrt(((k*.618)%1));p=np.array([T[0]+d*np.cos(a),T[1]-.1,T[2]+d*np.sin(a)]);ln=(5+13*((k*.377)%1)**1.6)*(1.3 if int(T[3]) in RISE else 1);b.m.tube(np.array([p,p-UP*ln*.5+[.2*np.sin(k),0,.2*np.cos(k*2)],p-UP*ln]),np.array([.07,.055,.03])*b.q(1,1.3,2.4),CORD,(C['peri'],C['indigo']*1.2,C['blue'],C['muhly2'])[k%4],b.q(4,3,3),vlen=.8)
    for si,S in enumerate(SH):
        n=b.q(64,40,18)
        for k in range(n): u=(k+.5)/n;gold=(k%12==6) if l<2 else k%5==2;v=np.linspace(0,1,b.q(5,3,2));p=warp(S,np.full(len(v),u),v);b.m.tube(p,.045*b.q(1,1.35,2.6)*(1.3 if gold else 1),CORD,C['sun'] if gold else (C['peri'],C['indigo']*1.2,C['blue'])[(k+si)%3],b.q(5,3,3),vlen=.6)
        nu,nv=b.q(61,27,9),b.q(46,20,7);u=np.linspace(0,1,nu);hgt=.26+.10*np.sin(u*5+si*2)+.05*np.sin(u*13+si)+.10*(si%2);V=np.linspace(0,1,nv)[:,None]*hgt[None];P=warp(S,u[None],V);q=P[...,1]*.9;sc=swirl(u[None]*18+si*9,q*1.2,si)*.95
        b.grid(P,WOOL,sc,1.2,1.2)
        for v_ in(.62,):                                                     # heddle stick and beater
            A_,B_=warp(S,np.array([-.04,1.04]),np.array([v_,v_]));b.log([A_,B_],.16,.13,C['gold'],n=4,layer=ROPE);A_,B_=warp(S,np.array([-.03,1.03]),np.array([hgt.max()+.06]*2));b.log([A_,B_],.12,.12,C['plum']*1.4,n=4,layer=ROPE)
        e=S[3]*.97+UP*.2;b.log([S[0]+UP*.3,(S[0]+S[1])/2+UP*.5,S[1]+UP*.2],.26,.22,C['brown']*1.3,n=10,layer=CHAIN)
    # pods the shape of shuttles
    for k in range(16):
        T=TIP[(k*11+3)%len(TIP)];ln=4+5*((k*.618)%1);p=np.array([T[0],T[1]-ln,T[2]]);b.thread(p+UP*1.5,[T[0],T[1],T[2]],.06,C['cream']);c_=('gold','coral','ivory','rose')[k%4];b.m.lathe(p-UP*1.5,[(.02,0),(.22,.4),(.48,1.1),(.52,1.6),(.42,2.2),(.15,2.8),(.03,3.1)],COIL,C[c_]*.95,b.q(14,8,5),2.,.8);b.m.lathe(p-UP*.12,[(.5,-.12),(.57,0),(.5,.12)],CORD,C['indigo'],b.q(14,8,5),8.,.4)
    for k in range(9):                                                       # seats and lamps inside the hollow
        a=k*.698+.35;x,z=6.1*np.cos(a),6.1*np.sin(a);b.cushion(x,z,b.gh(x,z)[0]-.04,('rose','indigo','sun','teal','mauve','coral','blue','sun','rose')[k],.62,.42);a+=.9;h=6+1.7*(k%4);b.lamp([2.7*np.cos(a),h,2.7*np.sin(a)],[(rad(h+6)-1)*np.cos(a),h+6,(rad(h+6)-1)*np.sin(a)],2.6)
    lived.banyan(b,globals());b.done()
b.finish()
