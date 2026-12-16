import json,math,numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree
import island
H=np.fromfile('height.bin','<f4').reshape(1201,1201).astype(float);h=nd.gaussian_filter(H,3);gz,gx=np.gradient(h);S=np.hypot(gx,gz)
G=np.array([l.split()[1:3] for l in open('D:/VRChat Worlds/PinkHillZone/Scene Backups/hill grove tools/data/groves.txt') if l.strip()],float);GT=cKDTree(G)
P=json.load(open('plan.json'));NET=json.load(open('network.json'))
def at(a,p):
    p=np.atleast_2d(p);return nd.map_coordinates(a,[p[:,1]+600,p[:,0]+600],order=1,mode='nearest')
Y,X=np.mgrid[-600:601,-600:601]
IN=(island.sd(np.c_[X.ravel(),Y.ravel()].astype(float))).reshape(X.shape)
