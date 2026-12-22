# long ropes (roof rims, seams) that run through a room: keep only runs seen from the room
from relamp import *;from scipy.spatial import cKDTree as KD
R=pickle.load(open('th/poke.pkl','rb'));C={};J=[]
for h,k,c,ja,je,f,ln,ctr,sz in R:
    if k not in C:C[k]=rd(k)
    V,T=C[k]
    if round(float(V['w'][T[ja[0],0],0]))==7 and sz>2.5 and len(ja)>90:J.append((h,k,c,ja,je))
P=[];N=[]
for h,k,c,ja,je in J:
    V,T=C[k];p=V['p'][T[je]].astype(float);n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);n/=np.linalg.norm(n,axis=1)[:,None]+1e-12;P.append(rot(h,p.mean(1))+plog.PLC[h][:3]);N.append(rot(h,n))
P_=np.concatenate(P);N_=np.concatenate(N);a=np.arange(16)*np.pi/8;D=np.stack([np.cos(a),0*a-.25,np.sin(a)],1);D/=np.linalg.norm(D,axis=1)[:,None]
O=np.repeat(P_+N_*.05,16,0);d=np.tile(D,(len(P_),1));t,_=look.rays(O,d,np.full(len(O),7.));t=np.where(t<0,7,t).reshape(-1,16);down,_=look.rays(P_+N_*.05,np.tile([0,-1.,0],(len(P_),1)),np.full(len(P_),4.))
vis=((t>1.).sum(1)>=5)&(down>.9)&((t>6.9).sum(1)<2);o=0;K=[];I=[];CM=[]
for (h,k,c,ja,je),p in zip(J,P):
    v=vis[o:o+len(je)];tt=t[o:o+len(je)];o+=len(je)
    if v.sum()<8:continue
    ln=np.linalg.norm(np.ptp(p[v],0))
    if ln<.25:continue
    K.append((h,k,c,ja,je[v],ln));i=np.nonzero(v)[0][np.argsort(np.abs(p[v]-p[v].mean(0)).sum(1))[0]];q=np.clip(tt[i],0,2.6);b=q.argmax();I.append((f'{h} c{c} {ln:.1f}m',p[i],1));CM.append(p[i]+D[b]*(q[b]-.25))
pickle.dump((K,I,CM),open('th/rope.pkl','wb'));print(len(J),len(K),sorted({x[0] for x in K}))
for s in range(0,len(I),24):look.sheet(I[s:s+24],f'R{s//24}.jpg',75,6,cams=CM[s:s+24])
