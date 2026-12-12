import numpy as np,csv,json,scipy.sparse as sp
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from scipy.sparse.csgraph import dijkstra
from PIL import Image,ImageDraw
import lantern_mound as M
H=np.fromfile('height.bin','<f4').reshape(1201,1201).astype(float)
L=np.array([-314.,134.]);S=np.array([-178.,126.]);PV=np.array([-203.,154.]);d=(S-L)/np.hypot(*(S-L))
x0,x1,z0,z1=-360,-150,50,215;st=1.
xs=np.arange(x0,x1+1);zs=np.arange(z0,z1+1);X,Z=np.meshgrid(xs,zs);P=np.c_[X.ravel(),Z.ravel()].astype(float)
gone=[(c[1],c[2]) for c in json.load(open('../fit/place.json'))['clear']]
T=[(float(r[1]),float(r[3]),float(r[6])) for r in csv.reader(open('trees.csv'))]
G=[l.split() for l in open('newinst/groves.txt')];T+=[(float(g[1]),float(g[2]),1.1*float(g[4])) for g in G if min(np.hypot(float(g[1])-a,float(g[2])-b) for a,b in gone)>.05]
T=np.array(T);kd=cKDTree(T[:,:2]);dt,ti=kd.query(P)
h=nd.gaussian_filter(M.ground(H,P,False).reshape(X.shape),1.)
NET=[np.array(t['p']) for t in json.load(open('network.json'))];old=np.concatenate(NET);do=cKDTree(old).query(P)[0]
c=1+30*np.clip((3.2-(dt-T[ti,2]+.6))/1.5,0,1)
rl=np.hypot(*(P-L).T);al=np.abs((np.degrees(np.arctan2(*(P-L).T[::-1])-np.arctan2(d[1],d[0]))+180)%360-180)
c+=np.where((rl<31)&(al>np.interp(rl,[14,22,27,31],[8,14,50,190])),80,0)+np.where(np.hypot(*(P-PV).T)<21,60,0)
c*=1+2.2*np.exp(-(do/5)**2)
n0,n1=X.shape;idx=np.arange(n0*n1).reshape(n0,n1);C=c.reshape(n0,n1);I,J,V=[],[],[]
for a in range(-5,6):
    for b in range(-5,6):
        if (a or b) and np.gcd(a,b)==1:
            A=(slice(max(0,-a),n0-max(0,a)),slice(max(0,-b),n1-max(0,b)));B=(slice(max(0,a),n0-max(0,-a)),slice(max(0,b),n1-max(0,-b)))
            l=np.hypot(a,b);g=np.abs(h[B]-h[A])/l;I.append(idx[A].ravel());J.append(idx[B].ravel());V.append((l*(.5*(C[A]+C[B])+(g/.25)**2*.9+np.maximum(0,g-.25)*160)).ravel())
def res(p,s_):
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];t=np.linspace(0,s[-1],int(s[-1]/s_)+1);return np.stack([np.interp(t,s,p[:,k]) for k in(0,1)],1)
from scipy.interpolate import splprep,splev
from scipy.optimize import differential_evolution
Hs=nd.gaussian_filter(H,1.5);CC=nd.gaussian_filter(np.minimum(C,8),1.)
def curve(v,m=.5):
    K=np.r_[[L+d*14.,L+d*17.5,L+d*21.],v.reshape(-1,2),[S]];k,u=splprep(K.T,s=0,k=3,u=np.r_[0,np.cumsum(np.hypot(*np.diff(K,axis=0).T))]);return res(np.array(splev(np.linspace(0,u[-1],240),k)).T,m)
def cost(v):
    p=curve(v,1.);h_=nd.map_coordinates(Hs,[p[:,1]+600,p[:,0]+600],order=1);h_[:8]=np.linspace(15,h_[8],8) if len(h_)>8 else 15
    g=np.abs(h_[5:]-h_[:-5])/5;t=np.diff(p,axis=0);a_=np.unwrap(np.arctan2(t[:,1],t[:,0]));cu=np.abs(a_[4:]-a_[:-4])/4
    return len(p)+(np.maximum(g-.21,0)**2).sum()*900+(np.maximum(cu-.085,0)**2).sum()*9000+(nd.map_coordinates(CC,[p[:,1]-z0,p[:,0]-x0],order=1,mode='nearest')-1).clip(0).sum()*1.2
p=curve(np.array([-283.,125.,-262.,136.,-257.,144.,-196.,126.]))
hn=M.ground(H,p,False);n=len(p);s_=np.arange(n)*.5;do_=cKDTree(old).query(p)[0];G=.5*.19
t=hn.copy();fix=np.zeros(n,bool);fix[:6]=1;t[:6]=15.0;r_=np.hypot(*(p-L).T)
fix|=(do_<2.2)&(r_>40);fix[-8:]=1
from scipy.optimize import lsq_linear
LIM=.285;tgt=hn.copy();tgt[r_<17.2]=15.;w_=np.where(r_<17.2,40.,np.where(fix,25.,1.));A_=np.tril(np.ones((n,n)))[:,1:]*0+np.tril(np.ones((n,n-1)),-1)
D2=np.diff(np.eye(n-1),axis=0)*14
e_=lsq_linear(np.r_[A_*w_[:,None],D2],np.r_[(tgt-15.)*w_,np.zeros(n-2)],bounds=(-LIM*.5,LIM*.5)).x;t=15.+A_@e_
gr=np.abs(t[6:]-t[:-6])/3
print('length',n*.5,'natural max',(np.abs(hn[6:]-hn[:-6])/3).max().round(2),'graded max',gr.max().round(2),'mean',gr.mean().round(2),'cut',(hn-t).max().round(2),'fill',(t-hn).max().round(2),'tree clearance',(kd.query(p)[0]-T[kd.query(p)[1],2]).min().round(2),'at crossing off by',np.abs((t-hn)[(do_<1.5)&(r_>40)]).max().round(2),'crossing m',((do_<1.2)).sum()*.5)
print([(int(a),round(b,1),round(c_,1)) for a,b,c_ in zip(s_[::16],hn[::16],t[::16])])
np.save('graded.npy',np.c_[p,t])
np.save('route.npy',p)
s=6;I=Image.new('RGB',((x1-x0)*s,(z1-z0)*s));gz,gx=np.gradient(h);sh=np.clip(.6+gx*.9-gz*.6,0.1,1);con=(np.abs((h/2)-np.round(h/2))<.06);im=np.stack([sh*210,sh*120,sh*180],2);im[con]*=.7;I=Image.fromarray(im.astype('u1')[::-1]).resize(I.size);D_=ImageDraw.Draw(I);u=lambda q:((q[0]-x0)*s,(z1-q[1])*s)
for t in NET:D_.line([u(q) for q in t],fill=(255,235,120),width=5)
D_.line([u(q) for q in p],fill=(255,255,255),width=7)
for t in T:
    if x0<t[0]<x1 and z0<t[1]<z1:a,b=u(t);r=t[2]*s;D_.ellipse((a-r,b-r,a+r,b+r),fill=(40,90,60))
for q,r in((L,17),(PV,16),(S,2)):a,b=u(q);D_.ellipse((a-r*s,b-r*s,a+r*s,b+r*s),outline=(60,60,255),width=4)
I.save('route.png')
