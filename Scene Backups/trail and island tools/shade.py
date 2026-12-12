# Soft shadows and contact shade of the hill groves on the ground (kept in the ground mesh, next to the trail's own shade)
import numpy as np
from scipy.spatial import cKDTree
from scipy import ndimage as nd
import island
LAMP=np.array([-314.,205.,134.])                                        # the lantern is the sun: the same point the bake and the materials use
def tosun(P): d=LAMP-P; return d/np.linalg.norm(d,axis=1)[:,None]
#      crown radius, crown middle height, half height, thickness, foot radius
K={'Parasol':(5.5,5.9,1.8,.85,.8),'LaceParasol':(5.6,6.5,2.3,.7,.7),'NetCanopy':(5.2,5.9,1.8,.45,.55),'Bristlecone':(2.4,4.2,2.,.65,1.),'SkeinParasol':(5.3,6.2,1.7,.85,.8),'YarnColumn':(4.4,5.4,1.6,.85,.9),'KnotTree':(1.3,2.7,2.2,.8,.7),'LoomBanyan':(7.6,5.3,1.1,.85,1.4),'NetPavilion':(13.2,7.2,1.6,.5,.6)}
H=np.fromfile('height.bin','<f4').reshape(1201,1201).astype(float)
L=[l.split() for l in open('newinst/groves.txt')]+[['NetPavilion','-203','154','0','1','0','-2']];   # the pavilion's canopy shades the ground like a crown
Q=np.array([(float(l[1]),float(l[2])) for l in L]); S=np.array([float(l[4]) for l in L]); D=np.array([K[l[0]] for l in L])
Y=nd.map_coordinates(H,[Q[:,1]+600,Q[:,0]+600],order=1)+island.droop(island.sd(Q)); C=np.c_[Q[:,0],Y+D[:,1]*S,Q[:,1]]; R,V,O,F=D[:,0]*S,D[:,2]*S,D[:,3],D[:,4]*S
h=D[:,1]*S; SC=tosun(C); CG=Q-SC[:,[0,2]]*(h/SC[:,1])[:,None]                        # about where each shadow falls
kc=cKDTree(CG); kq=cKDTree(Q)
def sst(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def pairs(kd,q,r):
    n=kd.query_ball_point(q,r); c=np.array([len(v) for v in n]); return np.repeat(np.arange(len(q)),c),np.concatenate([np.array(v,int) for v in n]) if c.sum() else np.zeros(0,int)
def cover(P):
    """how much sun the crowns take (0..1) at 3D ground points, and how much sky the crowns and trunks take"""
    q=P[:,[0,2]]; i,j=pairs(kc,q,30); e=np.c_[R[j],V[j],R[j]]; d=(C[j]-P[i])/e; s=SC[j]/e; s/=np.linalg.norm(s,axis=1)[:,None]; t=(d*s).sum(1); m=np.linalg.norm(d-s*t[:,None],axis=1); a=O[j]*(1-sst(.6,1.2,m))*(t>0)
    g=np.zeros(len(P)); np.add.at(g,i,np.log(1-np.minimum(a,.95))); sun=1-np.exp(g)
    i,j=pairs(kq,q,12); r=np.hypot(*(q[i]-Q[j]).T); a=.16*O[j]*np.exp(-(r/(R[j]*.75))**2)+.38*np.exp(-(np.maximum(r-F[j]*.6,0)/(F[j]*.8))**2); g=np.zeros(len(P)); np.add.at(g,i,np.log(1-a)); return sun,1-np.exp(g)
def factor(P,N):
    sun,sky=cover(P); nd_=np.clip((N*tosun(P)).sum(1),0,1); return (.4+.6*nd_*(1-sun))/(.4+.6*nd_)*(1-sky)
