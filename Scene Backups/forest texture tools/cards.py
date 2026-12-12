import sys; sys.path.insert(0,'tools'); from lib import *
rng=np.random.default_rng(7)
def sprites(name,base,op='Opacity',min_area=4000,erode=0,ext='2K-JPG',rows=None,scale=1.):
    """cut each leaf out of a leaf-set photo; base = side its stem is on (L R T B). Returned as (along stem, across)."""
    p=f'{S}{name}/{name}_{ext}_'; c=load(p+'Color.jpg'); a=load(p+op+'.jpg')[...,0]; n=load(p+'NormalGL.jpg')*2-1
    if scale!=1:
        sz=(int(c.shape[1]*scale),int(c.shape[0]*scale)); c=load(p+'Color.jpg',sz); a=load(p+op+'.jpg',sz)[...,0]; n=load(p+'NormalGL.jpg',sz)*2-1
    m=a>.5
    if erode: m=ndi.binary_opening(m,iterations=erode)
    lab,k=ndi.label(ndi.binary_dilation(m,iterations=3)); out=[]
    for i,s in enumerate(ndi.find_objects(lab)):
        mm=(lab[s]==i+1)&m[s]
        if mm.sum()<min_area*scale*scale: continue
        C,N,M=c[s],n[s].copy(),mm
        # image axes: x right, y down. normal GL: +x right, +y up.  want array[i along stem base->tip, j across]
        if base=='B': C,N,M=C[::-1],N[::-1],M[::-1]; nt,nw=N[...,1],N[...,0]
        if base=='T': nt,nw=-N[...,1],N[...,0]
        if base=='L': C,N,M=[x.swapaxes(0,1) for x in(C,N,M)]; nt,nw=N[...,0],-N[...,1]
        if base=='R': C,N,M=[x.swapaxes(0,1)[::-1] for x in(C,N,M)]; nt,nw=-N[...,0],-N[...,1]
        # centre the stem line on the base
        out.append(dict(c=C,m=M,nt=nt,nw=nw,nz=N[...,2]))
    return out
def tint(sp,*cols,**k):
    for s in sp:
        s['l']=recolor(s['c'],*cols,mask=s['m'],**k)
    return sp
