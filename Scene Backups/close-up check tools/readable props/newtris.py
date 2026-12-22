# world centroids of all new triangles -> nt.npz (C, lab, tags)
import numpy as np,pickle,glob,collections,plog,math
B=collections.defaultdict(list)
for f in glob.glob('th/run7/*.rec'):
    for r in pickle.load(open(f,'rb')):
        if r['l']==0 and r['h'] in plog.PLC:
            x,y,zz,yaw,s=plog.PLC[r['h']];q=math.radians(yaw)
            for a in r['new'].values():c=np.array(a[0])[np.array(a[7])].mean(1);B[r['tag']].append(np.stack([x+c[:,0]*math.cos(q)+c[:,1]*math.sin(q),y+c[:,2],zz-c[:,0]*math.sin(q)+c[:,1]*math.cos(q)],1))
tags=list(B);np.savez('nt.npz',C=np.concatenate([np.concatenate(B[t]) for t in tags]),lab=np.concatenate([np.full(sum(map(len,B[t])),i) for i,t in enumerate(tags)]),tags=np.array(tags))
