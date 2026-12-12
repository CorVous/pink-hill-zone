# Cuts and fills the hillside along the path to the Lace Lantern, so the climb stays gentle and meets the door without a step.
import numpy as np,os
from scipy import ndimage as nd
from scipy.spatial import cKDTree
L=np.array([-314.,134.]);S=np.array([-178.,126.]);D=(S-L)/np.hypot(*(S-L));FLOOR=15.04
def sst(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
R=np.load('graded.npy') if os.path.exists('graded.npy') else None      # x, z, height every 0.5 m, door first
kd=cKDTree(R[:,:2]) if R is not None else None
def fill(q,h,flat=3.2,out=10.):
    """metres to add at points q (x,z) whose ground height is h"""
    o=np.zeros(len(q))
    if kd is None: return o
    d,i=kd.query(q,k=8,distance_upper_bound=out+2);ok=np.isfinite(d[:,0]);d=np.where(np.isfinite(d),d,1e3);i=np.where(i<len(R),i,0)
    w=np.exp(-(d-d[:,:1])*1.6);t=(w*R[i,2]).sum(1)/w.sum(1);o[ok]=((t-h)*(1-sst(flat,out,d[:,0])))[ok];return o
def ground(H,q,new=True):
    h=nd.map_coordinates(H,[q[:,1]+600,q[:,0]+600],order=1);return h+fill(q,h) if new else h