class Canvas:
    def __init__(s,w,h,ss=2):
        s.w,s.h,s.ss=w,h,ss; W,H=w*ss,h*ss
        s.rgb=np.zeros((H,W,3),np.float32); s.n=np.zeros((H,W,3),np.float32); s.n[...,2]=1; s.a=np.zeros((H,W),np.float32)
    def curve(s,sp,pts,width,shade=1.,tip_shade=None,flip=False,nz=1.,tilt=(0,0),c0=None):
        """lay a sprite along a polyline/bezier (pts in output px, y down); width = px across sprite's full width"""
        M=sp['m']; H,W=M.shape; pts=np.array(pts,float)*s.ss; width*=s.ss
        tt=np.linspace(0,1,64)
        if len(pts)==2: P=pts[0]+(pts[1]-pts[0])*tt[:,None]
        elif len(pts)==3: P=((1-tt)**2)[:,None]*pts[0]+(2*tt*(1-tt))[:,None]*pts[1]+(tt**2)[:,None]*pts[2]
        else: P=((1-tt)**3)[:,None]*pts[0]+(3*tt*(1-tt)**2)[:,None]*pts[1]+(3*tt**2*(1-tt))[:,None]*pts[2]+(tt**3)[:,None]*pts[3]
        seg=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; L=seg[-1]
        ni,nj=max(int(L*1.6),4),max(int(width*1.6),4)
        u=(np.arange(ni)+.5)/ni; d=u*L
        X=np.interp(d,seg,P[:,0]); Y=np.interp(d,seg,P[:,1]); tx=np.gradient(X); ty=np.gradient(Y); q=np.hypot(tx,ty)+1e-6; tx/=q; ty/=q
        v=(np.arange(nj)+.5)/nj; si=np.minimum((u*H).astype(int),H-1); sj=np.minimum((v*W).astype(int),W-1)
        if flip: sj=sj[::-1]
        I,J=np.meshgrid(si,sj,indexing='ij'); ok=M[I,J]
        c=.5 if c0 is None else c0
        off=(v-c)*width   # across dir = (-ty, tx) in image space
        px=(X[:,None]-ty[:,None]*off[None]).astype(int); py=(Y[:,None]+tx[:,None]*off[None]).astype(int)
        ok&=(px>=0)&(py>=0)&(px<s.rgb.shape[1])&(py<s.rgb.shape[0])
        I,J,px_,py_=I[ok],J[ok],px[ok],py[ok]
        sh=shade if tip_shade is None else (shade+(tip_shade-shade)*(I/H))[:,None]
        s.rgb[py_,px_]=sp['l'][I,J]*sh; s.a[py_,px_]=1
        iu=np.nonzero(ok)[0]; TX,TY=tx[iu],ty[iu]; fl=-1 if flip else 1
        nt,nw=sp['nt'][I,J],sp['nw'][I,J]*fl
        # tangent t=(tx,ty) image -> GL (tx,-ty); across=(-ty,tx) image -> GL (-ty,-tx)
        nx=nt*TX-nw*TY+tilt[0]; ny=-nt*TY-nw*TX+tilt[1]
        s.n[py_,px_]=np.stack([nx,ny,np.maximum(sp['nz'][I,J],.2)*nz],-1)
    def dots(s,xy,r,col,hi=None):
        for (x,y),rr in zip(np.array(xy)*s.ss,np.array(r)*s.ss):
            x0,x1,y0,y1=int(x-rr-1),int(x+rr+2),int(y-rr-1),int(y+rr+2)
            if x0<0 or y0<0 or x1>=s.a.shape[1] or y1>=s.a.shape[0]: continue
            yy,xx=np.mgrid[y0:y1,x0:x1]; dx,dy=(xx-x)/rr,(yy-y)/rr; R=dx*dx+dy*dy; m=R<1
            z=np.sqrt(np.maximum(1-R,0)); c=np.array(col)*(.45+.55*z[...,None])
            if hi is not None: g=np.exp(-((dx+.35)**2+(dy+.4)**2)*9)[...,None]; c=c*(1-g)+np.array(hi)*g
            s.rgb[y0:y1,x0:x1][m]=c[m]; s.a[y0:y1,x0:x1][m]=1; s.n[y0:y1,x0:x1][m]=np.stack([dx,-dy,z+.15],-1)[m]
    def out(s,name,sm=None):
        k=s.ss; f=lambda x:x.reshape(s.h,k,s.w,k,-1).mean((1,3))
        a=f(s.a[...,None])[...,0]; A=np.maximum(a,1e-4)[...,None]
        rgb=f(s.rgb*s.a[...,None])/A; n=f(s.n*s.a[...,None]); n=n/np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-4)
        rgb=dilate(rgb,a,.25); n=dilate(n,a,.25)
        save(f'out/{name}.png',np.dstack([srgb(rgb),a])); save(f'out/{name}_Normal.png',n*.5+.5); print(name,'coverage',(a>.5).mean(),'mean',(srgb(rgb[a>.5].mean(0))*255).astype(int))
def strip(diff,size,cols,keep=.3):  # a bark strip to use as a twig sprite
    c=load(diff,size); H,W=c.shape[:2]; x=np.linspace(-1,1,W)[None].repeat(H,0)
    s=dict(c=c,m=np.ones((H,W),bool),nt=np.zeros((H,W)),nw=x*.8,nz=np.sqrt(1-.64*x*x)); s['l']=recolor(c,*cols,keep=keep)*(.5+.5*np.sqrt(1-x*x*.9))[...,None]; return s
def taper(s,p=1.,end=.15):
    s=dict(s); H,W=s['m'].shape; u=np.linspace(0,1,H)[:,None]; x=np.abs(np.linspace(-1,1,W))[None]; s['m']=s['m']&(x<(1-(1-end)*u**p)); return s
