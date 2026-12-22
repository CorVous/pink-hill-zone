# lamp light on big wall, floor and ceiling pieces: their corners are buried in posts, so they were baked with no lamp at all
import sys,os;sys.path[:0]=[os.path.dirname(os.path.abspath(__file__))+'/..',os.path.dirname(os.path.abspath(__file__))]
os.chdir(os.path.dirname(os.path.abspath(__file__))+'/..');os.environ['MPLBACKEND']='agg'
from bm import *;import look,plog,pickle,glob,time
from scipy.spatial import cKDTree
def rot(h,d,inv=False):
    x,y,z,yaw,s=plog.PLC[h];a=np.radians(yaw);c,n=np.cos(a),np.sin(a)
    if inv:return np.stack([d[:,0]*c-d[:,2]*n,d[:,1],d[:,0]*n+d[:,2]*c],1)
    return np.stack([d[:,0]*c+d[:,2]*n,d[:,1],-d[:,0]*n+d[:,2]*c],1)
L_=pickle.load(open('th/lamps.pkl','rb'));Q=[];W=[]
for k,j,c,s,col in L_:
    h,l,g=k.split('_')
    if l=='0' and len(j)==142:Q.append(rot(int(h),c[None])[0]+plog.PLC[int(h)][:3]);W.append(s[1]/.4)
Q=np.array(Q);W=np.array(W);tk=cKDTree(Q)
def lamp(P,N):
    P=P+N*.025;nb=tk.query_ball_point(P,7.);i=np.repeat(np.arange(len(P)),[len(x) for x in nb]);j=np.concatenate([np.array(x,int) for x in nb]) if len(i) else np.zeros(0,int);d=Q[j]-P[i];r=np.linalg.norm(d,axis=1)
    c=np.maximum((N[i]*d).sum(1)/r,0)*.85+.15;val=W[j]*c/(1+1.1*r*r);ok=val>.004;i,j,d,r,val=i[ok],j[ok],d[ok],r[ok],val[ok];hit=np.zeros(len(i),bool)
    for a in range(0,len(i),4000000):
        s=slice(a,a+4000000);t,_=look.rays(P[i[s]],d[s]/r[s,None],np.maximum(r[s]-.27,.01));hit[s]=t>=0
    return np.bincount(i,val*~hit,len(P))
if __name__=='__main__':
    t0=time.time();X=[];Y=[]
    for h in(22,14,2,47,65):
        V,T=rd('%d_0_plant'%h);k=np.nonzero(V['w'][:,1]>.02)[0];k=k[::7];P=rot(h,V['p'][k].astype(float))+plog.PLC[h][:3];p=lamp(P,rot(h,V['n'][k].astype(float)));y=V['w'][k,1];z=p>0;print(h,len(k),'seen %.2f'%z.mean(),'ratio pct',np.percentile(p[z]/y[z],[10,25,50,75,90]).round(2),'max',y.max())
    print(time.time()-t0)
