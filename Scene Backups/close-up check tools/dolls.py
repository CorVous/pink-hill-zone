exec(open('fullgap.py').read().split('print(n,')[0])
import look
for i in (468,469):
    p=P[pts(q[i])];c=np.r_[p.mean(0)[0],p[:,1].min()+.02,p.mean(0)[2]];d,h=rays(c[None],np.array([[0,-1.,0]]),5.,np.array([q[i]]));print(i,p.min(0),p.max(0),'drop',d-.02)
c=np.array([109.9,8.6,-166.7]);C=[c+[-1.2,.5,1.4],c+[1.2,.6,-1.3],c+[1.4,.3,.9],c+[.3,1.6,-.9]]
look.sheet([('d%d'%k,c,1) for k in range(4)],'dolls.jpg',65,4,C)
