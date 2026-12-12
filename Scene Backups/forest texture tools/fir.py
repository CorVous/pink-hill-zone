import sys; sys.path.insert(0,'tools'); from cards import *
# conifer sprays -> dusky sage with blue shadows and rosy-gold new growth, plum twigs
sp=tint(sprites('LeafSet019','R'),'1c2440','5c7468','b9b88e',keep=.35)
print(len(sp),[x['m'].shape for x in sp])
tw=taper(strip(S+'metasequoia_bark/metasequoia_bark_diff_2k.jpg',(128,1024),('2a1230','6a3a56','b07888')),.8,.12)
N=2048; cv=Canvas(N,N)
for half in(0,1):
    y0=half*N/2; cy=y0+N/4
    f=lambda t:np.array([20+t*(N-330),cy+(-28 if half==0 else 34)*np.sin(t*2.6)])
    def side(t,s,layer):
        b=f(t); L=(430-250*t**1.5)*(.55+.45*min(1,t/.16+.2))*rng.uniform(.85,1.1); L=min(L,N/4-18)
        an=np.radians(rng.uniform(44,64)-14*t); d=np.array([np.cos(an),s*np.sin(an)]); e=b+d*L*1.12; e[1]=np.clip(e[1],y0+10,y0+N/2-10)
        m=b+d*L*.55+np.array([-.10*L,s*.05*L]); q=sp[rng.integers(1,len(sp))]; w=L*q['m'].shape[1]/q['m'].shape[0]*1.05
        cv.curve(q,[b,m,e],w,shade=.55 if layer==0 else .8,tip_shade=.85 if layer==0 else 1.15,flip=rng.random()<.5,tilt=(0,-s*.25))
    for layer,n in((0,13),(1,15)):
        for i in range(n):
            t=.1+.84*(i+rng.uniform(.1,.9))/n
            for s in(-1,1):
                if rng.random()<(.82 if layer==0 else .92): side(t,s,layer)
    cv.curve(tw,[f(0),f(.33)+[0,-6],f(.66),f(1)],46)
    e=f(.93); cv.curve(sp[1],[e,e+[140,4],[N-14,e[1]+rng.uniform(-20,20)]],150,.85,1.2)
    for i in range(16):     # a few short sprays over the twig so it isn't a bare pole
        t=.2+.75*i/16; b=f(t); s=1 if i%2 else -1; cv.curve(sp[0],[b,b+[70,s*22],b+[150,s*60]],70,.85,1.15)
cv.out('Fir_Bough')
