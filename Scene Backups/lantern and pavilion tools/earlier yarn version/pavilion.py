import numpy as np,sys
sys.path[:0]=['weave','trail']
from kit import *
from scipy.spatial import Voronoi
H=np.fromfile('trail/height.bin','<f4').reshape(1201,1201).astype(float);O=np.array([-203.,154.])
def gh(x,z):
    x=np.atleast_1d(x)+O[0]+600;z=np.atleast_1d(z)+O[1]+600;i,j=np.floor(x).astype(int),np.floor(z).astype(int);u,w=x-i,z-j;return (H[j,i]*(1-u)+H[j,i+1]*u)*(1-w)+(H[j+1,i]*(1-u)+H[j+1,i+1]*u)*w-Y0
Y0=0.;Y0=gh(0,0)[0];print('base height',Y0)
rng=np.random.default_rng(12);C=dict(gold='#d9a23a',white='#e9e2d4',pink='#d4517f',rose='#b23a63',blue='#3b4fae',indigo='#2a3580',brown='#a5825c',tan='#c9a67c',olive='#6f7440',moss='#8c8a55',cream='#f3e4c4',teal='#3f9a94',plum='#6d2f4f',orange='#e0873f',coral='#d65a3c')
C={k:srgb(v) for k,v in C.items()};M6=np.arange(6)*np.pi/3
lift=max(gh(14*np.cos(a),14*np.sin(a))[0] for a in np.linspace(0,6.28,40));base=max(0,lift)*.6;print('lift',lift)
R=lambda a:14.3-1.7*np.sin(3*a)**2
rim=lambda a:base+5.9+1.5*np.abs(np.sin(3*a))**1.3
TOP=base+12.6
def can(rho,a):
    """height of the canopy: pulled up to the middle mast, slung between the rim and the top"""
    s=np.clip(rho,0,1);return rim(a)+(TOP-rim(a))*((1-s)**2.05)-.35*np.sin(np.pi*np.clip(s*1.15-.15,0,1))*(.6+.4*np.cos(6*a))
