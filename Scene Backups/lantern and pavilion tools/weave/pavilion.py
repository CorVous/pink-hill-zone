import numpy as np,sys
sys.path[:0]=['weave','trail']
from kit import *
from scipy.spatial import Voronoi
H=np.fromfile('trail/height.bin','<f4').reshape(1201,1201).astype(float);O=np.array([-203.,154.])
def gh(x,z):
    x=np.atleast_1d(x)+O[0]+600;z=np.atleast_1d(z)+O[1]+600;i,j=np.floor(x).astype(int),np.floor(z).astype(int);u,w=x-i,z-j;return (H[j,i]*(1-u)+H[j,i+1]*u)*(1-w)+(H[j+1,i]*(1-u)+H[j+1,i+1]*u)*w-Y0
Y0=0.;Y0=gh(0,0)[0];print('base height',Y0)
rng=np.random.default_rng(12);C=dict(gold='#c6a272',white='#ead3b0',pink='#e09a94',rose='#b8445a',blue='#4a569a',indigo='#343c7c',brown='#4a4450',tan='#cdb07a',olive='#6d7d3c',moss='#8b9a4a',cream='#e6d2b4',teal='#8b9468',plum='#633647',orange='#e0823a',coral='#d9672f',mauve='#a8858c',fir='#8d5560')
C={k:srgb(v) for k,v in C.items()};M6=np.arange(6)*np.pi/3
lift=max(gh(14*np.cos(a),14*np.sin(a))[0] for a in np.linspace(0,6.28,40));base=max(0,lift)*.6;print('lift',lift)
R=lambda a:14.3-1.7*np.sin(3*a)**2
rim=lambda a:base+5.9+1.5*np.abs(np.sin(3*a))**1.3
TOP=base+12.6
def can(rho,a):
    """height of the canopy: pulled up to the middle mast, slung between the rim and the top"""
    s=np.clip(rho,0,1);return rim(a)+(TOP-rim(a))*((1-s)**2.05)-.35*np.sin(np.pi*np.clip(s*1.15-.15,0,1))*(.6+.4*np.cos(6*a))
