# Walk-in houses: the kit's parts with proper faces, caps, colliders and three levels of detail. Throwaway.
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,bmesh,math,random,collections
import numpy as np
from math import sin,cos,pi
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from kit import *
import things
HERE=os.path.dirname(os.path.abspath(__file__))
Base=[c for c in vars(things).values() if isinstance(c,type) and hasattr(c,'bed')][-1]
SC=lambda m:m[3] if m[0]=='x' else .8
class W(Base):
    def __init__(s,l,n=48):
        super().__init__(dict(n=n,stripes=['w','w']),'hero',None);s.l=l;s.I=[];s.col=[];s.lights=[];s.hint=None;s.two=False
    def q(s,*a):return a[s.l]
    def poly(s,pts,faces,m,uv=None,smooth=False,shell=None,roof=False,extra=None):
        pts=[V(p) for p in pts];faces=[list(f) for f in faces]
        if uv is None:
            uv=[]
            for f in faces:
                n=(pts[f[1]]-pts[f[0]]).cross(pts[f[-1]]-pts[f[0]]);ax=max(range(3),key=lambda i:abs(n[i]));u,w=[i for i in range(3) if i!=ax];uv+=[[(pts[i][u],pts[i][w]) for i in f]]
        else:uv=[[uv[i] for i in f] for f in faces]
        nor=lambda f:sum(((pts[f[k]]-pts[f[0]]).cross(pts[f[k+1]]-pts[f[0]]) for k in range(1,len(f)-1)),V())
        two=s.two
        if s.hint:
            flip=[nor(f).dot(s.hint(sum((pts[i] for i in f),V())/len(f)))<0 for f in faces]
        elif len(faces)==1:
            n=nor(faces[0]).normalized();flip=[n.z<0]
            if abs(n.z)<.7:two=True;flip=[False]
        else:
            b=bmesh.new();vs=[b.verts.new(p) for p in pts];fs=[]
            for k,f in enumerate(faces):
                try:fs.append((k,b.faces.new([vs[i] for i in f])))
                except ValueError:pass
            b.normal_update();old=[(k,f,f.normal.copy()) for k,f in fs];bmesh.ops.recalc_face_normals(b,faces=b.faces);b.normal_update();flip=[False]*len(faces)
            for k,f,n in old:flip[k]=f.normal.dot(n)<0
            b.free()
        F=[f[::-1] if x else f for f,x in zip(faces,flip)];U=[u[::-1] if x else u for u,x in zip(uv,flip)]
        s.I.append((m,pts,F,U,smooth,extra))
        if two:s.I.append((m,pts,[f[::-1] for f in F],[u[::-1] for u in U],smooth,extra))
    def grid(s,rows,m,closed=False,shell=None,roof=False,smooth=True,extra=None):
        nu=len(rows[0]);w=nu+(1 if closed else 0);c=sum((V(rows[0][i])-V(rows[0][i-1])).length for i in range(nu));k=SC(m);fu=max(1,round(c*k))/(c*k) if closed and c>1e-6 else 1;pts=[];uv=[];v=0
        for j,r in enumerate(rows):
            if j:v+=max((V(r[i])-V(rows[j-1][i])).length for i in range(0,nu,max(1,nu//6)))
            u=0
            for i in range(w):
                if i:u+=(V(rows[0][i%nu])-V(rows[0][i-1])).length if closed else (V(r[i%nu])-V(r[i-1])).length
                pts.append(r[i%nu]);uv.append((u*fu,v))
        s.poly(pts,[(j*w+i,j*w+i+1,(j+1)*w+i+1,(j+1)*w+i) for j in range(len(rows)-1) for i in range(w-1)],m,uv,smooth,extra=extra)
    def tube(s,pts,r,m,n=8,bend=True,shell=None,roof=False,wobble=0.,caps=True):
        n=max(3,round(n*s.q(1,.6,.45)));h=s.hint;s.hint=None
        p=smooth(pts,s.q(4,2,1)) if bend and len(pts)>2 else [V(x) for x in pts];k=len(p);R=r if isinstance(r,(list,tuple)) else [r,r];rows=[];pn=None
        for i,q in enumerate(p):
            t=(p[min(i+1,k-1)]-p[max(i-1,0)]).normalized()
            if pn is None:pn=t.cross(V((0,0,1)) if abs(t.z)<.9 else V((1,0,0))).normalized()
            pn=(pn-t*pn.dot(t)).normalized();bn=t.cross(pn);f=i/max(k-1,1)*(len(R)-1);a=min(int(f),len(R)-2);rr=R[a]+(R[a+1]-R[a])*(f-a)
            rows.append([q+(pn*cos(g*2*pi/n)+bn*sin(g*2*pi/n))*rr*(1+wobble*sin(g*2.4+i*.8)) for g in range(n)])
        def out(c):return min(((c-(a+(b-a)*max(0,min(1,(c-a).dot(b-a)/max((b-a).length_squared,1e-9))))) for a,b in zip(p,p[1:])),key=lambda d:d.length)
        s.hint=out;s.grid(rows,m,True)
        if caps and s.l<2 and (p[0]-p[-1]).length>1e-3:
            for rw,d in ((rows[0],p[0]-p[1]),(rows[-1],p[-1]-p[-2])):s.hint=lambda c,d=d:d;s.poly(rw,[list(range(n))],m)
        s.hint=h;return p
    def bound(s,pts,r,cols='gpb',every=1.5,m=None,shell=None,n=10,d0=None,bend=True):
        p=s.tube(pts,r,m or ROPE(),n,bend);d=every*.5 if d0 is None else d0;i=0
        if s.l>1:return p
        for a,b in zip(p,p[1:]):
            L=(b-a).length
            while d<L and L>1e-4:
                c=a.lerp(b,d/L);t=(b-a).normalized();s.tube([c-t*.11,c-t*.085,c+t*.085,c+t*.11],[r*.98,r*1.16,r*1.16,r*.98],C(cols[i%len(cols)]),n,False,caps=False);d+=every;i+=1
            d-=L
        return p
    def box(s,x,y,z,w,d,h,m,rot=0,shell=None,roof=False,solid=False):
        c,si=cos(rad(rot)),sin(rad(rot));p=[]
        for zz in (z,z+h):
            for a,b in ((-1,-1),(1,-1),(1,1),(-1,1)):u,v=a*w/2,b*d/2;p.append(V((x+u*c-v*si,y+u*si+v*c,zz)))
        o=V((x,y,z+h/2));hh=s.hint;s.hint=lambda q:q-o;j=s.r.random()
        for f in [(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7),(3,2,1,0)]:
            q=[p[i] for i in f];A,Bb=(q[0]-q[1]).length,(q[1]-q[2]).length
            uv=[(0,0),(A,0),(A,Bb),(0,Bb)] if Bb>=A else [(0,0),(0,A),(Bb,A),(Bb,0)]
            s.poly(q,[(0,1,2,3)],m,[(a+j,b+j*3) for a,b in uv])
        s.hint=hh
        if solid:s.cbox(p)
    def rev(s,x,y,z,prof,m,sy=1,n=32,*a,**k):
        n=max(5,round(n*s.q(1,.6,.4)));h=s.hint
        zs=[p[1] for p in prof];rows=[[(x+r*sin(a),y-r*sy*cos(a),z+dz) for a in [2*pi*i/n for i in range(n)]] for r,dz in prof]
        o=V((x,y,z+(min(zs)+max(zs))/2));s.hint=lambda c:c-o;s.grid(rows,m,True);s.hint=h
    def cq(s,a,b,c,d):s.col.append([V(a),V(b),V(c),V(d)])
    def cbox(s,p):
        for f in [(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)]:s.cq(*[p[i] for i in f])
    def crect(s,x,y,z0,z1,w,d,rot=0):
        c,si=cos(rad(rot)),sin(rad(rot));s.cbox([V((x+a*w/2*c-b*d/2*si,y+a*w/2*si+b*d/2*c,z)) for z in(z0,z1) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))])
def tris(s):
    """per material: pos, normal, uv, surface, dye (linear), glow, extra, triangles"""
    acc=collections.defaultdict(lambda:[[],[],[],[],[],[],[],[],0])
    for m,pts,F,U,sm,extra in s.I:
        P=np.array(pts,float)
        if m[0]=='rug':g,lay,dye,glow,k='rug',0,(1,1,1),0,1.
        elif m[0]=='x':g='wood' if m[1].startswith('Cord') else 'plant';lay=int(m[1][-1]);dye=lin(m[2])[:3];glow=0;k=m[3]
        elif m[0]=='e':g,lay,dye,glow,k='wood',4,lin(m[1])[:3],1.,1.
        else:g,lay,dye,glow,k='wood',4,lin(m[1])[:3],0,1.6
        fn=[]
        for f in F:
            a=P[f];n=np.zeros(3)
            for i in range(len(f)):n+=np.cross(a[i],a[(i+1)%len(f)])
            fn.append(n)
        if sm:
            key=[tuple(np.round(p,4)) for p in P];vn={}
            for f,n in zip(F,fn):
                for i in f:vn[key[i]]=vn.get(key[i],0)+n
        seen={};A=acc[g]
        for f,u,n in zip(F,U,fn):
            idx=[]
            for i,uv in zip(f,u):
                nn=vn[key[i]] if sm else n;nn=nn/(np.linalg.norm(nn)+1e-12);kk=(i,round(uv[0],4),round(uv[1],4),*np.round(nn,3))
                if kk not in seen:
                    seen[kk]=A[8];A[8]+=1;A[0].append(P[i]);A[1].append(nn);A[2].append((uv[0]*k,uv[1]*k));A[3].append(lay);A[4].append(dye);A[5].append(glow);A[6].append(extra[i] if extra else (0,0,0))
                idx.append(seen[kk])
            for i in range(1,len(idx)-1):
                t=(idx[0],idx[i],idx[i+1]);a,b,c=(A[0][x] for x in t)
                if np.linalg.norm(np.cross(b-a,c-a))>1e-9:A[7].append(t)
    return {g:[np.array(x) for x in A[:8]] for g,A in acc.items()}
def lightbake(T,lamps,sun,G,out):
    """how open each point is, whether the Lantern reaches it, and the lamps. One record per vertex, saved beside the mesh"""
    solid=[];ss=[];o=0
    for g,a in T[0].items():
        keep=a[7][a[5][a[7][:,0]]<.5];solid.append(a[0]);ss.append(keep+o);o+=len(a[0])
    xs,ys=np.arange(-12,12.1,1),np.arange(-10,10.1,1);gx,gy=np.meshgrid(xs,ys);gp=np.array([(x,y,G(x,y)) for x,y in zip(gx.ravel(),gy.ravel())]);w=len(xs)
    gt=[t for j in range(len(ys)-1) for i in range(w-1) for t in((j*w+i,j*w+i+1,(j+1)*w+i+1),(j*w+i,(j+1)*w+i+1,(j+1)*w+i))]
    solid.append(gp);ss.append(np.array(gt)+o);bv=BVHTree.FromPolygons([tuple(p) for p in np.concatenate(solid)],[tuple(int(i) for i in t) for t in np.concatenate(ss)])
    K=48;ga=pi*(3-math.sqrt(5));H=[(math.sqrt((i+.5)/K)*cos(i*ga),math.sqrt((i+.5)/K)*sin(i*ga),math.sqrt(1-(i+.5)/K)) for i in range(K)];cache={}
    def light(p,n):
        k=(*[round(x,2) for x in p],*[round(x,1) for x in n])
        if k in cache:return cache[k]
        N_=V(n);P=V(p)+N_*.025;t=N_.cross(V((0,0,1)) if abs(N_.z)<.9 else V((1,0,0))).normalized();b=N_.cross(t);sky=0
        for x,y,z in H:
            d=t*x+b*y+N_*z;h=bv.ray_cast(P,d,14)
            if h[0] is None:sky+=1 if d.z>-.05 else .45
            else:sky+=.10+.10*min(h[3]/3,1)
        vis=0
        if N_.dot(sun)>-.25:
            for j in range(5):
                e=(sun+V((sin(j*2.4),cos(j*2.4),sin(j*5.1)))*.035).normalized();vis+=bv.ray_cast(P+sun*.02,e,30)[0] is None
        lm=0
        for q,w_ in lamps:
            d=q-P;r=d.length;c=max(N_.dot(d)/r,0)*.85+.15 if r>.05 else 1
            if r<7:
                h=bv.ray_cast(P,d.normalized(),r-.24)
                if h[0] is None or r<.3:lm+=w_*c/(1+1.1*r*r)
        cache[k]=(sky/K,vis/5,lm);return cache[k]
    os.makedirs(out,exist_ok=True)
    for l,t in enumerate(T):
        for g,a in t.items():
            Q=np.array([light(p,n) for p,n in zip(a[0],a[1])]);np.savez(out+f'{g}{l}.npz',P=a[0],N=a[1],U=a[2],L=a[3],C=a[4],E=a[5],X=a[6],T=a[7],Q=Q)
    print('lit',len(cache))
