from common import *
import lived
b=Build('WeightedLoom',206.,494.,55.);BY,BZ=19.6,25.2;FL=8.;CZ=11.8;NR=4.7;rg=np.random.default_rng(4)
post=lambda sg:np.array([[sg*9.4,b.gh(sg*9.4,10.5)[0]-1.2,10.2],[sg*8.6,6.,14.2],[sg*7.9,13.,19.2],[sg*7.5,BY+1.3,BZ+.3]])
for l in range(3):
    b.lod(l)
    for sg in(-1,1):
        K=post(sg);b.bundle(K,.5,6,.36,[C['brown']*1.35,C['fir'],C['tan'],C['brown']*1.1,C['plum']*1.3,C['tan']*.8],pitch=8.,bands=[(t,c) for t,c in zip(np.linspace(.1,.96,9),('sun','teal','rose','sun','teal','rose','sun','teal','rose'))],n=44,bh=.55,taper=.72);(b.coltube(K[:3],.8) if l==0 else 0)
        x=sg*9.9;b.log([[x,b.gh(x,16.6)[0]-1.,16.4],[sg*8.3,10.4,17.3]],.34,.28,C['brown']*1.3,n=6,layer=CHAIN);x=sg*10.5;b.log([[x,b.gh(x,1.5)[0]-.8,1.5],[sg*8.5,7.6,15.2]],.3,.24,C['fir'],n=6,layer=CHAIN)
        for k in range(4): x=sg*(9+3.2*k);z=-13+2.*k;b.thread([sg*7.5,BY+.7-.4*k,BZ],[x,b.gh(x,z)[0],z],.06,(C['cream'],C['peri'],C['rose'],C['blue'])[k],sag=.5,n=b.q(10,5,3))
        e=K[-1];[tuft(b.f,e+UP*.1+[.25*np.cos(k*1.57),0,.25*np.sin(k*1.57)],[np.cos(k*1.57)*.8,1,np.sin(k*1.57)*.8],1.4,('olive','sage')[k%2],k) for k in range(4)]
    b.bundle([[-9.6,BY,BZ],[0,BY-.25,BZ],[9.6,BY,BZ]],.3,6,.24,[C['indigo'],C['blue'],C['cream'],C['indigo']*1.2,C['char'],C['cream']],pitch=4.,n=60)
    b.bundle([[-8.7,9.6,16.75],[0,9.4,16.75],[8.7,9.6,16.75]],.12,4,.14,[C['tan'],C['gold'],C['fir']],pitch=3.,n=40)
    # cloth grows downward from the top beam, its threads pulled straight by logs hung over the edge
    nG=15;n=nG*b.q(9,6,3);X=lambda u:-6.9+13.8*u;WY=lambda g:-11.5-2.6*np.sin(g*1.9)-1.5*np.sin(g*.7+1)
    for k in range(n):
        g=k*nG//n;u=(k+.5)/n;gx=X((g+.5)/nG);x=X(u);y=WY(g);z=BZ+.12*(-1)**k;b.m.tube(np.array([[x,BY-.3,z],[x*.7+gx*.3,0,BZ],[gx*.97+x*.03,y+.6,BZ]]),.032*b.q(1,1.4,2.6),CORD,C['sun'] if k%9==4 else (C['peri'],C['blue'],C['cream'])[k%3],b.q(4,3,3),vlen=.4)
    for g in range(nG): x=X((g+.5)/nG);y=WY(g);h=1.9+.5*np.sin(g*2.7);b.log([[x,y+.5,BZ],[x+.04,y-h,BZ]],.36,.4,(C['brown']*1.4,C['fir'],C['tan'],C['plum']*1.5)[g%4],n=4,sides=12);b.band([x,y,BZ],UP,.44,.34,('rose','sun','teal','blue')[g%4])
    u=np.linspace(0,1,b.q(57,29,11));low=9.2+1.5*np.sin(u*6.+.5)+.8*np.sin(u*15)+.35*np.sin(u*37);t=np.linspace(0,1,b.q(48,22,8))[:,None];Y=(BY-.3)*(1-t)+low[None]*t;P=np.stack(np.broadcast_arrays(X(u)[None],Y,BZ+.25*np.sin(u*9+Y*.5)*t),-1);sc=swirl(X(u)[None]*1.2+40,Y*1.2,2.)
    st=np.abs((Y-13.2)/.5)<1;sc=np.where(st[...,None],np.where((np.floor(X(u)[None]/.6+Y/.5)%2)[...,None]>0,C['sun'],C['indigo']),sc);b.grid(P,WOOL,sc*.95,1.,1.)
    for y,c in((6.2,'gold'),(4.4,'plum')): b.bundle([[-8.9,y,BZ-.2],[0,y-.05,BZ-.2],[8.9,y,BZ-.2]],.07,3,.08,[C[c],C['tan']],pitch=2.,n=30)
    # nest house
    b.ringdeck(.3,NR+.75,FL,44,o=(0,CZ))
    for a in np.arange(8)*np.pi/4+.39: x,z=3.9*np.cos(a),CZ+3.9*np.sin(a);xb,zb=x*1.15,CZ+(z-CZ)*1.15;b.log([[xb,b.gh(xb,zb)[0]-.8,zb],[x,FL-.1,z]],.24,.2,C['brown']*1.25,n=5,layer=CHAIN)
    for y in(FL-.28,): a=np.linspace(0,2*np.pi,b.q(50,26,12),endpoint=False);b.m.rope(np.c_[NR*np.cos(a),np.full(len(a),y),CZ+NR*np.sin(a)],.12,4,.14,1.8,ROPE,[C['fir'],C['tan'],C['gold']],b.q(6,4,3),b.q(.35,.8,2.2),closed=True,vlen=.7)
    prof=lambda y:NR+.15+.75*np.sin(np.clip((y+1.)/5.4,0,1)*np.pi);door=lambda a,y:(np.abs((a+np.pi/2+np.pi)%(2*np.pi)-np.pi)<.25)&(y>-.2)&(y<2.5)
    view=lambda a,y:(np.abs((a-np.pi/2+np.pi)%(2*np.pi)-np.pi)<1.05)&(y>1.0)&(y<3.2);pt=lambda a,y,o=0:np.stack(np.broadcast_arrays((prof(y)+o)*np.cos(a),FL+y,CZ+(prof(y)+o)*np.sin(a)),-1)
    A=np.linspace(-np.pi/2,3*np.pi/2,b.q(74,38,20));Y_=np.linspace(-1.,1.05,b.q(7,4,3));Am=(A[1:]+A[:-1])/2;Ym=(Y_[1:]+Y_[:-1])/2;b.grid(pt(A[None],Y_[:,None]),WICK,C['tan']*.95,1.5,1.5,keep=~door(Am[None],Ym[:,None]))
    b.hub(0,FL,CZ);PA=np.linspace(-np.pi/2+.30,3*np.pi/2-.30,11);RT=4.12
    for k,a in enumerate(PA): b.bundle(np.array([pt(a,y,.02) for y in(-1.1,1.1,2.8,RT)]),.07,4,.075,[C['brown']*1.3,C['fir'],C['tan']],pitch=2.6,bands=[(t,('sun','rose','indigo')[k%3]) for t in(.42,.95)],n=14,bh=.2)
    for y,r_ in((1.08,.06),(RT-.08,.085)): a=np.linspace(-np.pi/2+(.27 if y<2 else 0),3*np.pi/2-(.27 if y<2 else 0),b.q(64,30,14));b.m.rope(pt(a,np.full(len(a),y),.03),r_*.8,3,r_,1.4,ROPE,[C['fir'],C['tan'],C['gold']],b.q(6,4,3),b.q(.3,.7,2.2),vlen=.6)
    for a in PA[::b.q(1,2,3)]: b.log([pt(a,RT-.05,.0),[0,FL+6.62,CZ]],.075,.05,C['brown']*1.3,n=3,sides=7,layer=ROPE,ends=False)
    for k in range(b.q(150,80,30)):                                          # twigs laid into the basket, as a bird would
        a0=rg.uniform(0,2*np.pi);y0=rg.uniform(-.85,.85);da=rg.uniform(.25,.6)*rg.choice([-1,1]);dy=rg.uniform(-.6,.6);t=np.linspace(0,1,b.q(6,4,3));a=a0+da*t;y=np.clip(y0+dy*t,-.95,1.0)
        if door(a,np.maximum(y,0)).any(): continue
        b.m.tube(pt(a,y,.05),.05*b.q(1,1.3,2.3),(ROPE,KNIT,WEAVE)[k%3],(C['brown']*1.3,C['tan'],C['fir'],C['gold'],C['indigo']*1.2,C['cream'])[k%6],b.q(5,4,3),vlen=.8,cap=True)
    for k in range(b.q(120,60,20)):                                          # the screen above: every twig tied to both rails
        a0=rg.uniform(0,2*np.pi);a=a0+rg.uniform(.12,.5)*rg.choice([-1,1])*np.linspace(0,1,b.q(5,4,3));y=np.linspace(1.04,RT-.06,len(a))
        if door(a,np.clip(y,0,2.4)).any() or view(a,np.full(len(a),2.)).any(): continue
        b.m.tube(pt(a,y,.04),.038*b.q(1,1.3,2.3),(ROPE,KNIT,WEAVE)[k%3],(C['brown']*1.3,C['tan'],C['fir'],C['gold'],C['indigo']*1.2,C['cream'])[k%6],b.q(5,4,3),vlen=.8)
    if l==0: b.wall(pt(np.linspace(-np.pi/2+.27,3*np.pi/2-.27,40),np.zeros(40),-.15),3.,0)
    for s_ in(-1,1): q=pt(-np.pi/2+s_*.26*np.array([1,1,.75,0]),np.array([-.4,1.5,2.35,2.7]),.1);b.bundle(q,.07,3,.08,[C['indigo'],C['blue']],pitch=1.6,n=12)
    RC=[C['olive'],C['moss'],C['tan'],C['gold'],C['moss']*.8];b.thatch(lambda u,v:np.stack([6.3*(1-v)**.62*np.cos(u*2*np.pi),FL+3.05+3.7*v+.1*np.sin(u*2*np.pi*4),CZ+6.3*(1-v)**.62*np.sin(u*2*np.pi)],-1),7,72,lambda v:RC[int(v*4.99)],thick=.3,wave=.16)
    b.cushion(1.35,CZ+1.6,FL+.02,'sun',.4,.28);b.cushion(1.3,CZ-.4,FL+.02,'indigo',.4,.28)
    b.lamp([0,FL+3.2,CZ],[0,FL+5.8,CZ],2.4);[b.lamp([2.6*np.cos(a),FL+3.,CZ+2.6*np.sin(a)],[2.*np.cos(a),FL+4.9,CZ+2.*np.sin(a)],1.4) for a in(.5,2.6,4.2)]
    z0=-8.4;b.stair([[0,b.gh(0,z0)[0]+.02,z0],[0,FL,CZ-NR-.7]],1.8,rails=(1,1))
    [b.rail([[sg*.9,FL,CZ-NR-.72],[sg*1.5,FL,CZ-NR-.3]]) for sg in(-1,1)]
    for z in(-3.2,2.,5.2): y=(z-z0)/(CZ-NR-.75-z0)*(FL+.4)-.4;[b.log([[sg*1.2,b.gh(sg*1.2,z)[0]-.6,z],[sg*.8,y-.15,z]],.17,.14,C['brown']*1.3,n=3,layer=CHAIN) for sg in(-1,1)]
    for k in range(6): x,z=-5.6-1.15*(k%3)+.5*(k//3),2.+1.1*(k//3);g_=b.gh(x,z)[0];b.log([[x,g_-.1,z],[x+.05,g_+1.5+.3*(k%2),z]],.4,.38,(C['brown']*1.4,C['fir'],C['tan'])[k%3],n=3,sides=12)
    lived.weighted(b,globals());b.done()
b.finish()