def build(lod):
    m=Mesh();g=Mesh();net=Mesh();sd=[4,4,3][lod]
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
        an=np.arctan2(l[:,1].mean(),l[:,0].mean());f=np.clip((s-.1)/.85,0,1);patch=.5+.5*np.sin(3*an+5*s+1.3)*np.sin(9*s-2*an);col=(C['orange']*(1-f)+C['coral']*f) if f<1 else C['coral'];col=col*(1-.75*np.clip((s-.72)/.25,0,1))+C['rose']*.75*np.clip((s-.72)/.25,0,1);col=col*(1-.35*(patch>.8))+C['pink']*.35*(patch>.8);col=col*(1+.09*np.sin(i*12.9+j*4.1))
        net.tube(Q,rr,KNIT,col,sd,reps=1,vlen=.34,lit=0.);cnt+=1
    # mast tops, feet
    top=np.c_[R(M6)*np.cos(M6),rim(M6)+.45,R(M6)*np.sin(M6)];fx=16.4*np.cos(M6),16.4*np.sin(M6);foot=np.c_[fx[0],[gh(x,z)[0]-.5 for x,z in zip(*fx)],fx[1]]
    def band(p0,d,t,L,rad,h,c): m.lathe(p0+d*t*L-d*h/2,[(rad*.86,0),(rad,.06),(rad*1.04,h/2),(rad,h-.06),(rad*.86,h)],COIL,C[c],[16,10,8][lod],4.,.42,d)
    def mast(a,b,cols,R_,r,k,bands):
        L=np.linalg.norm(b-a);d=(b-a)/L;m.rope(np.array([a,b]),R_,k,r,2.6*(R_/.27),ROPE,[C[c]*q for c in cols for q in(1,.82)],[7,5,4][lod],2.6*(R_/.27)/[11,8,6][lod],vlen=.8,reps=1)
        for t,h,c in bands: band(a,d,t,L,R_+r+.05,h,c)
    for i in range(6):
        mast(foot[i],top[i]+(top[i]-foot[i])/8*.35,('tan','brown') if i%2 else ('indigo','blue'),.25,.21,5,[(.15,.42,'gold'),(.27,.42,'pink'),(.56,.5,'white'),(.78,.46,'gold'),(.925,.5,'pink' if i%2 else 'indigo')])
    ct=np.array([0,TOP+1.9,0.]);mast(np.array([0,-.5,0.]),ct,('olive','moss','tan'),.36,.28,6,[(.075,.6,'pink'),(.15,.5,'gold'),(.26,.6,'blue'),(.43,.5,'pink'),(.60,.5,'gold'),(.865,.7,'plum')])
    for k in range([70,40,24][lod]):                                                         # tassel crown
        a=k*2.39996;e=np.sqrt((k+.5)/[70,40,24][lod]);l=1.5*(1-.25*e)*r_.uniform(.8,1.1);d=np.array([np.cos(a)*e*1.15,1.1-.75*e,np.sin(a)*e*1.15]);d/=np.linalg.norm(d);K=ct+np.outer([0,.45,.8,1.],d)*l;K[2,1]-=.04;K[3,1]-=.22*e;m.tube(K,[.05,.06,.05,.02],ROPE,(C['pink'] if k%3 else C['cream'])*1.05,[4,3,3][lod],vlen=.5)
    # rim: a fat bundle of cords, gathered at the masts
    a=np.linspace(0,2*np.pi,[240,150,90][lod],endpoint=False);rp=np.c_[R(a)*np.cos(a),rim(a),R(a)*np.sin(a)]
    m.rope(rp,.17,6,.125,3.4,ROPE,[C['plum'],C['rose'],C['plum']*1.25,C['pink']*.9,C['rose']*.8,C['cream']*.95],[5,4,3][lod],[.42,.65,1.][lod],closed=True,vlen=.6)
    m.tube(np.c_[.62*np.cos(a[::6]),np.full(len(a[::6]),TOP),.62*np.sin(a[::6])],.13,COIL,C['rose'],sd,closed=True,vlen=.5)
    # guy lines and pegs
    for i in range(6):
        for s in(-.17,.17):
            q=np.array([(18.9 if i==4 else 21.5)*np.cos(M6[i]+s),0,(18.9 if i==4 else 21.5)*np.sin(M6[i]+s)]);q[1]=gh(q[0],q[2])[0];t0=top[i]-np.array([0,.35,0]);m.tube(np.array([t0,(t0+q)/2-[0,.12,0],q+[0,.12,0]]),.035 if lod<2 else .06,ROPE,C['indigo'],[5,3,3][lod],vlen=.25)
            d=nz((q-t0)*np.array([1,-.6,1]));m.tube(np.array([q-d*.0-[0,.35,0],q+np.array([0,.4,0])]),.06,COIL,C['tan'],[6,4,3][lod],cap=True,vlen=.3)
    # hanging pods
    seats=[];pc=[('pink','rose'),('blue','indigo'),('orange','gold')]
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
                    if e-j>1:m.tube(q[j:e]+bc,.042,ROPE,c1 if sg>0 else c2,[4,3,3][lod],vlen=.22)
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
        m.lathe(bc+[0,.34,0],[(.02,-.12),(.5,-.1),(.74,0),(.76,.1),(.68,.2),(.35,.24),(.01,.24)],COIL,C['plum'] if i%2 else C['rose'],[16,10,6][lod],3.,.4)
        m.rope(np.array([bc+[0,hT-.12,0],[x,ce,z]]),.035,3,.045,.55,ROPE,[C['cream'],C['white']*.8,C['cream']*.9],[5,3,3][lod],[.07,.14,.6][lod],vlen=.25)
        for k in range([14,8,4][lod]): f=k*2.4;e=.1*np.sqrt(k/14);m.tube(bc+np.array([[0,.1,0],[e*np.cos(f),-.12,e*np.sin(f)],[1.5*e*np.cos(f),-.42-.05*np.sin(k*3),1.5*e*np.sin(f)]]),[.025,.028,.012],ROPE,c1,3,vlen=.3)
        seats.append(bc)
    # floor cushions round the middle mast
    cc=['teal','blue','gold','pink','white','orange','rose','indigo'];k=0
    for rr,nn,o in((1.95,8,0),(3.15,9,.3)):
        for i in range(nn):
            an=o+i*2*np.pi/nn+rng.normal(0,.05)*0;rq=rr+.18*np.sin(i*4.7+o);x,z=rq*np.cos(an),rq*np.sin(an);e=.5;gx=(gh(x+e,z)-gh(x-e,z))[0]/(2*e);gz=(gh(x,z+e)-gh(x,z-e))[0]/(2*e);up=nz(np.array([-gx,1,-gz]));s=.46+.07*np.sin(i*2.9+rr);m.lathe(np.array([x,gh(x,z)[0]-.03,z]),[(s*.8,0),(s,.08),(s*1.04,.17),(s*.97,.26),(s*.7,.325),(s*.3,.335),(.01,.31)],COIL,C[cc[(k*3+i)%8]],[18,12,7][lod],4.,.36,up)
        k+=1
    # little lamps
    for i in range(26):
        an=i*2.39996;rr=3+8.5*np.sqrt((i+.5)/26);x,z=rr*np.cos(an),rr*np.sin(an);ce=can(np.array([(rr-.5)/(R(an)-.5)]),np.array([an]))[0];l=.7+.9*((i*.618)%1);b=np.array([x,ce-l,z])
        if min(np.hypot(b[0]-q[0],b[2]-q[2]) for q in seats)<1.2:continue
        m.lathe(b,[(.02,-.2),(.1,-.17),(.16,-.05),(.15,.07),(.07,.17),(.03,.2)],COIL,C['cream'],[10,7,5][lod],2.,.3,glow=1.);m.tube(np.array([b+[0,.18,0],[x,ce,z]]),.012,ROPE,C['cream'],3,vlen=.2)
    m.save(f'weave/pav_frame{lod}.npz');net.save(f'weave/pav_net{lod}.npz');print('lod',lod,'frame',m.tris(),'net',net.tris(),'edges',cnt);return top,foot,seats
for l in(0,1,2):top,foot,seats=build(l)
import json;json.dump(dict(y=Y0,top=top.tolist(),foot=foot.tolist(),seats=[list(map(float,s)) for s in seats],base=float(base)),open('weave/pav.json','w'))
