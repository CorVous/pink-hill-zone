import numpy as np,glob
from scipy import ndimage as nd
from PIL import Image
def im(k,t,m='RGB'): 
    f=glob.glob(f'dl/mat/{k}/*_{t}.jpg');return np.asarray(Image.open(f[0]).convert(m)).astype(float)/255 if f else None
def count(a):                                  # strongest repeat across and down, in cycles per picture
    F=np.abs(np.fft.rfft2(a-a.mean()));F[0,0]=0;i,j=np.unravel_index(F.argmax(),F.shape);return (i if i<=a.shape[0]//2 else i-a.shape[0]),j
for k in('Rope001','Fabric026','Fabric085','Wicker009B'): print(k,im(k,'Displacement','L').shape,count(im(k,'Displacement','L')))
def crop(a,x,w,y,h,bl):                        # cut whole repeats out and fade the edges into each other so it tiles
    H,W=a.shape[:2];r=lambda q,n:(np.arange(n)+q)%[H,W][0]
    b=a[np.ix_((np.arange(h+bl)+y)%H,(np.arange(w+bl)+x)%W)];s=lambda n:np.linspace(0,1,bl)
    f=s(bl)[None,:,None];b[:,:bl]=b[:,:bl]*f+b[:,w:w+bl]*(1-f);f=s(bl)[:,None,None];b[:bl]=b[:bl]*f+b[h:h+bl]*(1-f);return b[:h,:w]
def make(k,out,box,size=1024,keep=.12,ao=.5,nscale=1.):
    c,n,d=im(k,'Color'),im(k,'NormalGL'),im(k,'Displacement','L')[...,None];a=im(k,'AmbientOcclusion','L');A=np.concatenate([c,n*2-1,d,(a if a is not None else np.ones(d.shape[:2]))[...,None]],2)
    if box: A=crop(A,*box)
    h,w=A.shape[:2];A=np.stack([np.asarray(Image.fromarray(A[...,q].astype('f4')).resize((size,size),Image.LANCZOS)) for q in range(8)],2)
    # squeezing the picture changes its slopes
    nx,ny=A[...,3]*nscale*(w/size),A[...,4]*nscale*(h/size);nx,ny=nx*size/max(w,h),ny*size/max(w,h);N=np.stack([nx,ny,np.maximum(A[...,5],.2)],2);N/=np.linalg.norm(N,axis=2)[...,None]
    l=A[...,:3]@[.3,.59,.11];hue=A[...,:3]/np.maximum(l,.02)[...,None];hd=A[...,6];hd=(hd-np.percentile(hd,1))/(np.percentile(hd,99)-np.percentile(hd,1));hd=np.clip(hd,0,1);g=lambda s:nd.gaussian_filter(l,s,mode='wrap')
    l=l/g(size/6)*l.mean()                      # no big blotches, they would show as repeats
    v=l/l.mean()*(1-ao+ao*(.35+.85*hd))*A[...,7]**.6;v=v/v.mean()*.5;rgb=np.clip(v[...,None]*(1-keep+keep*hue/hue.mean((0,1))),0,1)
    Image.fromarray((np.dstack([rgb,hd])*255).astype('u1'),'RGBA').save(f'weave/{out}.png');Image.fromarray(((N*.5+.5)*255).astype('u1')).save(f'weave/{out}_N.png')
import sys
if len(sys.argv)>1: exec(open('weave/scan_jobs.py').read())
