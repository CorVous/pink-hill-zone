import numpy as np,sys,json,os
sys.path[:0]=['weave','.']
from kit import *
from scipy import ndimage as nd
import island,lantern_mound as LM,pads
H=np.fromfile('height.bin','<f4').reshape(1201,1201).astype(float)
THATCH,WICK,SPLINT,REED,HESS,WOOL,WILLOW,MAT=range(8)                        # the Plant surfaces
C=dict(gold='#c6a272',white='#ead3b0',ivory='#e2c8a8',pink='#e09a94',rose='#b8445a',blue='#4a569a',indigo='#343c7c',peri='#7f8ccf',brown='#6a5048',char='#4a4450',tan='#cdb07a',olive='#6d7d3c',moss='#8b9a4a',cream='#e6d2b4',teal='#5f8f88',plum='#633647',orange='#e0823a',coral='#d9672f',mauve='#a8858c',fir='#8d5560',muhly='#d8809a',muhly2='#b85c80',lilac='#8f5c9c',sun='#e8bd4e')
C={k:srgb(v) for k,v in C.items()};UP=np.array([0,1.,0])
def ground(x,z):
    q=np.c_[np.atleast_1d(x).ravel(),np.atleast_1d(z).ravel()].astype(float);h=nd.map_coordinates(H,[q[:,1]+600,q[:,0]+600],order=1,mode='nearest');h=h+LM.fill(q,h);h=h+pads.fill(q,h);return h+island.droop(island.sd(q))
def ground0(x,z):
    q=np.c_[np.atleast_1d(x).ravel(),np.atleast_1d(z).ravel()].astype(float);h=nd.map_coordinates(H,[q[:,1]+600,q[:,0]+600],order=1,mode='nearest');return (h+LM.fill(q,h)).reshape(np.shape(x))
