from common import *
import lived
b=Build('SpindleTowers',332.,-397.,300.);AX,BX,TZ=-10.5,10.5,5.;h0=4.0;DK=8.6
fa=.9;fb=max(b.gh(BX+3.6*np.cos(a),TZ+3.6*np.sin(a))[0] for a in np.linspace(0,6.28,16))+.15;print('floors',fa,fb)
YB=np.array([4.6,5.6,7,8.6,10.6,12.6,14.4,15.6,16.6]);RB=np.array([1.5,2.4,3.1,3.45,3.4,2.9,2.0,1.2,.7]);rb=lambda y:np.interp(y,YB,RB)
cA=[C['rose'],C['muhly'],C['cream'],C['muhly2'],C['plum']*1.4,C['lilac'],C['muhly'],C['rose']];cB=[C['indigo'],C['peri'],C['teal'],C['cream'],C['blue'],C['indigo']*1.2,C['peri'],C['teal']]
ANG0,ANG1=2.55,2*np.pi-.30
for l in range(3):
    b.lod(l)
    for X,fl,cc,nm in((AX,fa,cA,0),(BX,fb,cB,1)):
        b.hut(X,TZ,fl,3.6,h0,-np.pi/2,roof=1.9,over=1.2,tip=0.1,wins=(0.1,np.pi-.1,.9,np.pi-.9),cols=[c*.95 for c in(cc[0],cc[1],cc[3])],base=-2.2,seats=False,walls=C['tan'] if nm==0 else C['ivory']*.9)
        o=fl-.9
        for k in range(16):                                                  # yarn wound on the spindle, colour by colour
            y=np.linspace(4.6+o*(1-k/16)+12.*k/16,4.6+o*(1-(k+1)/16)+12.*(k+1)/16,4);r=rb(y)+.10*np.sin(np.linspace(0,np.pi,4));b.m.lathe([X,0,TZ],list(zip(r,y)),CORD,cc[(k*3)%8]*.95,b.q(40,22,10),14.,1.1)
        if l<2:
            for k in range(3): t=np.linspace(0,1,b.q(150,60));y=5.6+9.5*t;w=t*2*np.pi*(5+k)*(1 if k%2 else -1)+k*2;b.m.tube(np.c_[X+(rb(y)+.14)*np.cos(w),y,TZ+(rb(y)+.14)*np.sin(w)],.08,CORD,cc[(k*2+1)%8],b.q(5,3),vlen=.5)
        b.m.lathe([X,DK-.9-.5,TZ],[(3.3,.0),(4.1,.1),(4.2,.3),(3.3,.5)],PLANK,C['gold']*.8,b.q(40,22,10),10.,1.2)                      # whorl
        b.log([[X,15.,TZ],[X,18.6,TZ],[X,22.4,TZ]],.42,.14,C['brown']*1.4,n=8,layer=CHAIN);b.m.lathe([X,17.2,TZ],[(.4,0),(1.5,.15),(1.6,.35),(.4,.55)],PLANK,C['fir']*1.1,b.q(24,14,7),5.,1.);b.m.tube(np.array([[X,22.3,TZ],[X+.25,22.7,TZ],[X+.1,23.1,TZ],[X-.2,22.9,TZ]]),.1,ROPE,C['gold'],b.q(6,4,3))
        zd=TZ-3.6;r_=fl-b.gh(X,zd-2)[0];L=max(1.8,r_*2.1);b.stair([[X,b.gh(X,zd-L)[0]+.02,zd-L],[X,fl+.06,zd+.05]],1.6,rails=(1,1) if r_>.9 else (0,0))
        # balcony round the spindle
        a0,a1=(-2.1,1.9) if nm==0 else (np.pi-1.9,np.pi+1.9);a0=ANG1-2*np.pi-.35 if nm==0 else a0;b.ringdeck(3.3,6.2,DK,b.q(32,32,32),a0,a1,o=(X,TZ))
        for a in np.linspace(a0+.25,a1-.25,5): b.log([[X+3.2*np.cos(a),DK-2.6,TZ+3.2*np.sin(a)],[X+5.8*np.cos(a),DK-.15,TZ+5.8*np.sin(a)]],.13,.13,C['brown']*1.3,n=3,sides=8)
        P=lambda a:np.c_[X+6.1*np.cos(a),np.full(len(a),DK),TZ+6.1*np.sin(a)];gp=np.arcsin(1.15/6.1)
        if nm==0: b.rail(P(np.linspace(gp,a1,14)));b.rail(np.r_[P(np.array([a1])),[[X+3.3*np.cos(a1),DK,TZ+3.3*np.sin(a1)]]]);b.rail(P(np.linspace(a0+.0,-gp,4)));b.rail([[X+q*np.cos(a0+.02),DK,TZ+q*np.sin(a0+.02)] for q in(3.3,4.6)])
        else: b.rail(P(np.linspace(a0,np.pi-gp,14)));b.rail(P(np.linspace(np.pi+gp,a1,14)));[b.rail(np.r_[P(np.array([a])),[[X+3.3*np.cos(a),DK,TZ+3.3*np.sin(a)]]]) for a in(a0,a1)]
        if l==0: a=np.linspace(0,2*np.pi,20);b.wall(np.c_[X+3.35*np.cos(a),np.full(20,DK),TZ+3.35*np.sin(a)],3.)
    # rope-hung bridge
    xs=np.linspace(AX+6.0,BX-6.0,24);by=DK-.28*np.sin(np.pi*np.linspace(0,1,24));n=b.q(26,13,5)
    for k in range(n): t=(k+.5)/n;x=xs[0]+(xs[-1]-xs[0])*t;b.box([x,DK-.28*np.sin(np.pi*t)-.05,TZ],np.eye(3),[(xs[-1]-xs[0])/n-.03,.1,2.2],PLANK,C[('gold','tan','ivory','pink')[k%4]]*.8)
    for sg in(-1,1): b.rail(np.c_[xs,by,np.full(24,TZ+sg*1.08)]);b.bundle(np.c_[xs[::6],by[::6]-.18,np.full(4,TZ+sg*.95)],.05,3,.07,[C['tan'],C['fir']],pitch=1.5,n=16)
    if l==0: b.solid(np.stack([np.c_[xs,by,np.full(24,TZ+s_)] for s_ in(-1.1,1.1)]))
    # stair curling up round the first spindle
    t=np.linspace(0,1,70);a=ANG0+(ANG1-.35-ANG0)*t;x0,z0=AX+5.35*np.cos(ANG0),TZ+5.35*np.sin(ANG0);g0=b.gh(x0,z0)[0];P=np.c_[AX+5.35*np.cos(a),g0+.02+(DK-g0-.02)*t,TZ+5.35*np.sin(a)];b.stair(P,1.6,rails=(1,1))
    for k in(14,26,38,50,62): q=P[k];b.log([[AX+(q[0]-AX)*1.05,b.gh(*(q[[0,2]]))[0]-.7,TZ+(q[2]-TZ)*1.05],[q[0],q[1]-.2,q[2]]],.17,.14,C['brown']*1.3,n=3,layer=CHAIN)
    # warp wound from one spindle to the other, half woven
    n=b.q(84,50,20);Y=lambda v:6.1+8.3*v;Zf=lambda y:TZ+rb(y)+.12
    for k in range(n): y=Y((k+.5)/n);b.thread([AX,y,Zf(y)],[BX,y+.02*np.sin(k),Zf(y)],.026,C['sun'] if k%10==4 else (C['peri'],C['muhly'],C['blue'],C['lilac'])[k%4],sag=.04,n=b.q(5,3,2))
    v=np.linspace(0,1,b.q(40,20,8));edge=.3+3.6*np.sin(v*4.+.4)*.5+1.1*np.sin(v*9)+.5*np.sin(v*23);t=np.linspace(0,1,b.q(50,24,9))[None];Yv=Y(v)[:,None];XX=AX*(1-t)+edge[:,None]*t;b.grid(np.stack(np.broadcast_arrays(XX,Yv,Zf(Yv)+.02),-1),WOOL,swirl(XX*1.15+20,Yv*1.15,4.)*.95,1.,1.)
    for x,c in((4.4,'plum'),(6.2,'gold')): b.log([[x,5.2,Zf(6.5)+.1],[x+.1,10,Zf(10.)+.16],[x,15.2,Zf(14.)+.1]],.09,.08,C[c],n=8,sides=8,layer=ROPE)
    for k in range(7): x=-3+1.4*k;b.spool(x,b.gh(x,1.2)[0]-.06,1.2+.4*np.sin(k*2),.45,1.+.3*(k%2),C[('rose','indigo','sun','peri','muhly','teal','cream')[k]])
    for x in(-3.,0,3.): b.lamp([x,DK+2.4,TZ],[x,DK+4.5,TZ+2.],1.4)
    b.thread([AX,DK+5.,TZ],[BX,DK+5.,TZ],.06,C['cream'],sag=.5,n=b.q(13,7,3));lived.spindle(b,globals());b.done()
b.finish()
