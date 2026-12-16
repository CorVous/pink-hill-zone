import json,numpy as np
T=json.load(open('town.json'));L=T['lanes'];m=np.array(L['main']['p'])
near=lambda p:int(np.argmin(np.hypot(*(m-p).T)))
p=np.array(L['spin']['p']);d=np.array([np.hypot(*(m-a).T).min() for a in p]);i=int(np.argmin(d[:80]));p=p[i:];L['spin']['p']=np.vstack([m[near(p[0])],p]).tolist()
p=np.array(L['pile']['p']);e=m[near(p[-1])];k=max(2,int(np.hypot(*(e-p[-1]))/2));L['pile']['p']=np.vstack([p,np.linspace(p[-1],e,k)[1:]]).tolist()
json.dump(T,open('town.json','w'))
