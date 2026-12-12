# The main loop used to fade out beside the spawn in two separate ends. Both now run into one worn round at the spawn.
import json,numpy as np
N=json.load(open('network_prev.json')); p=np.array(N[0]['p']); S=np.array([0.,-2.56])
def arm(q,cut):      # q runs toward the spawn; swap its last metres for a smooth curve into S
    q=q[:-cut]; a=q[-1]; t=q[-1]-q[-9]; t/=np.hypot(*t); L=np.hypot(*(S-a)); c=a+t*L*.45; d=S-c; d/=np.hypot(*d); b=S-d*L*.3; u=np.linspace(0,1,int(L/.5)+2)[1:,None]
    return np.r_[q,(1-u)**3*a+3*u*(1-u)**2*c+3*u*u*(1-u)*b+u**3*S]
h=len(p)//2; A=arm(p[:h+1][::-1],10); B=arm(p[h:],10)
print('arm ends',A[-12],A[-1],B[-12],B[-1],'angle between',np.degrees(np.arccos(np.dot(*[ (S-x[-12])/np.hypot(*(S-x[-12])) for x in(A,B)]))))
N=[dict(name='Main loop, north arm',width=1.,wear=1.,p=A.round(3).tolist(),disc=1.1),dict(name='Main loop, west arm',width=1.,wear=1.,p=B.round(3).tolist(),disc=1.1)]+N[1:]
json.dump(N,open('network.json','w'))
