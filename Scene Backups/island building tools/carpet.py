from common import *
import lived
b=Build('CarpetLoom',-453.,-244.,185.4);F=9.6;XR=13.4;ZR=4.3;TH=13.4
g=lambda x,z:b.gh(np.ravel(x),np.ravel(z)).reshape(np.shape(x))
def cloth(u,v,o=0.):
    """u -1..1 across, v 0 at the loom .. 1 out on the ground"""
    u,v=np.broadcast_arrays(u,v);x=u*(10.1+3.6*v**1.6);z=1.1+13.2*v**.85+.5*np.sin(u*4.)*v;T=6.0+.55*np.sin(u*7.+1)+.3*np.sin(u*17.);G=g(x,z);y=G-.12*v**3+(T-G)*(1-v)**2.5+.22*np.sin(u*9+z*.5)*np.sin(np.pi*v)**2*(1-v);return np.stack([x,y-o,z],-1)
S=cloth(np.linspace(-1,1,73)[None],np.linspace(0,1,46)[:,None]);w_=b.w(S[...,0].ravel(),S[...,2].ravel());np.savez('bin/CarpetLoom_sheet.npz',P=np.stack([w_[0].reshape(S.shape[:2]),S[...,1]+b.y0,w_[1].reshape(S.shape[:2])],-1))
XZ=np.linspace(-15,15,121);RZ=b.rimz(XZ)
for l in range(3):
    b.lod(l)
    # four great posts, beams
    for i,(x,z) in enumerate(((-12.1,-3.2),(12.1,-3.2),(-12.1,3.2),(12.1,3.2))):
        bx,bz=x*1.09,z*1.25;G=b.gh(bx,bz)[0];b.bundle([[bx,G-1.,bz],[(x+bx)/2,(G+F)/2,(z+bz)/2],[x,F-.4,z]],.62,7,.34,[C['tan'],C['gold'],C['brown']*1.4,C['tan']*.85,C['gold']*.85],pitch=7.,bands=[(t,c) for t,c in zip(np.linspace(.12,.92,8),('rose','sun','blue','sun','rose','blue','sun','rose'))],n=34,bh=.6)
        if l==0: b.coltube([[bx,G-1,bz],[x,F-.4,z]],1.)
        G2=b.gh(bx,bz+np.sign(z)*3.4)[0];b.log([[bx,G2-.5,bz+np.sign(z)*3.4],[x,F*.62,z]],.3,.24,C['brown']*1.3,n=6,layer=CHAIN)
        b.log([[x*.98,F-4.2,z],[x*.72,F-.8,z]],.24,.2,C['fir'],n=5,layer=CHAIN)
    for z in(-3.4,3.4):
        for y,R,S3 in((F-.42,.2,[C['gold'],C['tan'],C['gold']*.85]),(F-1.02,.22,[C['indigo'],C['blue'],C['indigo']*1.2,C['char']])): b.bundle([[-XR-1.6,y,z],[0,y-.07,z],[XR+1.6,y,z]],R,5,.18,S3,pitch=3.,n=70)
    for x in np.linspace(-XR+.6,XR-.6,b.q(11,7,4)): b.log([[x,F-.2,-ZR-.5],[x,F-.2,ZR+.5]],.16,.16,C['fir'],n=3,sides=8)
    b.planks(-XR-2.6,XR+2.6,-ZR-.1,ZR+.1,F,'x',w=.36,dim=.8)
    # walls, windows, doors
    W_=C['ivory']*.9;fw=[(XR+x,1.7,2.35,.75) for x in np.linspace(-11,11,7)];bw=[(XR+x,1.7,2.35,.75) for x in(-11.4,-1.5,3,7.5,11.5)]
    b.wallseg((-XR,ZR),(XR,ZR),F,TH-F,WICK,W_,fw);b.wallseg((-XR,-ZR),(XR,-ZR),F,TH-F,WICK,W_,bw+[(XR-7.,2.,2.75,0)])
    for sg in(-1,1): b.wallseg((sg*XR,-ZR),(sg*XR,ZR),F,TH-F,WICK,W_*.95,[(ZR,2.2,2.75,0)])
    def arch(c,r,o,w,h):                                                      # open windows: look out over the weaving
        c,r,o=map(lambda v:np.asarray(v,float),(c,r,o));t=np.linspace(0,np.pi,b.q(11,7,4));P=np.r_[[c+r*w/2],c+UP*(h-w/2)+r*(np.cos(t)*w/2)[:,None]+UP*(np.sin(t)*w/2)[:,None],[c-r*w/2]];b.m.rope(P+o*.06,.07,3,.075,.9,ROPE,[C['indigo'],C['blue'],C['char']],b.q(6,4,3),b.q(.15,.4,2.),vlen=.5)
        a,e=P[1:len(t)+1],c+UP*h;hd=np.array([e+r*x for x in(w/2,-w/2)]);Q=np.stack([a,np.stack([c+r*((p-c)@r)+UP*(h+.02) for p in a])]);b.grid(Q,WICK,W_,1.3,1.3)
        if l<2: b.twig([c+o*.03,c+UP*h+o*.03],.035,C['plum']);b.twig([c+r*w/2+UP*h*.5+o*.03,c-r*w/2+UP*h*.5+o*.03],.035,C['plum']);b.log([c+r*w*.62+o*.06,c-r*w*.62+o*.06],.09,.09,C['plum'],n=2,sides=7,layer=ROPE)
    for t,w,h,s_ in fw: arch([-XR+t,F+s_,ZR],[1,0,0],[0,0,1],w,h)
    for t,w,h,s_ in bw: arch([-XR+t,F+s_,-ZR],[1,0,0],[0,0,-1],w,h)
    for x in np.linspace(-XR,XR,8):
        for z in(-ZR,ZR): b.bundle([[x,F-.1,z],[x,F+2,z],[x,TH+.1,z]],.11,4,.1,[C['brown']*1.3,C['tan'],C['fir']],pitch=3.,bands=[(.2,'sun'),(.9,'rose')],n=12,bh=.26)
    for sg in(-1,1):                                                         # balconies at both ends
        x=sg*(XR+2.5);b.rail([[sg*XR,F,-ZR],[x,F,-ZR],[x,F,ZR],[sg*XR,F,ZR]])
    # roof of pink grass
    def RF(sd):
        def f(u,v): x=-XR-2.3+(2*XR+4.6)*u;k=(x/(XR+2.3))**2;return np.stack([x,TH-.75+.75*k+(5.2+.5*k)*v**1.06,sd*(ZR+1.9)*(1-v)],-1)
        return f
    rc=[C['muhly'],C['rose'],C['muhly2'],C['lilac'],C['muhly'],C['plum']*1.35]
    for sd in(-1,1): b.thatch(RF(sd),6,130,lambda v:rc[int(v*5.99)],thick=.3,wave=.16)
    for sg in(-1,1): z=np.linspace(-ZR,ZR,9);b.grid(np.stack([np.c_[np.full(9,sg*XR),np.full(9,TH-.05),z],np.c_[np.full(9,sg*XR),TH+4.9*(1-np.abs(z)/(ZR+1.6)),z]]),REED,C['tan']*.9,1.4,1.4)
    x=np.linspace(-XR-2.6,XR+2.6,9);b.bundle(np.c_[x,TH+4.45+1.25*(x/(XR+2.3))**2,0*x],.2,5,.17,[C['cream'],C['indigo'],C['tan'],C['ivory']],pitch=3.4,n=80)
    for x in np.linspace(-XR+1,XR-1,b.q(9,5,3)): b.log([[x,TH-.2,-ZR-1.],[x,TH+4.2,0],[x,TH-.2,ZR+1.]],.1,.1,C['brown']*1.3,n=4,sides=7,ends=False)
    x=np.linspace(-XR,XR,b.q(29,15,5));ry_=TH-.75+.75*(x/(XR+2.3))**2+(5.2+.5*(x/(XR+2.3))**2)*(1-ZR/(ZR+1.9))**1.06+.06
    for sd in(-1,1): z=np.full(len(x),sd*ZR);b.grid(np.stack([np.c_[x,np.full(len(x),TH-.02),z],np.c_[x,ry_,z]]),WICK,W_,1.3,1.3);b.bundle(np.c_[x,ry_-.06,z*.985][::b.q(2,2,1)],.07,3,.09,[C['fir'],C['tan']],pitch=2.4,n=44)
    for x_ in np.linspace(-XR,XR,8):
        for z_ in(-ZR,ZR): b.log([[x_,TH-.1,z_],[x_,float(np.interp(x_,x,ry_)),z_]],.14,.14,C['brown']*1.3,n=2,sides=8)
    # inside: yarn, benches, lamps
    for i,x in list(enumerate((-11.6,7.35,12.4,12.5,-1.6)))[:b.q(5,5,0)]: b.spool(x,F,(-3.75,-3.75,-4.0,2.4,-3.75)[i],.36,1.05+.25*(i%3),C[('rose','indigo','sun','teal','muhly','lilac','coral','peri','moss','mauve')[i]])
    for x in(-7.4,0,7.4): b.box([x,F+.42,2.9],np.eye(3),[3.2,.1,.75],PLANK,C['fir']*1.1);b.pad([x,F+.47,2.9],3.1,.7,.14,C[('rose','blue','sun')[int(x/7)+1]]);[b.box([x+k,F+.2,2.9],np.eye(3),[.12,.4,.6],PLANK,C['fir']) for k in(-1.3,1.3)]
    for i in range(7): b.lamp([-11+i*3.65,F+2.9+.25*(i%2),.2*(-1)**i],[-11+i*3.65,TH+3.,0],1.7)
    # warp, heddles, half-woven cloth
    n=b.q(150,84,36)
    for k in range(n):
        u=-1+2*(k+.5)/n;p=cloth(np.array(u),np.array(.0));t=np.linspace(0,1,2)[:,None];c=C['sun'] if k%12==5 else (C['peri'],C['lilac'],C['blue'],C['mauve'])[k%4];b.thread([u*10.1,F-1.1,2.9],p-UP*.3,.028,c)
    for y,c,r in((8.1,'cream',.13),(7.45,'plum',.1)): f=(F-1.1-y)/(F-1.1-6);z=2.9-1.8*f;b.bundle([[-10.9,y,z],[0,y-.04,z+.02],[10.9,y,z]],.09,3,r*.7,[C[c],C['tan']],pitch=1.6,n=44)
    V=np.linspace(0,1,b.q(46,16,8))[:,None];b.grid(cloth(np.linspace(-1,1,b.q(73,25,13))[None],V,.10)-UP*np.sin(np.pi*np.clip(V,0,1))[...,None]*b.q(.05,.3,.6),HESS,C['tan']*.75,1.,1.,two=False,flip=True)
    for sg in(-1,1): p=cloth(np.array(sg*1.),np.linspace(0,.97,40));b.m.rope(p+UP*.02,.07,3,.085,1.4,ROPE,[C['tan'],C['cream'],C['gold']],b.q(6,4,3),b.q(.2,.5,2.),vlen=.6)
    p=cloth(np.linspace(-1,1,80),np.array(0.));b.m.rope(p,.05,3,.07,1.,CORD,[C['cream'],C['muhly'],C['rose']],b.q(5,4,3),b.q(.14,.4,1.6),vlen=.4)
    # loose threads run on over the rim and fall
    n=b.q(110,60,26)
    for k in range(n):
        x=-13.3+26.6*(k+.5)/n;R=float(np.interp(x,XZ,RZ));z=np.r_[np.linspace(R-5.5-1.5*np.sin(k*2.3),R-.1,b.q(7,4,3))];X=x+.18*np.sin(z*.9+k);y=g(X,z)+.07+.05*np.sin(z*2+k);ln=6+9*((k*.618)%1);P=np.r_[np.c_[X,y,z],[[x,y[-1]-.35,R+.45],[x,y[-1]-ln*.5,R+.75+.1*np.sin(k)],[x+.2*np.sin(k*3),y[-1]-ln,R+.8]]];b.m.tube(P,.035*b.q(1,1.4,2.8),CORD,C['sun'] if k%9==4 else (C['peri'],C['lilac'],C['blue'])[k%3],b.q(4,3,3),vlen=.5)
    # sweeping side threads pegged into the ground
    for sg in(-1,1):
        for k in range(b.q(9,9,5)): a=[sg*12.3,F-1.2-k*.55,3.2-.1*k];X_=sg*(21.+1.6*k*.6);Z=-3.+k*1.5;b.thread(a,[X_,b.gh(X_,Z)[0]-.05,Z],.035,(C['peri'],C['blue'])[k%2],sag=1.0+.12*k,n=b.q(12,7,4))
    # stairs along the back
    G=b.gh(10.6,-6.3)[0];b.stair([[10.6,G+.02,-6.3],[-5.2,F,-6.3]],1.7,rails=(1,1));b.planks(-9.,-5.2,-7.3,-ZR-.1,F,'x',w=.36,dim=.8);b.rail([[-5.2,F,-7.15],[-9.,F,-7.15],[-9.,F,-ZR]]);b.rail([[-5.2,F,-5.45],[-5.2,F,-ZR]])
    for x in(-8.6,-5.6,-.5): h_=F if x<-5 else F*(10.6-x)/15.8;b.log([[x,b.gh(x,-7.)[0]-.6,-7.],[x,h_-.15,-7.]],.17,.15,C['brown']*1.3,n=3,layer=CHAIN)
    b.mast(-18.2,-3.,10.5,[C['indigo'],C['blue'],C['char'],C['indigo']*1.2]);lived.carpet(b,globals());b.done()
b.finish()
