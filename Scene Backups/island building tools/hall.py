from common import *
import lived
b=Build('BundleHall',28.,84.,195.,y0=pads.PADS['hall'][5])
Wd,Ht,Z0,Z1=5.1,9.6,-13.,13.;N=9;zs=np.linspace(Z1,Z0,N)
prof=lambda a:np.stack([np.cos(a)*Wd*(1+.06*np.sin(a)),np.sin(a)**.72*Ht],-1)       # tall reed-hall arch
def skin(a,z,o=0.): a,z=np.broadcast_arrays(a,z);p=prof(a)*(1-o/6);return np.stack([p[...,0],p[...,1],np.broadcast_to(z,p[...,0].shape)],-1)
S=[C['ivory'],C['tan'],C['mauve'],C['gold'],C['ivory']*.9,C['pink'],C['tan']*.85];S2=[C['gold'],C['brown']*1.3,C['tan'],C['gold']*.8,C['tan']*.9,C['brown']*1.5]
dye=('rose','ivory','blue','sun','ivory','teal','rose','ivory','sun')
for l in range(3):
    b.lod(l)
    for i,z in enumerate(zs):
        a=np.linspace(-.03,np.pi+.03,15);a=np.clip(a,.0,np.pi);K=np.c_[prof(a),np.full(15,z)];K[0,1]=K[-1,1]=-.7;end=i in(0,N-1);R=(.5,.22) if end else (.3,.16)
        b.bundle(K,R[0],7,R[1],S if i%2==0 else S2,pitch=9.,bands=[(t,dye[(i*2+j)%9]) for j,t in enumerate(np.linspace(.07,.93,11 if end else 9))],n=56,bh=.55 if end else .4)
    q=b.q(6,4,3)
    for i in range(N-1):
        z=np.linspace(zs[i],zs[i+1],4)[:,None]
        for sg in(0,1):
            f=(lambda t:t) if sg==0 else (lambda t:np.pi-t)
            A=lambda h0,h1,n:f(np.linspace(h0,h1,n))[None]                    # angle bands up the side
            b.grid(skin(A(.0,.10,3),z,.22),WICK,C['plum']*1.1,1.1,1.1,lit=0.)
            b.grid(skin(A(.36,.78,q+2),z,.22),REED,(C['tan'] if i%2 else C['gold'])*.95,1.6,1.6)
            b.grid(skin(A(.78,.86,3),z,.2),WICK,C[('rose','blue')[i%2]],1.1,1.1)
            b.grid(skin(A(.86,np.pi/2,q+2),z,.22),MAT,C['tan']*(.82+.1*(i%2)),1.7,1.7)
            # open lattice that lets the lamplight out
            n=b.q(9,6,3)
            for k in range(-n,n*2):
                for dr in(-1,1):
                    t=np.linspace(0,1,b.q(5,4,3));zz=(k+dr*t*n*.9)/n;ok=(zz>=-.001)&(zz<=1.001)
                    if ok.sum()<2: continue
                    b.twig(skin(f(.10+.26*t[ok]),zs[i]+(zs[i+1]-zs[i])*zz[ok],.22),.035*b.q(1,1.3,2.2),C['ivory'] if dr>0 else C['gold'])
    for y_ in(.36,.10,.78,np.pi/2):                                         # long poles tie the arches together
        for sg in((0,1) if y_<1.5 else (0,)): a=y_ if sg==0 else np.pi-y_;b.bundle(skin(np.full(6,a),np.linspace(Z1+.4,Z0-.4,6),.35),.07,3,.075,[C['indigo'],C['blue'],C['indigo']*1.2],pitch=2.2,n=30,vlen=.6)
    # ends: columns, lattice, doorway with a fringe
    for e,(z,o) in enumerate(((Z1-.1,1),(Z0+.1,-1))):
        cx=(-3.3,-1.35,1.35,3.3)
        for j,x in enumerate(cx): top=Ht*(1-(abs(x)/Wd)**2.6)**.36-.25;b.bundle([[x,-.7,z],[x,top*.5,z],[x*.98,top,z]],.2,6,.135,S2,pitch=6.,bands=[(t,dye[(j+k*2)%9]) for k,t in enumerate(np.linspace(.08,.95,7))],n=24)
        n=b.q(26,18,9)
        for k in range(-n,n*2):
            for dr in(-1,1):
                y=np.linspace(0,9.6,b.q(26,16,8));x=-5+10*k/n+dr*y*.62;lim=np.where(y<Ht,(1-np.clip(y/Ht,0,1)**(1/.36))**(1/2.6)*Wd-.3,0);ok=(np.abs(x)<lim)&~((np.abs(x)<1.3)&(y<(3.6 if e==0 else 2.9)))
                r=np.where(ok)[0]
                for g in np.split(r,np.where(np.diff(r)>1)[0]+1) if len(r) else []:
                    if len(g)>1: b.twig(np.c_[x[g],y[g],np.full(len(g),z-o*.12)],.04*b.q(1,1.3,2.),C['ivory'] if dr>0 else C['cream']*.9)
        for y_,c in((3.75,'indigo'),(6.3,'indigo')): w=3.5 if y_<5 else 3.25;b.bundle([[-w,y_,z+o*.2],[0,y_-.06,z+o*.24],[w,y_,z+o*.2]],.1,4,.1,[C[c],C['blue'],C[c]*1.2,C['indigo']],pitch=1.8,n=20,vlen=.7)
        if l<2:
            for k in range(b.q(46,20)): x=-1.2+2.4*(k+.5)/b.q(46,20);ln=.75+.25*np.sin(k*2.1)+.35*(x/1.2)**2;b.thread([x,3.68,z+o*.2],[x+.02*np.sin(k),3.68-ln,z+o*.2],.022,C[('rose','muhly','cream')[k%3]])
        if l==0: b.wall([[-5,0,z],[-1.35,0,z]],4.);b.wall([[1.35,0,z],[5,0,z]],4.)
    if l==0:
        for sg in(-1,1): b.wall([[sg*4.95,0,Z0],[sg*4.95,0,Z1]],4.5,-.5)
    # inside
    b.planks(-4.75,4.75,Z0-.6,Z1+.9,.09,'x',w=.42,dim=.72)
    b.grid(np.stack([np.stack([np.linspace(-1.1,1.1,2),np.full(2,.12),np.full(2,z)],1) for z in np.linspace(Z0+1,Z1-.6,9)]),WICK,np.stack([np.tile(C[c],(2,1)) for c in('rose','muhly','plum','rose','sun','rose','plum','muhly','rose')]),1.1,1.1,two=True)
    for sg in(-1,1):
        for j in range(8):
            z=(zs[j]+zs[j+1])/2;b.box([sg*3.95,.3,z],np.eye(3),[1.1,.36,2.5],PLANK,C['fir']*1.1);b.pad([sg*3.95,.5,z],1.05,2.4,.2,C[('rose','blue','sun','mauve','teal','muhly','indigo','coral')[(j+(sg>0)*3)%8]])
        if l==0: b.solid(np.array([[[sg*3.4,0,Z0+.4],[sg*3.4,0,Z1-.4]],[[sg*3.4,.6,Z0+.4],[sg*3.4,.6,Z1-.4]],[[sg*4.6,.6,Z0+.4],[sg*4.6,.6,Z1-.4]]]))
    for j in range(8):
        for x in((-1.9,1.9) if j%2 else (0.,)): z=(zs[j]+zs[j+1])/2;y=4.4+.5*np.sin(j*2.);b.lamp([x,y,z],[x*.9,Ht-.5-.25*abs(x),z],1.9)
    for x,z in((-8.6,14.5),(8.6,14.5)): b.mast(x,z,10.5,[C['indigo'],C['blue'],C['indigo']*1.25,C['char'],C['indigo'],C['peri']*.8])
    lived.hall(b,globals());b.done()
b.finish()
