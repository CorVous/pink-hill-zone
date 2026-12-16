# blender -b -P run.py -- 37 38 ...   builds, walk-tests, lights and packs houses. NOLIGHT=1 skips the slow light.
import sys,os,time,json,glob,collections;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from wk import *
import importlib
H={}
for f in sorted(glob.glob(R_+'/q*.py')):H.update(importlib.import_module(os.path.basename(f)[:-3]).H)
PUT={int(a[0]):tuple(map(float,a[1:])) for a in (l.split() for l in open(R_+'/put.txt'))}
def walk(s):
    """stand everywhere a body fits, join the places one step apart, start in the street"""
    q=[p for f in s.col for p in f];tr=[t for i in range(len(s.col)) for t in ((4*i,4*i+1,4*i+2),(4*i,4*i+2,4*i+3))];o=len(q);ax=np.arange(-14.5,14.6,.5);w=len(ax)
    q+=[V((x,y,s.G(x,y))) for y in ax for x in ax];tr+=[t for j in range(w-1) for i in range(w-1) for t in ((o+j*w+i,o+j*w+i+1,o+(j+1)*w+i+1),(o+j*w+i,o+(j+1)*w+i+1,o+(j+1)*w+i)) if min(q[k].z for k in t)>-25]
    b=BVHTree.FromPolygons([tuple(p) for p in q],tr);P=np.array([tuple(p) for f in s.col for p in f]);x0,y0=P[:,0].min()-1.6,P[:,1].min()-2.5;x1,y1=P[:,0].max()+1.6,P[:,1].max()+1.6;top=P[:,2].max()+1;st=.15
    for x,y in s.feet:x0,x1,y0,y1=min(x0,x-.5),max(x1,x+.5),min(y0,y-.5),max(y1,y+.5)
    x0-=.0137;y0-=.0093;nx,ny=int((x1-x0)/st)+1,int((y1-y0)/st)+1;D=[V((cos(a*pi/4),sin(a*pi/4),0)) for a in range(8)];N_=collections.defaultdict(list)
    for j in range(ny):
        for i in range(nx):
            x,y=x0+i*st,y0+j*st;z=top;last=99
            while True:
                h=b.ray_cast(V((x,y,z)),V((0,0,-1)),60)
                if h[0] is None:break
                z=h[0].z-.004
                if abs(h[1].z)<.6 or last-h[0].z<.05:continue
                last=h[0].z;p=h[0]
                if b.ray_cast(p+UP*.06,UP,1.93)[0] is not None:continue
                if any(b.ray_cast(p+UP*k,d,.21)[0] is not None for k in (.36,.9,1.4,1.85) for d in D):continue
                N_[i,j].append(p.z)
    ids={};
    for c,zs in N_.items():
        for z in zs:ids[(*c,round(z,3))]=len(ids)
    E=collections.defaultdict(list);B_=collections.defaultdict(list)
    for (i,j),zs in N_.items():
        for di,dj in ((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)):
            for z in zs:
                c=[v for v in N_.get((i+di,j+dj),[]) if v-z<=.31]
                if c and z-max(c)>.31:
                    x,y=x0+(i+di)*st,y0+(j+dj)*st;h=b.ray_cast(V((x,y,z+.4)),V((0,0,-1)),z+.35-max(c));c=[] if h[0] is not None else c
                if c:v=max(c);a,b_=(i,j,round(z,3)),(i+di,j+dj,round(v,3));E[a].append(b_);B_[b_].append(a)
    def flood(st_,E):
        seen=set(st_);q=list(st_)
        while q:
            for n in E[q.pop()]:
                if n not in seen:seen.add(n);q.append(n)
        return seen
    if s.start is None:return 'NO ENTRY',[]
    i,j=round((s.start[0]-x0)/st),round((s.start[1]-y0)/st);S0=[(a,b_,z) for (a,b_,z) in ids if abs(a-i)<3 and abs(b_-j)<3 and abs(z-s.G(x0+a*st,y0+b_*st))<.2]
    if not S0:return 'START BLOCKED',[]
    R=flood(S0[:1],E);back=flood(S0[:1],B_);trap=[n for n in R if n not in back];xy=lambda n:(round(x0+n[0]*st,1),round(y0+n[1]*st,1),round(n[2],1));bad=[]
    for n,x,y,z in s.want:
        d=min((math.hypot(x0+a*st-x,y0+b_*st-y)+abs(c-z)*2 for a,b_,c in R),default=9)
        if d>.5:bad.append((n,round(d,2)))
    lost=[n for n in ids if n not in R and any(abs(n[2]-z)<.04 for z in getattr(s,'lev',()))]
    return f'reach {len(R)} trap {len(trap)} {sorted(set(xy(n) for n in trap))[:6]}',bad,collections.Counter((round(x0+n[0]*st),round(y0+n[1]*st),round(n[2],1)) for n in lost).most_common(6)