def build(lod):
    leaf=Mesh();m=Mesh();g=Mesh();net=Mesh();sd=[4,4,3][lod]
    # crocheted net: the edges of relaxed Voronoi cells, drawn on the canopy
    r_=np.random.default_rng(5);n=1500;p=np.c_[np.sqrt(r_.uniform(0,1,n)),r_.uniform(0,2*np.pi,n)];p=np.c_[p[:,0]*np.cos(p[:,1]),p[:,0]*np.sin(p[:,1])]
    big=np.array([[.56*np.cos(a),.56*np.sin(a)] for a in M6+np.pi/6]);br=.17              # rings of big openings, like a doily
    for it in range(12):
        q=p[np.hypot(*p.T)>.4];o=q*((2-np.hypot(*q.T))/np.hypot(*q.T))[:,None];v=Voronoi(np.r_[p,o]);c=np.array([v.vertices[v.regions[v.point_region[i]]].mean(0) for i in range(len(p))]);h=np.hypot(*c.T);c[h>.985]*=(.985/h[h>.985])[:,None]
        for b in big: d=c-b;l=np.hypot(*d.T);w=l<br;c[w]=b+d[w]/l[w][:,None]*(br*(.55+.45*l[w]/br))[:,None]
        p=c
    q=p[np.hypot(*p.T)>.4];o=q*((2-np.hypot(*q.T))/np.hypot(*q.T))[:,None];v=Voronoi(np.r_[p,o])
    def P3(q): s=np.hypot(*q.T);a=np.arctan2(q[:,1],q[:,0]);rr=.5+(R(a)-.5)*s;return np.c_[rr*np.cos(a),can(s,a),rr*np.sin(a)]
    cnt=0
    for (i,j) in v.ridge_vertices:
        if i<0 or j<0:continue
        a,b=v.vertices[i],v.vertices[j];ra,rb=np.hypot(*a),np.hypot(*b)
        if min(ra,rb)>1:continue
        if max(ra,rb)>1: a,b=(a,b) if ra<rb else (b,a);b=b/np.hypot(*b)
        if np.hypot(*(a-b))<.004:continue
        k=[4,3,2][lod];u=np.linspace(0,1,k)[:,None];l=a+(b-a)*u;Q=P3(l);s=np.hypot(*l.T).mean();w=(.058+.03*s)*(1+.1*np.sin(i*7.1))
        e=np.abs(2*u[:,0]-1);rr=w*(1+.75*e**3) if lod<2 else w*1.3
        an=np.arctan2(l[:,1].mean(),l[:,0].mean());f=np.clip((s-.1)/.85,0,1);patch=.5+.5*np.sin(3*an+5*s+1.3)*np.sin(9*s-2*an);gr=np.clip(1.6*np.sin(2*an+3.1*s+.6)*np.sin(5.2*s+an+1.)+.35*np.sin(7*an-6*s)-.25,0,1);col=C['orange']*(1-.5*f)+C['coral']*.5*f;col=col*(1-gr)+C['moss']*gr;col=col*(1+.09*np.sin(i*12.9+j*4.1))
        net.tube(Q,rr,KNIT,col,sd,reps=1,vlen=.34,lit=0.);cnt+=1
    # mast tops, feet
    top=np.c_[R(M6)*np.cos(M6),rim(M6)+.45,R(M6)*np.sin(M6)];fx=16.4*np.cos(M6),16.4*np.sin(M6);foot=np.c_[fx[0],[gh(x,z)[0]-.5 for x,z in zip(*fx)],fx[1]]
    def band(p0,d,t,L,rad,h,c): m.lathe(p0+d*t*L-d*h/2,[(rad*.86,0),(rad,.06),(rad*1.04,h/2),(rad,h-.06),(rad*.86,h)],COIL,C[c],[16,10,8][lod],4.,.42,d)
    lv=leaf
    def trunk(K,r0,r1,vl,layer,col,n,sd_,fl=0.): u=np.linspace(0,1,n);m.tube(cr(np.array(K),n-1),r0+(r1-r0)*u**.8,layer,col,sd_,reps=1.,vlen=vl,flute=fl)
    def netwrap(K,r0,r1,tu,n,k=5):                                              # the orange net that grows over a net canopy's trunk
        u=np.linspace(0,1,n);c=cr(np.array(K),n-1);d=nz(np.gradient(c,axis=0));X=nz(np.cross(d,[.2,.1,1.]));Z=np.cross(X,d);rr=(r0+(r1-r0)*u**.8)+.02
        for g in range(k):
            for sg in(-1,1): f=2*np.pi*g/k+sg*u*tu*2*np.pi+.25*np.sin(u*23+g*2+sg);m.tube(c+(X*np.cos(f)[:,None]+Z*np.sin(f)[:,None])*rr[:,None],.05+.018*np.sin(u*41+g),KNIT,C['orange']*(1-.25*(g%2))+C['moss']*.22*(g%2),[4,3,3][lod],vlen=.5)
    for i in range(6):
        a,b=foot[i],top[i]+(top[i]-foot[i])/8*.35;out=np.array([np.cos(M6[i]),0,np.sin(M6[i])]);K=[a,a*.66+b*.34+out*.18,a*.3+b*.7-out*.05,b]
        if i%2==0: trunk(K,.62,.36,2.6,ROPE,C['olive'],[26,14,7][lod],[14,9,5][lod]);(netwrap(K,.62,.36,1.5,[60,34,16][lod]) if lod<2 else None)
        else:                                                                   # bound in coils of bark like a knot tree: indigo, charcoal, straw
            n=[150,60,12][lod];u=np.linspace(0,1,n);c=cr(np.array(K),n-1);f=(u*27)%1;k_=np.minimum((u*27).astype(int),26);cs=np.array([C[('indigo','indigo','blue','brown','brown','tan','tan','indigo','blue')[(q//2+i)%9]]*(1+.12*np.sin(q*5.)) for q in k_]);rr=(.64-.26*u)*(.90+.16*np.sqrt(np.clip(1-(2*f-1)**2,0,1)) if lod<2 else 1.)*(1+.05*np.sin(k_*3.7));m.tube(c,rr,COIL,cs,[14,9,5][lod],reps=1.,vlen=1.1)
        m.disc(b+nz(b-a)*.02,.36,C['gold'],nz(b-a),n=[14,9,5][lod]);sz=1.5 if i%2==0 else 1.25
        tuft(lv,b+[0,.05,0],[out[0]*.35,1,out[2]*.35],sz,('red','olive')[i%2],i);tuft(lv,b+out*.35-[0,.25,0],out+np.array([0,.4,0]),.85,('olive','red')[i%2],i+9,3)
    # the middle: a whole net canopy tree, its boughs holding the net up
    ct=np.array([0,TOP+1.2,0.]);FK=base+5.6;K=[[0,-.6,0],[.14,FK*.35,.05],[-.06,FK*.75,-.08],[0,FK,0]];trunk(K,.95,.62,3.4,ROPE,C['olive'],[30,16,8][lod],[18,11,6][lod])
    if lod<2:netwrap(K,.95,.62,1.6,[80,44,16][lod],6)
    trunk([[0,FK-.3,0],[.1,FK+2.6,0],[0,TOP-1.4,.06],ct],.5,.2,2.2,ROPE,C['olive']*.95,[20,12,6][lod],[10,7,4][lod])
    for k in range(8):
        a=k*np.pi/4+.25;rh=.5 if k%2 else .62;tp=lambda rh,a:np.array([(.5+(R(a)-.5)*rh)*np.cos(a),can(np.array([rh]),np.array([a]))[0]-.12,(.5+(R(a)-.5)*rh)*np.sin(a)]);e=tp(rh,a);s0=np.array([.25*np.cos(a),FK-.35+.12*(k%3),.25*np.sin(a)]);h=e-s0;K=[s0,s0+h*[.3,.22,.3],s0+h*[.66,.62,.66],e];trunk(K,.36,.09,1.8,ROPE,C['olive']*(1+.06*np.sin(k*3)),[18,11,6][lod],[9,6,4][lod])
        for sg in(-1,1):
            b0=cr(np.array(K),10)[5+(k+sg)%2];e2=tp(rh+.12*sg+.05,a+.24*sg);trunk([b0,b0+(e2-b0)*[.45,.35,.45],e2],.17,.06,1.2,ROPE,C['olive'],[9,6,3][lod],[6,5,3][lod])
    for k in range(5): a=k*2*np.pi/5;tuft(lv,ct+[.25*np.cos(a),-.1,.25*np.sin(a)],[np.cos(a),.9,np.sin(a)],1.5,('red','olive')[k%2],k+3)
    tuft(lv,ct,[0,1,0],1.4,'red',2.)
    # rim: a fat bundle of cords, gathered at the masts
    a=np.linspace(0,2*np.pi,[240,150,90][lod],endpoint=False);rp=np.c_[R(a)*np.cos(a),rim(a),R(a)*np.sin(a)]
    m.rope(rp,.17,5,.15,4.2,ROPE,[C['plum'],C['mauve'],C['fir'],C['cream']*.9,C['mauve']*.8],[5,4,3][lod],[.42,.65,1.][lod],closed=True,vlen=1.1)
    m.tube(np.c_[.62*np.cos(a[::6]),np.full(len(a[::6]),TOP),.62*np.sin(a[::6])],.13,COIL,C['rose'],sd,closed=True,vlen=.5)
    # guy lines and pegs
    for i in range(6):
        for s in(-.17,.17):
            q=np.array([(18.9 if i==4 else 21.5)*np.cos(M6[i]+s),0,(18.9 if i==4 else 21.5)*np.sin(M6[i]+s)]);q[1]=gh(q[0],q[2])[0];t0=top[i]-np.array([0,.35,0]);m.tube(np.array([t0,(t0+q)/2-[0,.12,0],q+[0,.12,0]]),.035 if lod<2 else .06,CORD,C['indigo'],[5,3,3][lod],vlen=.25)
            d=nz((q-t0)*np.array([1,-.6,1]));m.tube(np.array([q-d*.0-[0,.35,0],q+np.array([0,.4,0])]),.06,COIL,C['tan'],[6,4,3][lod],cap=True,vlen=.3)
    # hanging pods
    seats=[];pc=[('rose','pink'),('rose','pink'),('coral','tan')]
    for i in range(9):
        an=i*2*np.pi/9+.2+(.12 if i%2 else 0);rr=10. if i%2 else 7.4;x,z=rr*np.cos(an),rr*np.sin(an);y=gh(x,z)[0]+.55;hT=2.35;s=rr/R(an);ce=can(np.array([(rr-.5)/(R(an)-.5)]),np.array([an]))[0];bc=np.array([x,y,z]);fa=an+np.pi+.5*np.sin(i*2.3);fd=np.array([np.cos(fa),.1,np.sin(fa)]);fd/=np.linalg.norm(fd)
        prof=lambda t:1.02*np.sin(np.pi*np.clip(t,0,1)**.78)**.72*(1-.25*t);ct_=np.array([0,.95,0]);c1,c2=C[pc[i%3][0]],C[pc[i%3][1]];op=ct_+fd*.8
        def inside(q): d=q-op;d=d-fd*(d@fd)[:,None];return (np.linalg.norm(d,axis=1)<.66)&((q-ct_)@fd>0)
        nl=[12,9,0][lod]
        for k in range(nl):
            for sg in(-1,1):
                t=np.linspace(.04,.97,[19,12,2][lod]);f=2*np.pi*k/nl+sg*t*3.4;q=np.c_[prof(t)*np.cos(f),t*hT,prof(t)*np.sin(f)];keep=~inside(q);j=0
                while j<len(t):
                    if not keep[j]:j+=1;continue
                    e=j
                    while e<len(t) and keep[e]:e+=1
                    if e-j>1:m.tube(q[j:e]+bc,.05*(1+.2*np.sin(t[j:e]*31+k)),KNIT,c1 if (sg>0 or k%3) else c2,[4,3,3][lod],vlen=.22)
                    j=e
        if lod==2: m.lathe(bc,[(prof(t),t*hT) for t in np.linspace(.03,.97,7)],WEAVE,c1*.8,8,2.,1.)
        if lod<2:
            b1=nz(np.cross(fd,[0,1,0]));b2=np.cross(b1,fd);A=np.linspace(0,2*np.pi,[30,18][lod],endpoint=False);ring=op+.68*(np.cos(A)[:,None]*b1+np.sin(A)[:,None]*b2);
            for q_ in range(len(ring)):                                   # lay the ring on the pod's surface
                for d_ in np.arange(.6,-.9,-.02):
                    w_=ring[q_]+fd*d_
                    if np.hypot(w_[0],w_[2])<=prof(w_[1]/hT)+.02: break
                ring[q_]=w_
            m.rope(ring+bc,.055,3,.06,.5,ROPE,[C['cream'],C['white']*.85,C['cream']*.9],[5,3][lod],[.07,.14][lod],closed=True,vlen=.25)
        m.lathe(bc+[0,.34,0],[(.02,-.12),(.5,-.1),(.74,0),(.76,.1),(.68,.2),(.35,.24),(.01,.24)],COIL,C['moss'] if i%2 else C['plum'],[16,10,6][lod],3.,.8)
        m.rope(np.array([bc+[0,hT-.12,0],[x,ce,z]]),.035,3,.045,.8,CORD,[C['indigo'],C['blue'],C['indigo']*1.2],[5,3,3][lod],[.1,.18,.6][lod],vlen=.25);(tuft(lv,bc+[0,hT-.2,0],[0,1,0],.5,'olive',i,3))
        for k in range([14,8,4][lod]): f=k*2.4;e=.1*np.sqrt(k/14);m.tube(bc+np.array([[0,.1,0],[e*np.cos(f),-.12,e*np.sin(f)],[1.5*e*np.cos(f),-.42-.05*np.sin(k*3),1.5*e*np.sin(f)]]),[.025,.028,.012],ROPE,c1,3,vlen=.3)
        seats.append(bc)
    # floor cushions round the middle mast
    cc=['olive','brown','mauve','fir','gold','mauve','plum','moss'];k=0
    for rr,nn,o in((2.35,7,0),(3.6,9,.3)):
        for i in range(nn):
            an=o+i*2*np.pi/nn+rng.normal(0,.05)*0;rq=rr+.18*np.sin(i*4.7+o);x,z=rq*np.cos(an),rq*np.sin(an);e=.5;gx=(gh(x+e,z)-gh(x-e,z))[0]/(2*e);gz=(gh(x,z+e)-gh(x,z-e))[0]/(2*e);up=nz(np.array([-gx,1,-gz]));s=.46+.07*np.sin(i*2.9+rr);q_=np.array([x,gh(x,z)[0]-.08,z]);hh=.36+.05*np.sin(i*5.3+rr);m.lathe(q_,[(s*1.04,0),(s*.98,.18),(s,hh)],(ROPE,COIL)[(i+k)%2],C[cc[(k*3+i)%8]]*.85,[18,12,7][lod],2.,.9,up);m.disc(q_+up*hh,s,C[('gold','cream','tan','pink')[(i*3+k)%4]],up,[18,12,7][lod])
        k+=1
    # little lamps
    for i in range(26):
        an=i*2.39996;rr=3+8.5*np.sqrt((i+.5)/26);x,z=rr*np.cos(an),rr*np.sin(an);ce=can(np.array([(rr-.5)/(R(an)-.5)]),np.array([an]))[0];l=.7+.9*((i*.618)%1);b=np.array([x,ce-l,z])
        if min(np.hypot(b[0]-q[0],b[2]-q[2]) for q in seats)<1.2:continue
        m.lathe(b,[(.02,-.2),(.1,-.17),(.16,-.05),(.15,.07),(.07,.17),(.03,.2)],COIL,C['cream'],[10,7,5][lod],2.,.3,glow=1.);m.tube(np.array([b+[0,.18,0],[x,ce,z]]),.012,ROPE,C['cream'],3,vlen=.2)
    m.save(f'weave/pav_frame{lod}.npz');net.save(f'weave/pav_net{lod}.npz');leaf.save('weave/pav_leaf.npz') if lod==0 else None;print('lod',lod,'frame',m.tris(),'net',net.tris(),'edges',cnt);return top,foot,seats
for l in(0,1,2):top,foot,seats=build(l)
import json;json.dump(dict(y=Y0,top=top.tolist(),foot=foot.tolist(),seats=[list(map(float,s)) for s in seats],base=float(base)),open('weave/pav.json','w'))
