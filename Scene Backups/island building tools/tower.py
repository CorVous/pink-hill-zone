from common import *
import lived
p=pads.PADS['tower'];b=Build('RootTower',p[0],p[1],p[2],p[5]);TOP=22.4
ss=lambda x:(lambda t:t*t*(3-2*t))(np.clip(x,0,1));rg=np.random.default_rng(5)
# how far the roots stand from the middle, by height
RY=np.array([0,1.2,3.2,6,10,15,18.5,TOP,25,28.5]);RR=np.array([10.,7.4,5.75,5.05,4.75,4.85,5.5,8.35,9.6,10.6]);N=20
def root(i):
    d=1 if i%2 else -1;f0=np.pi/2+np.radians(23)+(2*np.pi-np.radians(46))*(i//2*2+.5+.6*(i%2))/N;tw=d*(1.55+.35*np.sin(i*2.3));k=1.+.10*np.sin(i*1.9)
    y=np.r_[RY[:-1],RY[-1]-2.6*((i*.618)%1)];r=np.interp(y,RY,RR)*np.where(y<3,k,1)+d*.34*np.sin(y*.62+i)*(y>2)*(y<20);f=f0+tw*ss((y-2.6)/21)+.12*np.sin(y*.5+i*2)
    if f0<np.pi/2+.75 or f0>np.pi/2+2*np.pi-.75: pass
    X=np.c_[r*np.cos(f),y,r*np.sin(f)];a,R0=f[0],r[0];far=[R0+6.5*(.6+.5*((i*.37)%1)),R0+3.2];s=np.sin(i*3.)*.25
    A=np.array([[far[0]*np.cos(a+s),0,far[0]*np.sin(a+s)],[far[1]*np.cos(a+s*.4),0,far[1]*np.sin(a+s*.4)]]);A[:,1]=b.gh(A[:,0],A[:,2])+[-1.0,-.1];X[0,1]=b.gh(X[0:1,0],X[0:1,2])[0]+.55;return np.r_[A,X]
RT=[root(i) for i in range(N)];col=[C['brown']*1.15,C['plum']*1.25,C['fir']*.95,C['brown']*.9,C['indigo'],C['plum'],C['tan']*.75,C['fir']*.8]
# spiral stair
r_=2.8;th0=np.pi/2+1.15;turns=2.38;t=np.linspace(0,1,120);ST=np.c_[r_*np.cos(th0+turns*2*np.pi*t),.04+(TOP-.04)*t,r_*np.sin(th0+turns*2*np.pi*t)];th1=th0+turns*2*np.pi
for l in range(3):
    b.lod(l)
    for i,K in enumerate(RT):
        c=cr(K,b.q(74,34,16));u=np.linspace(0,1,len(c));big=(.62 if i%5 else .8);R=big*(.12+1.08*ss(u/.18))*(1-.62*ss((u-.2)/.8));cc=col[(i*3)%8]
        b.m.tube(c,R,(CHAIN,KNIT,WEAVE)[i%3] if i%3 else CHAIN,cc,b.q(14,8,5),reps=1.,vlen=3.2,flute=.22 if l==0 and i%3==0 else 0.,cap=True)
        if l<2:                                                              # a thinner root winds round each
            m=len(c);w=u*(17+i%4*3)+i;tg=nz(np.gradient(c,axis=0));X=nz(np.cross(tg,[.3,.1,.94]));Y=np.cross(tg,X);sl=slice(int(m*.04),int(m*.93));cc2=(C['indigo'],C['blue'],C['fir']*1.2,C['tan']*.8)[i%4];b.m.tube((c+(X*np.cos(w)[:,None]+Y*np.sin(w)[:,None])*(R*1.02)[:,None])[sl],(.13*(1-.5*u))[sl],ROPE,cc2,b.q(7,5),vlen=.9)
        if l==0: b.coltube(cr(K,18)[:9],.6,7)
        e=c[-1];d=nz(c[-1]-c[-4]);big=i%2==0                                 # heads of spiky leaves
        for k in range(11 if big else 5): a=k*2.4;q=nz(d*.5+UP*.45+np.array([np.cos(a),.75*np.sin(a*1.7),np.sin(a)])*.95);tuft(b.f,e+q*(.75 if big else .35),q,1.75 if big else 1.15,('red','olive','sage','olive','plum','sage','red','olive','sage','plum')[i//2%10],k+i)
        for k in range(b.q(5,3,1)): a=k*1.3+i;p0=e+np.array([np.cos(a),-.2,np.sin(a)])*1.1;ln=3.5+4.5*((i*.31+k*.618)%1);b.thread(p0,p0-UP*ln+[.15*np.sin(k),0,0],.028,(C['peri'],C['indigo'],C['blue'])[k%3])
    # fine lattice of rootlets between the big roots
    n=b.q(30,18,0)
    for i in range(n):
        d=1 if i%2 else -1;f0=i*2*np.pi/n;y=np.linspace(4.6,21,b.q(22,12));f=f0+d*(y-4.6)*.17+.22*np.sin(y*.9+i*1.7);r=np.interp(y,RY,RR)+.1*np.sin(y*1.3+i);b.m.tube(np.c_[r*np.cos(f),y,r*np.sin(f)],.12-.05*(y-4.6)/17,(ROPE,WEAVE)[i%2],(C['fir']*1.1,C['plum']*1.4,C['tan']*.8,C['indigo']*1.1)[i%4],b.q(6,4),vlen=1.)
    # doorway: two bound roots leaning together
    z0=6.3;A=np.array([[-2.1,-.4,z0+.5],[-1.75,1.6,z0],[-.95,3.2,z0-.5],[0,3.95,z0-.85],[.95,3.2,z0-.5],[1.75,1.6,z0],[2.1,-.4,z0+.5]]);b.bundle(A,.2,5,.17,[C['tan']*.8,C['brown']*1.3,C['fir'],C['tan']*.9,C['plum']*1.4],pitch=3.,bands=[(x,'sun') for x in(.16,.33,.5,.67,.84)],n=34,bh=.3)
    b.stair(ST,1.6,rails=(1,1))
    rm=b.q(60,30,12);q=np.linspace(0,1,rm);b.log([[0,-.5,0],[.05,8,.1],[-.05,16,0],[0,TOP+2.2,0]],.5,.26,C['brown']*1.2,n=24,layer=CHAIN,vlen=3.)                      # the old heartwood, with lamps
    if l==0: b.coltube(np.array([[0,y,0] for y in(-.5,12.,TOP+2.2)]),.55,10)
    for k in range(9): y=2.8+k*2.3;a=k*2.2;u_=np.array([np.cos(a),0,np.sin(a)]);b.twig(cr([u_*.3+UP*(y+.75),u_*.75+UP*(y+1.0),u_*1.05+UP*(y+.85)],5),.035,C['gold']);b.lamp(u_*1.05+UP*y,u_*1.05+UP*(y+.86),1.5,False)
    # lookout
    r0,r1=3.72,7.7;b.ringdeck(r0,r1,TOP,72);b.ringdeck(.5,r0,TOP,16,th1-.02,th1+.95)
    for r in(r0+.1,5.7,r1-.1): a=np.linspace(0,2*np.pi,b.q(64,32,14),endpoint=False);b.m.rope(np.c_[r*np.cos(a),np.full(len(a),TOP-.3),r*np.sin(a)],.1,3,.12,1.6,ROPE,[C['fir'],C['coral'],C['tan']],b.q(6,4,3),b.q(.35,.8,2.4),closed=True,vlen=.7)
    a=np.linspace(0,2*np.pi,61);b.rail(np.c_[r1*np.cos(a),np.full(61,TOP),r1*np.sin(a)])
    a=np.linspace(th1+.95,th1-.02+2*np.pi-.0,50);b.rail(np.c_[r0*np.cos(a),np.full(50,TOP),r0*np.sin(a)])
    a=th1+.95;b.rail(np.c_[np.linspace(.5,r0,6)*np.cos(a),np.full(6,TOP),np.linspace(.5,r0,6)*np.sin(a)]);a=th1-.02;b.rail(np.c_[np.linspace(.5,1.95,3)*np.cos(a),np.full(3,TOP),np.linspace(.5,1.95,3)*np.sin(a)])
    for k,a in enumerate((2.75,3.95)): b.cushion(6.8*np.cos(th1+a),6.8*np.sin(th1+a),TOP,('rose','indigo')[k])
    lived.tower(b,globals());b.done()
b.finish()
from scipy.spatial import cKDTree
P=np.concatenate([cr(K,200) for K in RT]);m=(P[:,1]>2)&(P[:,1]<20);print('closest root to middle above door',np.hypot(P[m,0],P[m,2]).min().round(2),'stair outer',r_+.8);m=(P[:,1]<3.4)&(np.abs(P[:,0])<1.2)&(P[:,2]>3);print('root points in doorway',m.sum())
