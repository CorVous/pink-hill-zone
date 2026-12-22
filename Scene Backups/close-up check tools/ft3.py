from hr import *
import struct,look
F=[l.split() for l in open('ftrees.txt')];mi=np.array([int(f[0]) for f in F]);M=np.array([[float(x) for x in f[3:]] for f in F]).reshape(-1,3,4)
with open('tg.bin','wb') as f: np.int32(int(gm.sum())).tofile(f);al['v'][gm].tofile(f);np.full(int(gm.sum()),-1,np.int32).tofile(f)
res=[];SK=[];BP=[]
for i in range(mi.max()+1):
    b=open('ftm%d.bin'%i,'rb').read();n=struct.unpack('<i',b[:4])[0];x=np.frombuffer(b[4:4+12*n],'<f4').reshape(-1,3).astype(float);o=4+12*n;ns=struct.unpack('<i',b[o:o+4])[0];o+=4;T=[]
    for s in range(ns): k=struct.unpack('<i',b[o:o+4])[0];T.append(np.frombuffer(b[o+4:o+4+4*k],'<i4').reshape(-1,3));o+=4+4*k
    T=T[int(F[np.nonzero(mi==i)[0][0]][1])];_,w=np.unique(np.round(x*2000).astype(int),axis=0,return_inverse=True);w=w.ravel();e=np.sort(np.concatenate([w[T[:,[0,1]]],w[T[:,[1,2]]],w[T[:,[2,0]]]]),1);u,c=np.unique(e,axis=0,return_counts=True);ov=np.unique(u[c==1]);fi=np.zeros(w.max()+1,int);fi[w]=np.arange(n);op=x[fi[ov]]
    W=M[mi==i];op=op if len(op) else x[np.unique(T)];bv=x[np.unique(T)];Y=W[0,1,:3]/np.linalg.norm(W[0,1,:3]);sc_=np.linalg.norm(W[0,1,:3]);ey=(bv@Y)*sc_;y0=ey.min();hi=0;lowm=ey<y0+.35;bl=bv[lowm];el=ey[lowm];cc=(bl.max(0)+bl.min(0))/2;H=bl-cc;H=H-np.outer(H@Y,Y);ax=np.cross(Y,[1,0,0]);ax/=np.linalg.norm(ax);ay=np.cross(Y,ax);sec=((np.arctan2(H@ay,H@ax)+np.pi)/(2*np.pi)*20).astype(int)%20
    base=np.array([bl[sec==k][el[sec==k].argmin()] for k in range(20) if (sec==k).any()])
    P=np.einsum('tij,kj->tki',W[:,:,:3],base)+W[:,None,:,3];t,h=rays(P.reshape(-1,3)+[0,-.0,0],np.tile([0,-1.,0],(P.shape[0]*P.shape[1],1)),6.,np.full(P.shape[0]*P.shape[1],-7),'tg.bin');u_,hu=rays(P.reshape(-1,3),np.tile([0,1.,0],(P.shape[0]*P.shape[1],1)),4.,np.full(P.shape[0]*P.shape[1],-7),'tg.bin');gap=np.where((h<0)|(hu>=0),0,t).reshape(P.shape[:2]).max(1)
    print(i,'trees',len(W),'open edge verts',len(op),'high up',hi,'base pts',len(base),'floating >1cm',(gap>.01).sum(),'>5cm',(gap>.05).sum(),'>20cm',(gap>.2).sum(),'worst',gap.max().round(2))
    for j_ in np.nonzero(gap>.01)[0]: SK.append((int(np.array([f[2] for f in F])[mi==i][j_]),gap[j_]))
    for j in np.argsort(-gap)[:2]: res.append((i,gap[j],P[j].mean(0)))
np.savez('ft3.npz',g=[r[1] for r in res],p=[r[2] for r in res],i=[r[0] for r in res])

look.sheet([('%d %.2f'%r[:2],r[2],1) for r in res],'ft3.jpg',60,6,[r[2]+[1.8,.5,1.5] for r in res])

open('sink.txt','w').write(''.join('%d %.4f\n'%x for x in SK));print('to sink',len(SK),'pct',np.percentile([x[1] for x in SK],[50,90,99,100]).round(2))
