# Makes ShinHills.asset's data (hill.bin). Needs g2048.npy, the ground's height as 2048 x 2048 floats (Scene Backups/fog blanket tools/shin).
# hset.cs in that folder loads hill.bin into the texture. Only needed again when the ground changes shape.
# Works out how heavy fog from the column runs over the island, once. Output: 512 x 512 half floats: velocity x, z (m/s), seconds since it left the foot, depth (times).
import numpy as np,time
from scipy.ndimage import gaussian_filter as G,zoom
from scipy.sparse import coo_matrix,diags
from scipy.sparse.linalg import spsolve
from scipy.sparse.csgraph import dijkstra
from PIL import Image
t0=time.time();N=512;S=1200/N
raw=np.load('g2048.npy').astype(float);raw[~np.isfinite(raw)]=-30;raw=np.maximum(raw,-30);z=raw.reshape(N,4,N,4).mean((1,3))       # row = z, column = x
X,Z=np.meshgrid((np.arange(N)+.5)*S-600,(np.arange(N)+.5)*S-600);r=np.hypot(X,Z-0)
isl=z>-26
for q in(3,10,40,150):
    w=G(isl*1.,q/S);fill=G(np.where(isl,z,0),q/S)/np.maximum(w,1e-9);z=np.where(isl|(w<.02),z,np.where(z>-29.9,z,fill)) if q<150 else np.where(isl|(z>-29.9),z,fill)
zs=G(z,2.0/S);base=G(z,60/S);rel=zs-base
print('height',z.min(),z.max(),'rel pct',np.percentile(rel[isl],[2,25,50,75,98]).round(1))
# Fog moves more easily where it can lie deep: low ground carries it, tops hardly do.
m=np.exp(-np.clip(rel,-12,12)/4.0);m=np.where(isl,m,1.0)
src=np.exp(-(r/30)**2);lam=1/160.0**2          # it thins into the air on the way
idx=np.arange(N*N).reshape(N,N);I=[];J=[];V=[];d=np.full((N,N),lam*1.0)*m.mean()
for a,b,ma,mb in((idx[:,:-1],idx[:,1:],m[:,:-1],m[:,1:]),(idx[:-1],idx[1:],m[:-1],m[1:])):
    k=2*ma*mb/(ma+mb)/S**2
    I+=[a.ravel(),b.ravel(),a.ravel(),b.ravel()];J+=[b.ravel(),a.ravel(),a.ravel(),b.ravel()];V+=[-k.ravel(),-k.ravel(),k.ravel(),k.ravel()]
A=coo_matrix((np.concatenate(V),(np.concatenate(I),np.concatenate(J))),shape=(N*N,N*N)).tocsc()+diags(d.ravel())
phi=spsolve(A.tocsc(),src.ravel()).reshape(N,N)
gz,gx=np.gradient(np.log(phi),S)              # log: direction and relative push stay well behaved far out
dx,dz=-gx,-gz;l=np.hypot(dx,dz)+1e-9
hz,hx=np.gradient(zs,S)
near=np.exp(-np.maximum(r-45,0)/60);want=.6+2.2*near       # the speeds Cor has now, as the average
push=np.clip(l/G(l,40/S),.35,2.2)                      # squeezed through dips it speeds up, in front of a hill it stalls
ux,uz=dx/l*want*push,dz/l*want*push
ux-=1.7*hx;uz-=1.7*hz                                # and it runs down slopes
# never flows back up into the column
out=(ux*X+uz*Z)/np.maximum(r,1);fix=np.maximum(.12*want-out,0);ux+=fix*X/np.maximum(r,1);uz+=fix*Z/np.maximum(r,1)
ux,uz=G(ux,3/S),G(uz,3/S);sp=np.hypot(ux,uz);k=np.minimum(1,3.2/sp);ux*=k;uz*=k;sp*=k
# seconds since it left the foot
I=[];J=[];V=[]
for a,b in((1,0),(0,1),(1,1),(1,-1),(2,1),(1,2),(2,-1),(1,-2)):
    ya=slice(max(0,-b),N-max(0,b));yb=slice(max(0,b),N-max(0,-b));xa=slice(0,N-a);xb=slice(a,N)
    p,q=idx[ya,xa].ravel(),idx[yb,xb].ravel();L=np.hypot(a,b)*S
    mx,mz=(ux.ravel()[p]+ux.ravel()[q])/2,(uz.ravel()[p]+uz.ravel()[q])/2;c=(mx*a+mz*b)/np.hypot(a,b)
    s=(sp.ravel()[p]+sp.ravel()[q])/2
    I+=[p,q];J+=[q,p];V+=[L/np.clip(.5*s+.5*c,.1*s,None),L/np.clip(.5*s-.5*c,.1*s,None)]
g=coo_matrix((np.concatenate(V),(np.concatenate(I),np.concatenate(J))),shape=(N*N,N*N)).tocsr()
T=dijkstra(g,indices=idx[r<45],min_only=True).reshape(N,N);T=G(T,6/S)
# depth: settles in hollows of every size, stands up against slopes it runs into, thin over tops and behind them
hol=lambda s:(G(z,s/S)-zs)
up=(ux*hx+uz*hz)/np.maximum(sp,.1)                       # climbing (+) or falling (-) along the flow
lay=1+.09*np.clip(hol(12),-6,6)+.055*np.clip(hol(40),-10,10)+1.6*np.clip(up,-.35,.35)
lay=np.clip(1.1*G(lay,2/S),.3,1.8)
f=np.dstack([ux,uz,T,lay]);f.astype('<f2').tofile('hill.bin')
ii=isl&(r<520)&(r>60)
print('speed pct',np.percentile(sp[ii],[2,25,50,75,98]).round(2),'depth pct',np.percentile(lay[ii],[2,25,50,75,98]).round(2),'T max',T[ii].max().round(),'turned from straight out, deg',np.percentile(np.degrees(np.arccos(np.clip(((ux*X+uz*Z)/(sp*r))[ii],-1,1))),[50,90]).round(),'curl/size grad*10s',np.percentile(np.abs(np.gradient(ux,S)[1])[ii]*5,[50,95,99]).round(2),'s',round(time.time()-t0,1))
from PIL import ImageDraw
def pic(a,lo,hi):return np.repeat((np.clip((a-lo)/(hi-lo),0,1)*255).astype('uint8')[::-1,:,None],3,2)
sh=np.clip(.55-.9*hx+.9*hz,0,1)*.6+np.clip((z+15)/50,0,1)*.4
im=Image.fromarray(np.hstack([pic(sh,0,1.1),pic(lay,.1,1.9),pic(np.where(isl,np.mod(T,40)/40,0),0,1)])).resize((2400,800));q=ImageDraw.Draw(im)
rng=np.random.default_rng(1)
for _ in range(900):
    x,y_=rng.uniform(-560,560,2);pts=[]
    for _ in range(14):
        i,j=int((y_+600)/S),int((x+600)/S)
        if not(0<=i<N and 0<=j<N and isl[i,j]):break
        pts.append(((x+600)/1.5,(600-y_)/1.5));v=np.hypot(ux[i,j],uz[i,j])+1e-6;x+=ux[i,j]/v*3;y_+=uz[i,j]/v*3
    if len(pts)>4:q.line(pts,fill=(255,int(max(0,255-90*v)),40),width=1);a,b=pts[-1];q.ellipse((a-1.5,b-1.5,a+1.5,b+1.5),fill=(255,255,255))
im.save('hill.png')