def pack(n,T,sun,s):
    AMB,SUN,LIT,GAIN,FL=.62,.7,2.6,1.12,.15;X_,Z_,f=PUT[n];sw=lambda a:np.asarray(a)[:,[0,2,1]];d=R_+f'/out/{n}/';os.makedirs(d,exist_ok=True)
    for l,t in enumerate(T):
        for g in ('wood','plant','rug'):
            if g not in t:
                if os.path.exists(d+f'{g}{l}.bin'):os.remove(d+f'{g}{l}.bin')
                continue
            P,N,U,L,C_,E,X,Tr,Q=t[g];nd=np.clip((N@sun+.3)/1.3,0,1);sky,vis,lamp=Q.T;full=AMB+SUN*nd;k=(AMB*np.clip(sky*1.15,0,1)+SUN*nd*vis)/full;k=FL*.35+(1-FL*.35)*k;k=np.where(E>.5,1,k);a=np.c_[sw(P),sw(N)]
            if g=='rug':
                u_,v_,e=X.T;fx,fz=X_+u_-7,Z_+v_-2.5;Zz=np.where(e<.5,e*1.1/.17,99.);Tg=np.zeros_like(P);B_=np.zeros_like(P);p0,p1,p2=(P[Tr[:,i]] for i in range(3));uu=np.c_[u_,v_];q0,q1,q2=(uu[Tr[:,i]] for i in range(3));e1,e2,d1,d2=p1-p0,p2-p0,q1-q0,q2-q0;r=d1[:,0]*d2[:,1]-d2[:,0]*d1[:,1];ok=np.abs(r)>1e-9;r=np.where(ok,r,1)
                tt=((e1*d2[:,1:]-e2*d1[:,1:])/r[:,None])*ok[:,None];bb=((e2*d1[:,:1]-e1*d2[:,:1])/r[:,None])*ok[:,None]
                for i in range(3):np.add.at(Tg,Tr[:,i],tt);np.add.at(B_,Tr[:,i],bb)
                Tg/=np.linalg.norm(Tg,axis=1)[:,None]+1e-9;TU,NU=sw(Tg),sw(N);w=np.sign((np.cross(TU,NU)*sw(B_)).sum(1));w=np.where(w==0,1,w)
                a=np.c_[a,TU,w,.5-fx/1200,.5-fz/1200,np.full(len(P),5.),np.zeros(len(P)),-.10*(1-sky),fx,fz,Zz,u_,vis,np.clip(sky*1.1,.15,1)]
            else:dye=np.clip(C_*GAIN,0,1)*k[:,None];a=np.c_[a,U,L,np.where(E>.5,0,np.clip(lamp*LIT,0,1.6)),np.clip(dye,0,1)**(1/2.2),E]
            with open(d+f'{g}{l}.bin','wb') as o:np.array([len(a),a.shape[1],Tr.size],'<i4').tofile(o);a.astype('<f4').tofile(o);Tr[:,::-1].astype('<i4').tofile(o)
    q=np.array([[tuple(v) for v in c] for c in s.col]);Vv=sw(q.reshape(-1,3));i=np.arange(len(q))[:,None]*4;Tt=np.r_[i+[0,1,2],i+[0,2,3],i+[2,1,0],i+[3,2,0]];R,inv=np.unique(np.round(Vv,3),axis=0,return_inverse=True);Tt=inv.ravel()[Tt];Tt=Tt[(Tt[:,0]!=Tt[:,1])&(Tt[:,1]!=Tt[:,2])&(Tt[:,0]!=Tt[:,2])]
    with open(d+'col.bin','wb') as o:np.array([len(R),3,Tt.size],'<i4').tofile(o);R.astype('<f4').tofile(o);Tt.astype('<i4').tofile(o)
    yaw=math.degrees(math.atan2(-cos(f),-sin(f)));open(d+'at.txt','w').write(f'{X_} {s.F} {Z_} {yaw}\n'+'\n'.join(f'{x} {y} {z} {nm}' for nm,x,y,z in [('start',*s.start,0)]+s.want))
    return len(Tt)
if __name__=='__main__':
    for n in map(int,sys.argv[sys.argv.index('--')+1:]):
        t0=time.time()
        try:
            D=[]
            for l in range(3):
                s=K(l,n);H[n](s);D.append(s)
            T=[tris(s) for s in D];tot=[sum(len(a[7]) for a in t.values()) for t in T];w=walk(D[0]);print(f'## {n} tris {tot} col {len(D[0].col)} floor {D[0].F:.2f} walk {w[0]} UNREACHED {w[1]} lost {w[2] if len(w)>2 else ""}',flush=True)
            X_,Z_,f=PUT[n];ya=math.atan2(-cos(f),-sin(f));dx,dz=-314-X_,134-Z_;sun=V((dx*cos(ya)-dz*sin(ya),dx*sin(ya)+dz*cos(ya),205-D[0].F)).normalized();G=lambda x,y:D[0].G(x,y)
            if os.environ.get('NOLIGHT'):
                T=[{g:a[:8]+[np.c_[np.full(len(a[0]),.6),np.ones(len(a[0])),np.full(len(a[0]),.12)]] for g,a in t.items()} for t in T]
            else:
                tmp=R_+f'/tmp/{n}/';lightbake(T,D[0].lights,sun,G,tmp);T=[{g:[np.load(tmp+f'{g}{l}.npz')[k] for k in 'PNULCEXTQ'] for g in t} for l,t in enumerate(T)]
            pack(n,T,np.array(sun),D[0]);print(f'## {n} done {time.time()-t0:.0f}s',flush=True)
        except Exception:
            import traceback;print(f'## {n} FAILED',traceback.format_exc()[-900:],flush=True)
