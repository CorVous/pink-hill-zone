import numpy as np, glob
from PIL import Image
from scipy import ndimage as ndi
Image.MAX_IMAGE_PIXELS=None
S='tex/src/'
def lin(x): return np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
def srgb(x): x=np.clip(x,0,1); return np.where(x<=.0031308,x*12.92,1.055*x**(1/2.4)-.055)
def load(p,size=None,mode='RGB'):
    im=Image.open(p).convert(mode)
    if size: im=im.resize(size if isinstance(size,tuple) else (size,size),Image.LANCZOS)
    return np.asarray(im).astype(np.float32)/255
def save(p,a): Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8)).save(p)
LW=np.array([.2126,.7152,.0722],np.float32)
def hexl(h): return lin(np.array([int(h[i:i+2],16) for i in(0,2,4)],np.float32)/255)
def recolor(rgb_s,dark,mid,light,keep=.25,contrast=1.,mask=None,lo=3,hi=97):
    """luminance-ramp a photo into plant colours (linear), keeping some of its own hue variation"""
    l=lin(rgb_s); L=np.sqrt(np.maximum(l@LW,1e-5)); m=L if mask is None else L[mask]
    a,b,c=np.percentile(m,[lo,50,hi]); t=np.where(L<b,.5*(L-a)/(b-a+1e-5),.5+.5*(L-b)/(c-b+1e-5))
    t=np.clip(.5+(t-.5)*contrast,0,1.15)[...,None]
    D,M,H=[hexl(x) for x in(dark,mid,light)]
    r=np.where(t<.5,D+(M-D)*t*2,M+(H-M)*(t*2-1))
    chroma=l/np.maximum(l@LW,1e-4)[...,None]; mc=np.median(chroma.reshape(-1,3) if mask is None else chroma[mask],0)
    return np.maximum(r,0)*np.clip((chroma/mc),.4,2.2)**keep
def normalise(r,target=.5):   # detail convention: linear mean luminance = target/… shader multiplies by 1/target
    return r*(target/np.mean(r@LW))
def dilate(rgb,a,th=.35):
    idx=ndi.distance_transform_edt(a<th,return_distances=False,return_indices=True); return rgb[idx[0],idx[1]]
