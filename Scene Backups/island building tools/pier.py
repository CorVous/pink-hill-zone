from common import *
import lived
b=Build('PierLoom',516.,73.,358.5);ss=lambda x:(lambda t:t*t*(3-2*t))(np.clip(x,0,1));ZE=48.;FL=.34
yc=lambda z:2.0-1.15*np.sin(np.pi*np.clip((z-19)/(ZE-19),0,1))
g=lambda x,z:b.gh(np.ravel(x),np.ravel(z)).reshape(np.shape(x));W=5.3
def cloth(u,v):
    u,v=np.broadcast_arrays(u,v);x=u*W;L=38.5+1.6*np.sin(u*5.+1)+.9*np.sin(u*13)+.4*np.sin(u*31);z=9.+(L-9.)*v;k=ss((z-9.)/8.5);return np.stack([x,(FL-.05)*(1-k)+yc(z)*k+.05*np.sin(x*1.3+z*.5)*k,z],-1)
nu,nv=33,86;S=cloth(np.linspace(-1,1,nu)[None],np.linspace(0,1,nv)[:,None]);h=S[...,1]-g(S[...,0],np.minimum(S[...,2],19.5));print('cloth above ground, min',h[S[...,2]<19].min().round(2))
w_=b.w(S[...,0].ravel(),S[...,2].ravel());q_=b.w(S[...,0].ravel()*.6,np.minimum(S[...,2],12+.12*(S[...,2]-12)).ravel());np.savez('bin/PierLoom_sheet.npz',P=np.stack([w_[0].reshape(S.shape[:2]),S[...,1]+b.y0,w_[1].reshape(S.shape[:2])],-1),Q=np.stack(q_,-1).astype(float),least=.92)
for l in range(3):
    b.lod(l)
    for sg in(-1,1):
        z=np.array([6.5,14,22,30,38,ZE+1.6]);x=sg*np.array([6.3,6.,5.85,5.8,5.8,5.8]);y=np.r_[g(x[:1],z[:1])[0]-1.,yc(z[1:])-.28];y[1]=1.;b.bundle(np.c_[x,y,z],.26,6,.2,[C['tan'],C['gold'],C['brown']*1.4,C['tan']*.85,C['fir'],C['gold']*.85],pitch=5.,bands=[(t,c) for t,c in zip(np.linspace(.06,.97,13),('rose','sun','blue')*5)],n=70,bh=.45)
        Z=np.linspace(13.5,36.2,24);b.rail(np.c_[np.full(24,sg*5.5),yc(Z)*ss((Z-9)/8.5)+FL*(1-ss((Z-9)/8.5)),Z]);b.rail([[sg*5.5,yc(36.2),36.2],[sg*1.0,yc(36.2),36.2]])
        # masts and stays
        K=np.array([[sg*7.6,g(np.array(sg*7.6),np.array(15.))-1.,15.],[sg*6.6,8,15.6],[sg*5.0,16.5,16.6]]);b.bundle(K,.32,6,.23,[C['indigo'],C['blue'],C['char'],C['indigo']*1.2],pitch=6.,bands=[(t,c) for t,c in zip(np.linspace(.12,.97,8),('sun','rose','ivory','sun','rose','ivory','sun','rose'))],n=34,bh=.5,taper=.7);(b.coltube(K,.55) if l==0 else 0)
        for k,z in enumerate((24.,31,38,ZE+1)): b.thread(K[-1]-UP*(.2+.3*k),[sg*5.85,yc(z)-.1,z],.06,(C['cream'],C['rose'])[k%2],sag=.25,n=b.q(8,4,3))
        for k,z in enumerate((-12.,-9.,-6.)): x=sg*(8+2.5*k);b.thread(K[-1]-UP*(.2+.3*k),[x,g(np.array(x),np.array(z)),z],.06,(C['peri'],C['blue'])[k%2],sag=.35,n=b.q(8,4,3))
        [tuft(b.f,K[-1]+[.2*np.cos(k*1.57),.05,.2*np.sin(k*1.57)],[np.cos(k*1.57)*.8,1,np.sin(k*1.57)*.8],1.3,('red','plum')[k%2],k) for k in range(4)]
    b.bundle([[-5.4,15.4,16.5],[0,15.2,16.5],[5.4,15.4,16.5]],.12,4,.14,[C['tan'],C['gold'],C['fir']],pitch=3.,n=30)
    for k in range(11): x=-4.5+.9*k;b.lamp([x,14.2-1.6*np.sin(np.pi*(k+.5)/11),16.5],[x,15.3,16.5],1.1) if k%2==0 else b.thread([x,15.3,16.5],[x,12.4+.9*np.sin(k),16.5],.05,C[('rose','peri','sun','muhly','indigo')[k%5]])
    b.bundle([[-6.8,yc(ZE)-.2,ZE],[0,yc(ZE)-.35,ZE],[6.8,yc(ZE)-.2,ZE]],.22,5,.18,[C['indigo'],C['cream'],C['blue'],C['indigo']*1.2,C['cream']],pitch=3.,n=34)
    # warp: lies under the cloth and runs on bare to the far beam
    n=b.q(96,60,26)
    for k in range(n): x=-W+2*W*(k+.5)/n;z=np.linspace(34.5,ZE,b.q(9,6,4));b.m.tube(np.c_[np.full(len(z),x),yc(z)-.09-.35*np.clip((39.5-z)/3.,0,1),z],.028*b.q(1,1.4,2.8),CORD,C['sun'] if k%9==4 else (C['peri'],C['blue'],C['lilac'])[k%3],b.q(4,3,3),vlen=.4);z2=yc(ZE)-4-5*((k*.618)%1);b.thread([x,yc(ZE)-.1,ZE+.2],[x+.1*np.sin(k),z2,ZE+.35],.028,C['sun'] if k%9==4 else (C['peri'],C['blue'],C['lilac'])[k%3])
    V=np.linspace(.12,.998,b.q(43,20,9))[:,None];b.grid(cloth(np.linspace(-1,1,b.q(17,9,5))[None],V)-UP*b.q(.09,.14,.2),HESS,C['tan']*.8,1.,1.,two=False,flip=False)
    b.grid(cloth(np.linspace(-1,1,b.q(17,9,5))[None],V)-UP*b.q(.10,.15,.21),HESS,C['tan']*.8,1.,1.,two=False,flip=True)
    for z in np.arange(23,47,4.): b.log([[-5.9,yc(z)-.42,z],[5.9,yc(z)-.42,z]],.12,.12,C['brown']*1.3,n=3,sides=8)
    e=cloth(np.linspace(-1,1,60),np.array(1.));b.m.rope(e+UP*.02,.05,3,.06,.9,CORD,[C['cream'],C['muhly'],C['rose']],b.q(5,4,3),b.q(.14,.4,1.4),vlen=.4)
    b.bundle([[-5.5,yc(41.5)+.12,41.6],[0,yc(41.5)+.16,41.4],[5.5,yc(41.5)+.12,41.6]],.06,3,.07,[C['plum'],C['fir']],pitch=1.6,n=20)
    # catwalk to the round lookout at the end
    Z=np.linspace(35.6,44.2,12);cw=np.c_[0*Z,yc(Z)+.07,Z]
    for k in range(b.q(26,13,5)): z=35.6+8.6*(k+.5)/b.q(26,13,5);b.box([0,yc(z)+.02,z],np.eye(3),[1.9,.1,8.6/b.q(26,13,5)-.02],PLANK,C[('gold','tan','ivory','pink')[k%4]]*.8)
    for sg in(-1,1): b.rail(cw+np.array([sg*.95,0,0])[None]) ;
    if l==0: b.solid(np.stack([cw-[1,0,0],cw+[1,0,0]],1))
    DY=yc(46.5)+.1;DZ=47.3;b.ringdeck(.3,3.4,DY,34,o=(0,DZ));b.hub(0,DY,DZ);a=np.linspace(-np.pi/2+.32,3*np.pi/2-.32,34);b.rail(np.c_[3.35*np.cos(a),np.full(34,DY),DZ+3.35*np.sin(a)])
    for a in np.arange(6)*np.pi/3: p=np.array([3.3*np.cos(a),DY,DZ+3.3*np.sin(a)]);b.bundle([p-UP*.5,p+UP*1.4,p+UP*3.25],.07,4,.075,[C['plum'],C['fir'],C['brown']*1.3],pitch=2.,bands=[(.6,'sun'),(.92,'rose')],n=10,bh=.2)
    rc=[C['sun'],C['gold'],C['coral']*.9,C['rose'],C['muhly']];b.thatch(lambda u,v:np.stack([4.3*(1-v)**.85*np.cos(u*2*np.pi),DY+2.6+2.9*v**1.2,DZ+4.3*(1-v)**.85*np.sin(u*2*np.pi)],-1),5,52,lambda v:rc[int(v*4.99)],thick=.22);b.lamp([0,DY+2.7,DZ],[0,DY+4.8,DZ],2.)
    a=np.linspace(0,2*np.pi,b.q(40,20,8),endpoint=False);b.m.rope(np.c_[3.3*np.cos(a),np.full(len(a),DY+3.12),DZ+3.3*np.sin(a)],.05,3,.06,1.,ROPE,[C['fir'],C['tan']],b.q(5,4,3),b.q(.3,.6,2.),closed=True,vlen=.5);b.cushion(-2.35,DZ+.75,DY,'rose',.36,.26);b.cushion(-.6,DZ+2.45,DY,'indigo',.36,.26)
    # gatehouse on the shore
    b.planks(-4.4,4.4,.6,9.2,FL,'x',w=.38,dim=.8);b.stair([[0,b.gh(0,-1.1)[0]+.02,-1.1],[0,FL,.6]],3.2,rails=(0,0))
    for sg in(-1,1):
        for z in(1.,5.,9.): b.bundle([[sg*4.3,-1.2,z],[sg*4.25,2,z],[sg*4.1,4.,z]],.17,5,.13,[C['tan'],C['gold'],C['brown']*1.4],pitch=4.,bands=[(t,c) for t,c in((.35,'blue'),(.6,'sun'),(.9,'rose'))],n=14,bh=.32)
        b.wallseg((sg*4.3,1.),(sg*4.3,9.),FL,1.1,WICK,C['ivory']*.9,base=-1.4);b.bundle([[sg*4.15,3.95,-.6],[sg*4.15,3.9,5],[sg*4.15,3.95,10.4]],.1,4,.12,[C['indigo'],C['blue']],pitch=2.4,n=26)
        b.pad([sg*3.6,FL+.42,3.],.8,3.2,.16,C['rose'] if sg>0 else C['blue']);b.pad([sg*3.6,FL+.42,7.],.8,3.2,.16,C['sun'] if sg>0 else C['teal']);b.box([sg*3.6,FL+.21,5.],np.eye(3),[.75,.42,7.4],PLANK,C['fir']*1.1)
        rc2=[C['coral']*.9,C['rose'],C['muhly'],C['lilac'],C['peri']];b.thatch(lambda u,v,sg=sg:np.stack([sg*5.5*(1-v)+0*u,3.5+4.4*v**1.1+.5*(2*u-1)**2,-1.6+12.8*u],-1),6,60,lambda v:rc2[int(v*4.99)],thick=.28)
    z=np.linspace(-1.9,11.5,7);b.bundle(np.c_[0*z,7.85+.5*((z-4.8)/6.4)**2,z],.14,4,.13,[C['cream'],C['indigo'],C['tan']],pitch=2.6,n=40)
    for z in(1.,5.,9.): b.log([[-4.2,4.,z],[0,7.6,z],[4.2,4.,z]],.1,.1,C['brown']*1.3,n=4,sides=7,ends=False);b.lamp([0,4.1,z],[0,7.4,z],1.8)
    b.mast(-10.5,-4.,9.,[C['indigo'],C['blue'],C['char']]);lived.pier(b,globals());b.done()
b.finish()
