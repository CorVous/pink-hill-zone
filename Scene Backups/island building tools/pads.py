# Level places cut and filled for the buildings. Each: centre x,z, heading (deg, where the door looks), half size along / across, height, blend width
import numpy as np
PADS=dict(hall=(28.,84.,195.,14.6,6.9,-.62,5.),
          tower=(64.,208.,205.,4.6,4.6,5.72,7.))
def local(q,p): a=np.radians(p[2]);u=np.array([np.cos(a),np.sin(a)]);v=np.array([np.sin(a),-np.cos(a)]);d=q-np.array(p[:2]);return d@v,d@u          # right, forward
def sst(x): t=np.clip(x,0,1);return t*t*(3-2*t)
def off(q,p): x,z=local(q,p);return np.hypot(np.maximum(np.abs(z)-p[3],0),np.maximum(np.abs(x)-p[4],0))
def fill(q,h):
    """metres to add at points q (x,z) whose ground height is h"""
    o=np.zeros(len(q))
    for p in PADS.values(): o+=(p[5]-h-o)*(1-sst(off(q,p)/p[6]))
    d=rugfill(q,h+o);return o+d

RUG=(-267.24,9.24,135.,-1.67)                                                 # the Rug House's doorway: x, z, heading, floor height
def rugfill(q,h):
    """a flat room and forecourt dug into the slope. Under the lifted rug the sides are steep, out in front they ease off"""
    x,z=local(q,RUG);back=np.maximum(np.hypot(x/7.7,np.minimum(z,0)/10.9)-1,0)*7.7;d=np.hypot(back,np.maximum(z-4.5,0));w=.9+5.6*sst((z-.6)/4.2);return (RUG[3]-h)*(1-sst(d/w))

def fine(q):
    """how small the ground triangles must be near the edges of the level places"""
    r=np.full(len(q),99.)
    for p in PADS.values(): d=off(q,p); r=np.where((d>-1)&(d<p[6]+1.5)&(d>.0),np.minimum(r,1.6),r)
    x,z=local(q,RUG);b=np.hypot(x/7.7,np.minimum(z,0)/10.9)*7.7;r=np.where((b<15)&(z<9)&(z>-13),np.minimum(r,np.where(z<3,np.where(b<6.2,1.6,np.where(b<9.8,.7,1.5)),1.)),r);return r