class Build:
    """local axes: x right, y up, z out of the door"""
    def __init__(s,name,x,z,face,y0=None): s.name,s.x,s.z,s.face=name,x,z,face;a=np.radians(face);s.u=np.array([np.cos(a),np.sin(a)]);s.v=np.array([np.sin(a),-np.cos(a)]);s.y0=float(ground(x,z)[0]) if y0 is None else y0;s.parts={};s.col=Mesh()
    def w(s,x,z): x,z=np.atleast_1d(x),np.atleast_1d(z);return s.x+x*s.v[0]+z*s.u[0],s.z+x*s.v[1]+z*s.u[1]
    def gh(s,x,z): return ground(*s.w(x,z))-s.y0
    def rim(s,x,z): return island.sd(np.c_[s.w(x,z)])
    def lod(s,l): s.l=l;s.hg=[];s.m,s.p,s.f=Mesh(),Mesh(),Mesh();s.rg=np.random.default_rng(7);return s
    def q(s,*a): return a[s.l]
    def done(s):
        if s.hg:
            if s.l==0:
                V=[];n=0
                for m in(s.m,s.p):
                    if m.n: P=np.concatenate(m.P);V.append(P[np.concatenate(m.T)])
                V=np.concatenate(V);s.htop=[]
                for p,top,k in s.hg:
                    a,b,c=V[:,0]-p,V[:,1]-p,V[:,2]-p;X=lambda u,v:u[:,0]*v[:,2]-u[:,2]*v[:,0];A,B,D=X(b,c),X(c,a),X(a,b);S=A+B+D;hit=((A>=0)&(B>=0)&(D>=0)|(A<=0)&(B<=0)&(D<=0))&(np.abs(S)>1e-9);h=(A*a[:,1]+B*b[:,1]+D*c[:,1])[hit]/S[hit];h=h[h>.3*k];s.htop.append(p+UP*(h.min()+.03) if len(h) and h.min()<9 else np.asarray(top,float));
                    if not(len(h) and h.min()<9): print('   lamp with nothing above it',s.name,np.round(p,1))
            for (p,top,k),t in zip(s.hg,s.htop): s.thread(p+UP*.2*k,t,.014,C['cream'])
        for n,m in(('wood',s.m),('plant',s.p),('leaf',s.f)):
            if m.n and not(n=='leaf' and s.l): s.out(f'{s.name}_{n}{s.l}',m)
        print(s.name,'LOD',s.l,'wood',s.m.tris(),'plant',s.p.tris(),'leaf',s.f.tris())
    def out(s,n,m):
        m.save(f'bin/{n}.npz');d=np.load(f'bin/{n}.npz')
        assert np.isfinite(d['P']).all() and np.isfinite(d['N']).all(),n
        with open(f'bin/{n}.bin','wb') as f: np.array([len(d['P']),d['T'].size],'<i4').tofile(f);np.c_[d['P'],d['N'],d['U'],d['L'],d['C']].astype('<f4').tofile(f);d['T'].astype('<i4').tofile(f)
    def finish(s):
        if s.col.n: s.out(f'{s.name}_col',s.col);print('collider',s.col.tris())
        json.dump(dict(name=s.name,x=s.x,y=s.y0,z=s.z,yaw=90-s.face),open(f'bin/{s.name}.json','w'))
    # ---- pieces ----
    def grid(s,P,layer,col,us=1.,vs=1.,two=True,m=None,lit=0.,glow=0.,keep=None,flip=False):
        """P (n,k,3); u runs along k, v along n, in metres per repeat"""
        m=m or s.p;P=np.asarray(P,float);n,k=P.shape[:2];N=nz(np.cross(np.gradient(P,axis=1),np.gradient(P,axis=0)));N=-N if flip else N
        U=np.stack([np.cumsum(np.c_[np.zeros(n),np.linalg.norm(np.diff(P,axis=1),axis=2)],1)/us,np.cumsum(np.r_[np.zeros((1,k)),np.linalg.norm(np.diff(P,axis=0),axis=2)],0)/vs],2);i,j=np.mgrid[0:n-1,0:k-1];a=(i*k+j).ravel();T=np.c_[np.r_[a,a+1],np.r_[a+k,a+k],np.r_[a+1,a+k+1]]
        if keep is not None: T=T[np.tile(np.asarray(keep).ravel(),2)]
        V=P.reshape(-1,3);f=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]);
        if (f*N.reshape(-1,3)[T[:,0]]).sum()<0:T=T[:,::-1]
        c=np.broadcast_to(np.asarray(col,float),(n,k,3)).reshape(-1,3)
        m.add(V,N.reshape(-1,3),U.reshape(-1,2),layer,c,T,glow if np.ndim(glow)==0 else np.asarray(glow).ravel(),lit)
        if two: m.add(V,-N.reshape(-1,3),U.reshape(-1,2),layer,c,T[:,::-1],glow if np.ndim(glow)==0 else np.asarray(glow).ravel(),lit)
    def solid(s,P):
        P=np.asarray(P,float);n,k=P.shape[:2];i,j=np.mgrid[0:n-1,0:k-1];a=(i*k+j).ravel();T=np.c_[np.r_[a,a+1],np.r_[a+k,a+k],np.r_[a+1,a+k+1]];V=P.reshape(-1,3)
        for t in (T,T[:,::-1]): s.col.add(V,np.tile(UP,(len(V),1)),np.zeros((len(V),2)),0,1.,t)
    def wall(s,pts,h,base=0.):
        """an invisible wall along pts"""
        p=np.asarray(pts,float);s.solid(np.stack([p+UP*base,p+UP*h]))
    def box(s,c,ax,size,layer,col,m=None,tile=1.2,glow=0.,solid=False,jit=0.):
        """ax: rows = the box's three directions"""
        m=m or s.m;ax=np.asarray(ax,float);h=np.asarray(size)/2;c=np.asarray(c,float);o=s.rg.uniform(0,1,2)
        for a in range(3):
            b,d=(a+1)%3,(a+2)%3
            for sg in(-1,1):
                P=np.array([c+ax[a]*h[a]*sg+ax[b]*h[b]*i+ax[d]*h[d]*j for i,j in((-1,-1),(1,-1),(1,1),(-1,1))]);n=ax[a]*sg;T=np.array([[0,1,2],[0,2,3]])
                if np.cross(P[1]-P[0],P[2]-P[0])@n<0:T=T[:,::-1]
                l,w=(b,d) if h[b]>h[d] else (d,b);uv=np.array([[(i,j)[0 if w==b else 1]*h[w],(i,j)[0 if l==b else 1]*h[l]] for i,j in((-1,-1),(1,-1),(1,1),(-1,1))])/tile+o
                m.add(P,np.tile(n,(4,1)),uv,layer,col,T,glow)
                if solid and a==1 and sg>0: s.col.add(P,np.tile(n,(4,1)),uv,0,1.,T)
    def planks(s,x0,x1,z0,z1,y,along='z',w=.34,cols=('gold','tan','ivory','pink'),t=.12,solid=True,inside=None,dim=1.):
        n=max(1,int(round((x1-x0 if along=='z' else z1-z0)/(w*s.q(1,1.6,4)))))
        for k in range(n):
            a,b=(np.array([k,k+1])/n)*(x1-x0 if along=='z' else z1-z0)+(x0 if along=='z' else z0);lo,hi=(z0,z1) if along=='z' else (x0,x1)
            if inside: 
                r=inside((a+b)/2)
                if r is None: continue
                lo,hi=r
            c=C[cols[(k*7+k//3)%len(cols)]]*s.rg.uniform(.84,1.08)*dim;g=.015
            s.box([(a+b)/2,y-t/2,(lo+hi)/2] if along=='z' else [(lo+hi)/2,y-t/2,(a+b)/2],np.eye(3),[b-a-g,t,hi-lo] if along=='z' else [hi-lo,t,b-a-g],PLANK,c,solid=False)
        if solid: s.solid(np.array([[[x0,y,z0],[x1,y,z0]],[[x0,y,z1],[x1,y,z1]]]))
    def band(s,c,d,r,h=.42,col='rose'): s.m.lathe(np.asarray(c,float)-nz(np.asarray(d,float))*h/2,[(r*.9,0),(r,.05),(r*1.05,h*.35),(r*1.05,h*.65),(r,h-.05),(r*.9,h)],COIL,C[col],s.q(16,10,6),4.,.34,d)
    def bundle(s,K,R,k,r,cols,pitch=7.,layer=ROPE,bands=(),n=40,br=None,bh=.42,vlen=1.3,taper=None):
        """stems bound together along a curve; bands: [(0..1 along it, colour)]"""
        c=cr(np.asarray(K,float),s.q(n,n//2,max(5,n//5)));L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))];u=L/L[-1];tp=np.ones(len(u)) if taper is None else 1+(taper-1)*u
        if s.l<2: s.m.rope(c,R*tp,k,r*tp,pitch,layer,cols,s.q(7,4,3),s.q(.55,1.1,2.),vlen=vlen)
        s.m.tube(c,(R+(r*.0 if s.l<2 else r*.8))*tp,layer,np.mean(cols,0)*(.45 if s.l<2 else .9),s.q(7,5,6),vlen=vlen,cap=True)
        g=np.gradient(c,axis=0)
        for t,co in bands: p=np.array([np.interp(t,u,c[:,i]) for i in range(3)]);d=np.array([np.interp(t,u,g[:,i]) for i in range(3)]);s.band(p,d,(br or (R+r)*1.06)*np.interp(t,u,tp),bh,co)
        return c
    def log(s,K,r0,r1,col,n=16,layer=KNIT,vlen=2.6,ends=True,flute=0.,sides=14):
        c=cr(np.asarray(K,float),s.q(n,max(3,n//2),max(2,n//4)));u=np.linspace(0,1,len(c));s.m.tube(c,r0+(r1-r0)*u,layer,col,s.q(sides,max(5,sides*5//8),5),reps=1.,vlen=vlen,flute=flute)
        if ends:
            for i,d in((0,c[0]-c[1]),(-1,c[-1]-c[-2])): s.m.disc(c[i]+nz(d)*.01,r0 if i==0 else r1,C['gold'],d,n=s.q(14,9,5))
        return c
    def twig(s,p,r=.04,col=None,vlen=.6): s.m.tube(np.asarray(p,float),r,ROPE,C['cream'] if col is None else col,s.q(5,4,3),vlen=vlen)
    def thread(s,a,b,r=.022,col=None,sag=0.,n=2,glow=0.):
        t=np.linspace(0,1,max(2,n))[:,None];p=np.asarray(a)*(1-t)+np.asarray(b)*t;p[:,1]-=sag*4*(t*(1-t))[:,0];s.m.tube(p,r*s.q(1,1.3,2.2),CORD,C['peri'] if col is None else col,s.q(4,3,3),vlen=.35,glow=glow)
    def lamp(s,p,top=None,k=1.,auto=True):
        p=np.asarray(p,float);s.m.lathe(p,[(.02,-.24*k),(.12*k,-.2*k),(.2*k,-.05*k),(.19*k,.08*k),(.08*k,.2*k),(.03,.24*k)],COIL,C['cream'],s.q(10 if k<1.8 else 18,7 if k<1.8 else 10,5),2.,.3,glow=1.)
        if top is not None and s.l<2: s.hg.append((p,top,k)) if auto else s.thread(p+UP*.2*k,top,.014,C['cream'])
    def thatch(s,F,courses,n,col,drop=.5,thick=.2,wave=.1,u=(0,1)):
        """F(u,v)->(...,3) with v 0 at the eaves and 1 at the ridge, u along. Courses of grass, each with a ragged hem hanging over the one below"""
        nn=s.q(n,n//3,max(4,n//10));cs=s.q(courses,max(2,courses//2),2);uu=np.linspace(u[0],u[1],nn+1)
        for k in range(cs):
            v0,v1=k/cs,min(1,(k+1.35)/cs);hem=s.rg.uniform(-1,1,nn+1)*wave/cs;hem[::2]-=.35*wave/cs;vv=np.linspace(0,1,3);V=np.clip((v0+hem)[None]*(1-vv[:,None])+v1*vv[:,None],0 if k else -0.,1);P=F(np.broadcast_to(uu,V.shape),V);N=nz(np.cross(np.gradient(P,axis=1),np.gradient(P,axis=0)));N*=np.sign(N[...,1:2].mean()) or 1;P=P+N*(thick*np.array([1.25,.7,.25])[:,None,None])
            c=col(k/cs) if callable(col) else col;cc=np.broadcast_to(c,P.shape)*(1+.10*s.rg.uniform(-1,1,(1,nn+1,1)))*np.array([1.08,1,.72])[:,None,None];s.grid(P,THATCH,cc,1.6,1.6)
            s.grid(np.stack([P[0]-N[0]*thick*1.1,P[0]]),THATCH,cc[:1]*.6,1.6,1.6,two=True)
        if s.l<2:                                                             # loose ends along the hems
            for k in range(s.q(int(n*courses*1.1),int(n*courses*.25))):
                a=s.rg.uniform(*u);v=s.rg.integers(0,courses)/courses;P=F(np.array([[a,a+.004]]),np.array([[v,v]]))[0];Q=F(np.array([[a,a]]),np.clip(np.array([[v+.05,v-.06*s.rg.uniform(.5,1.6)]]),0,1))[0];t=nz(P[1]-P[0])*.05*s.rg.uniform(.6,1.5);nrm=nz(np.cross(P[1]-P[0],Q[0]-Q[1]));nrm*=np.sign(nrm[1]) or 1;o=nrm*thick*1.3;tri=np.array([Q[0]+o-t,Q[0]+o+t,Q[1]+o*1.1-UP*.1]);c=(col(v) if callable(col) else col)*s.rg.uniform(.85,1.25)
                for T in([[0,1,2]],[[0,2,1]]): s.p.add(tri,np.tile(nrm,(3,1)),np.array([[0,0],[.06,0],[.03,.4]]),THATCH,c,np.array(T))
    def window(s,c,right,out,w,h,frame='indigo',arch=True):
        c,right,out=np.asarray(c,float),nz(np.asarray(right,float)),nz(np.asarray(out,float));t=np.linspace(0,np.pi,s.q(13,8,5));top=c+UP*(h-w/2);arc=top+right*(np.cos(t)*w/2)[:,None]+UP*(np.sin(t)*w/2)[:,None] if arch else np.array([c+right*w/2+UP*h,c-right*w/2+UP*h]);ring=np.r_[[c+right*w/2],arc,[c-right*w/2]]
        mid=c+UP*h*.5;P=np.r_[[mid],ring];k=len(ring);T=np.array([[0,1+i,1+(i+1)%k] for i in range(k)]);T=T if np.cross(P[T[0,1]]-mid,P[T[0,2]]-mid)@out>0 else T[:,::-1];g=np.r_[.95,np.full(k,.5)]
        for o_,TT,nn in((.03,T,out),(-.03,T[:,::-1],-out)): s.p.add(P+out*o_,np.tile(nn,(k+1,1)),np.c_[(P-c)@right,(P-c)[:,1]]/1.2,HESS,srgb('#ffcf86'),TT,g)
        fr=np.r_[ring,[c+right*w/2]]
        if s.l<2: s.m.rope(np.r_[ring]+out*.06,.05,3,.055,.6,ROPE,[C[frame],C[frame]*1.2,C[frame]*.85],s.q(5,3),s.q(.12,.3),vlen=.4);s.twig([c+right*w/2+out*.05,c-right*w/2+out*.05],.07,C[frame]);s.twig([mid+right*w/2+out*.05,mid-right*w/2+out*.05],.03,C['plum']);s.twig([c+out*.05,c+UP*h+out*.05],.03,C['plum'])
        else: s.twig(fr+out*.05,.09,C[frame])
    def stair(s,P,w,rails=(1,1),cols=('gold','tan','ivory','pink'),rise=.19,post=1.5,lat=True):
        """P: centre line going up (n,3). Split-log treads, rope rails, and a smooth ramp to walk on"""
        P=np.asarray(P,float);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P[:,[0,2]],axis=0),axis=1))];n=max(2,int(round((P[-1,1]-P[0,1])/rise)));f=lambda d:np.stack([np.interp(d,L,P[:,i]) for i in range(3)],-1);tn=lambda d:nz((f(np.minimum(d+.15,L[-1]))-f(np.maximum(d-.15,0)))*[1,0,1]);e=L[-1]/n
        for k in range(0,n):
            d=(k+.5)*e;p=f(d);t=tn(d);r=np.cross(UP,t);s.box(p-UP*.0,[r,UP,t],[w,.1,e*1.12],PLANK,C[cols[(k*5+k//3)%len(cols)]]*s.rg.uniform(.86,1.08)) if s.l<2 else None
        D=np.linspace(0,L[-1],max(3,int(L[-1]/.5)));c=f(D);r=np.cross(UP,tn(D));
        for sg in(-1,1): s.log(c[::s.q(1,2,4)]+r[::s.q(1,2,4)]*sg*w*.42-UP*.2,.11,.11,C['fir'],n=len(c),sides=8,ends=False)
        if s.l==2: s.grid(np.stack([c-r*w/2,c+r*w/2],1),PLANK,C['tan'],1.2,1.2,m=s.m)
        if s.l==0: s.solid(np.stack([c-r*w/2,c+r*w/2],1)+UP*.05)
        for sg,on in zip((-1,1),rails):
            if not on: continue
            e_=c+r*sg*(w/2-.03)
            if s.l==0: s.wall(e_,1.15)
            s.m.rope(e_+UP*1.0,.04,2,.05,.9,ROPE,[C['cream'],C['rose']],s.q(5,3,3),s.q(.25,.6,2.),vlen=.5)
            if s.l<2:
                for d in np.arange(0,L[-1]+.01,post*s.q(1,2)): p=f(d)+np.cross(UP,tn(d))*sg*(w/2-.03);s.log([p-UP*.15,p+UP*1.08],.06,.05,C['plum'],n=3,sides=7,layer=ROPE)
                if lat and s.l==0:
                    for d in np.arange(0,L[-1]-.5,.5):
                        for a_,b_ in((d,d+.5),(d+.5,d)): s.twig([f(a_)+np.cross(UP,tn(a_))*sg*(w/2-.03)+UP*.1,f(b_)+np.cross(UP,tn(b_))*sg*(w/2-.03)+UP*.98],.018,C['gold'])
    def rail(s,p,h=1.05,post=1.8):
        p=np.asarray(p,float);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];f=lambda d:np.stack([np.interp(d,L,p[:,i]) for i in range(3)],-1)
        if s.l==0: s.wall(p,h+.1)
        D=np.linspace(0,L[-1],max(2,int(L[-1]/.6)));s.m.rope(f(D)+UP*h,.045,2,.055,.9,ROPE,[C['cream'],C['rose']],s.q(5,3,3),s.q(.25,.6,2.),vlen=.5)
        if s.l<2:
            for d in np.linspace(0,L[-1],max(2,int(L[-1]/post)+1)): s.log([f(d)-UP*.1,f(d)+UP*(h+.08)],.07,.055,C['plum'],n=3,sides=7,layer=ROPE)
            if s.l==0:
                st=L[-1]/max(1,round(L[-1]/.55))
                for d in np.arange(0,L[-1]-st*.5,st):
                    for a_,b_ in((d,d+st),(d+st,d)): s.twig([f(a_)+UP*.05,f(b_)+UP*(h-.03)],.02,C['gold'])
    def mast(s,x,z,h,cols,tuftkind='red',r=.42):
        g=self_g=s.gh(x,z)[0];K=[[x,g-.8,z],[x+.05,g+h*.5,z],[x,g+h,z]];s.bundle(K,r*.62,6,r*.42,cols,pitch=5.,bands=[(t,c) for t,c in zip(np.linspace(.1,.97,7),('sun','rose','ivory','sun','rose','ivory','sun'))],n=26)
        for k in range(5): a=k*1.257;tuft(s.f,[x+.15*np.cos(a),g+h-.05,z+.15*np.sin(a)],[np.cos(a)*.8,1,np.sin(a)*.8],1.3,(tuftkind,'plum')[k%2],k+x)
        if s.l==0: t=np.linspace(0,2*np.pi,9);s.wall(np.c_[x+r*np.cos(t),np.full(9,g-.5),z+r*np.sin(t)],4.)
    def wallseg(s,a,b,y,h,layer,col,open=(),tile=1.3,base=0.,solid=True,lining=None):
        """a straight woven wall from a to b (x,z) with openings: (distance of the middle, width, height, sill)"""
        a,b=np.asarray(a,float),np.asarray(b,float);L=np.hypot(*(b-a));d=(b-a)/L;at=lambda t,yy:np.stack(np.broadcast_arrays(a[0]+d[0]*t,yy,a[1]+d[1]*t),-1);xs=[0.]
        def panel(t0,t1,y0,y1):
            if t1-t0<.02 or y1-y0<.02: return
            n=max(2,int((t1-t0)/s.q(1.5,4,20))+1);m=max(2,int((y1-y0)/s.q(1.5,4,20))+1);s.grid(at(np.linspace(t0,t1,n)[None],np.linspace(y0,y1,m)[:,None]),layer,col,tile,tile)
        for t,w,hh,sill in sorted(open)+[(L,0,0,0)]:
            panel(xs[-1],t-w/2,y+base,y+h)
            if w: panel(t-w/2,t+w/2,y+sill+hh,y+h);panel(t-w/2,t+w/2,y+base,y+sill)
            if solid and s.l==0: s.wall(at(np.array([xs[-1],t-w/2]),y),h,base)
            if w and sill>.1 and solid and s.l==0: s.wall(at(np.array([t-w/2,t+w/2]),y),h,base)
            xs.append(t+w/2)
    def rimz(s,x,z0=10.,z1=32.):
        """how far out the edge of the island is, at each x"""
        x=np.atleast_1d(np.asarray(x,float));Z=np.linspace(z0,z1,221);D=s.rim(np.repeat(x,221),np.tile(Z,len(x))).reshape(len(x),-1);k=np.argmax(D<0,1);return Z[k]
    def spool(s,x,y,z,r=.42,h=1.1,col=None):
        c=C['rose'] if col is None else col;s.m.lathe([x,y,z],[(r*1.15,0),(r*1.2,.07),(r*.8,.14)],PLANK,C['gold'],s.q(14,9,5),2.,.6);s.m.lathe([x,y+.1,z],[(r*.75,0),(r*1.02,h*.2),(r*1.1,h*.45),(r*1.02,h*.7),(r*.75,h*.86)],CORD,c,s.q(16,9,5),7.,.35);s.m.lathe([x,y+h*.9,z],[(r*.8,0),(r*1.2,.05),(r*1.15,.12),(.01,.13)],PLANK,C['gold'],s.q(14,9,5),2.,.6)
    def hut(s,cx,cz,y,r,h,door,roof=4.,cols=None,walls=None,wins=(),dw=.42,over=1.1,base=-1.6,seats=True,tip=1.1,wl=None,bowl=0.,floor=True):
        """a round woven hut with a grass roof. door, wins: directions (maths angle in local axes)"""
        walls=C['tan'] if walls is None else walls;cols=cols or [C['muhly'],C['lilac'],C['rose'],C['muhly2'],C['plum']*1.3];A=np.linspace(door+dw,door+2*np.pi-dw,s.q(49,25,13));Y=np.array([base,0,h*.33,h*.66,h]);R=lambda yy:r*(1+bowl*np.sin(np.clip(yy/h,0,1)*np.pi));p=lambda a,yy,o=0.:np.stack(np.broadcast_arrays(cx+(R(yy)+o)*np.cos(a),y+yy,cz+(R(yy)+o)*np.sin(a)),-1)
        s.grid(p(A[None],Y[:,None]),WICK if wl is None else wl,walls,1.5,1.5)
        if s.l==0: s.wall(p(A,0*A),h,base)
        D=np.linspace(door-dw,door+dw,s.q(9,5,3));s.grid(p(D[None],np.array([2.75,h])[:,None]),WICK if wl is None else wl,walls,1.5,1.5);s.grid(p(D[None],np.array([base,0])[:,None]),WICK if wl is None else wl,walls,1.5,1.5)
        for k,a in enumerate(np.linspace(door+dw,door+2*np.pi-dw,11)): s.bundle(p(a,np.linspace(base,h+.15,4),.04),.1,4,.095,[C['brown']*1.2,C['tan']*.9,C['fir']],pitch=3.,bands=[(t,('sun','rose','indigo')[k%3]) for t in(.5,.9)],n=12,bh=.24)
        for yy in(h*.98,2.75): a=np.linspace(0,2*np.pi,s.q(48,24,10),endpoint=False);s.m.rope(p(a,np.full(len(a),yy),.12),.06,3,.07,1.,ROPE,[C['indigo'],C['blue'],C['indigo']*1.2],s.q(5,4,3),s.q(.25,.6,2.),closed=True,vlen=.5)
        for a in wins: o=np.array([np.cos(a),0,np.sin(a)]);s.window(p(a,1.05,.06),np.cross(UP,o),o,1.1,1.6)
        F=lambda u,v:np.stack([cx+(r+over)*(1-v)**.92*np.cos(u*2*np.pi)+0*v,y+h-.5+(roof+.5)*v**1.15+.06*np.sin(u*2*np.pi*5),cz+(r+over)*(1-v)**.92*np.sin(u*2*np.pi)],-1)
        s.thatch(F,s.q(6,4,2),64,lambda v:cols[int(v*5.99)%len(cols)],thick=.24);top=y+h+roof;s.bundle([[cx,top-.7,cz],[cx,top+.2,cz],[cx,top+tip,cz]],.12,5,.1,[C['gold'],C['tan']],pitch=2.,bands=[(.35,'indigo'),(.6,'sun')],n=8,bh=.2)
        if floor: s.m.disc(np.array([cx,y+.05,cz]),r-.02,C['tan']*.75,n=s.q(28,16,8),layer=PLANK);s.ringdeck(.35,r-.05,y+.07,30,o=(cx,cz));s.hub(cx,y+.07,cz)
        if seats:
            for k,a in enumerate(np.linspace(door+1.2,door+2*np.pi-1.2,6)): s.cushion(cx+(r-.85)*np.cos(a),cz+(r-.85)*np.sin(a),y+.07,('rose','indigo','sun','teal','mauve','coral')[k])
        s.lamp([cx,y+h-.4,cz],[cx,y+h+roof*.5,cz],2.)
        if s.l<2: q=[p(door+sg*dw*f,yy,.1) for sg,f,yy in((1,1,base*.3),(1,1,1.6),(1,.75,2.5),(1,0,2.95),(-1,.75,2.5),(-1,1,1.6),(-1,1,base*.3))];s.bundle(np.array(q),.1,4,.1,[C['gold'],C['coral']*.8,C['tan']],pitch=2.,n=24)
    def coltube(s,p,r,n=8):
        """something solid and round to bump into, along p"""
        p=np.asarray(p,float);r=np.broadcast_to(r,(len(p),));t=nz(np.gradient(p,axis=0));a=np.where(np.abs(t[:,1:2])<.9,UP,np.array([1.,0,0]));X=nz(np.cross(a,t));Y=np.cross(t,X);A=np.linspace(0,2*np.pi,n+1);s.solid(p[:,None]+(X[:,None]*np.cos(A)[None,:,None]+Y[:,None]*np.sin(A)[None,:,None])*r[:,None,None])
    def ringdeck(s,r0,r1,y,n,a0=0.,a1=2*np.pi,cols=('gold','tan','ivory','pink'),t=.14,dim=.8,o=(0,0),col=True):
        """a deck of planks laid like the spokes of a wheel"""
        n=s.q(n,n//2,max(4,n//5));A=np.linspace(a0,a1,n+1);o=np.array([o[0],0,o[1]])
        for k in range(n):
            g=lambda r:.007/max(r,.2);a,b=A[k],A[k+1];P=np.array([[r*np.cos(x),h,r*np.sin(x)] for h in(y,y-t) for r,x in((r0,a+g(r0)),(r1,a+g(r1)),(r1,b-g(r1)),(r0,b-g(r0)))])+o;c=C[cols[(k*7+k//3)%len(cols)]]*s.rg.uniform(.84,1.08)*dim;w=(A[1]-A[0])*r1/1.2;uv=np.array([[0,0],[0,(r1-r0)/1.2],[w,(r1-r0)/1.2],[w,0]])+s.rg.uniform(0,1,2);m=P.mean(0)
            for f in((0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):
                Q=P[list(f)];nn=nz(np.cross(Q[1]-Q[0],Q[2]-Q[0]));T=np.array([[0,1,2],[0,2,3]])
                if nn@(Q.mean(0)-m)<0: nn,T=-nn,T[:,::-1]
                s.m.add(Q,np.tile(nn,(4,1)),uv if f[0]!=f[3]-4 else uv*.2,PLANK,c,T)
        if s.l==0 and col: x=np.linspace(a0,a1,max(3,int((a1-a0)/.2)));s.solid(np.array([np.c_[r*np.cos(x),np.full(len(x),y),r*np.sin(x)]+o for r in(0. if r0<.6 else r0,r1)]))
    def hub(s,x,y,z,r=.42): s.m.lathe([x,y-.12,z],[(r,0),(r,.135),(r*.94,.15)],PLANK,C['fir'],s.q(18,10,6),3.,.6);s.m.disc(np.array([x,y+.03,z]),r*.95,C['gold']*.9,n=s.q(18,10,6))
    def pad(s,c,w,l,h,col):
        """a stuffed seat cushion, corners rounded"""
        n,m=s.q(13,7,4),s.q(13,7,4);u=np.linspace(-1,1,n);v=np.linspace(-1,1,m);V,U=np.meshgrid(v,u,indexing='ij');f=lambda t:np.sign(t)*np.abs(t)**.8;y=(np.maximum((1-np.abs(U)**5)*(1-np.abs(V)**9),0))**.45;k=1-.04*(1-y);s.grid(np.stack([c[0]+U*w/2*k,c[1]+y*h*(1+.12*np.cos(V*9.)),c[2]+V*l/2*k],-1),HESS,np.asarray(col)*(.6+.4*y)[...,None],.5,.5)
    def cushion(s,x,z,y,col,r=.48,h=.34): s.m.lathe([x,y,z],[(r*.9,0),(r,.1),(r*.98,h*.7),(r*.8,h)],COIL,C[col]*.9,s.q(16,10,6),2.,.9);s.m.disc(np.array([x,y+h,z]),r*.82,C['cream'],n=s.q(16,10,6))
def swirl(x,z,seed=0):
    """colours of the rug's swirls for free-hanging cloth"""
    a=np.sin(x*.55+1.3*np.sin(z*.31+seed)+seed)+np.sin(z*.47+1.6*np.sin(x*.27+seed*2))+.5*np.sin((x+z)*.9+seed);b=(a+3)*1.15;k=np.floor(b).astype(int);f=b-k;P=np.array([C['muhly'],C['lilac'],C['muhly2'],C['plum']*1.25,C['muhly'],C['lilac']*.9,C['rose']]);c=P[k%7];return c*(1-.5*np.exp(-(f/.07)**2))[...,None]
