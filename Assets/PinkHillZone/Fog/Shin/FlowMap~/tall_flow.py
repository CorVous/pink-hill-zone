# How the two taller fogs run out from the column: FogOut.asset's data (out.bin), 256 x 256 x 4 floats. Needs hill.bin (flow_map.py). oset.cs in Scene Backups/fog blanket tools/shin loads out.bin into the texture.
# RG: which way the fog here left the column. B: how far it has come since (m), counted as if it had kept the speed it had at the foot, so
#     it counts faster where the fog is slower. Both follow the way it really took, round the hills. The rolling fog reads these.
# A:  the same count straight outwards, for the column's spread-out layer.
# The fog is tall, so only the larger hills turn it.
import numpy as np
from scipy.ndimage import gaussian_filter as G,map_coordinates as M
import sys;SOFT_A,SOFT_B=(float(v) for v in(sys.argv[1:3] if len(sys.argv)>2 else (42,32)));FOOT=50.0;N=512;S=1200/N
def count(r):return np.where(r<FOOT,FOOT*np.log(np.maximum(r,2)/FOOT),FOOT/1.5*((np.maximum(r,FOOT)/FOOT)**1.5-1))
def back(s):return np.where(s<0,FOOT*np.exp(np.minimum(s,0)/FOOT),FOOT*(1+1.5*np.maximum(s,0)/FOOT)**(2/3))       # the same as in FogCells.cginc
V=np.fromfile('hill.bin','<f2').reshape(N,N,4).astype(float)
X,Z=np.meshgrid(*(2*[(np.arange(N)+.5)*S-600]));r=np.hypot(X,Z)+1e-6
ux,uz=G(V[...,0],22/S),G(V[...,1],22/S);l=np.hypot(ux,uz)+1e-6
b=np.clip((r/8).astype(int),0,110);mean=G(np.bincount(b.ravel(),l.ravel())/np.maximum(np.bincount(b.ravel()),1),2)
mod=np.clip(G(l/np.interp(r/8-.5,np.arange(len(mean)),mean),10/S),.6,1.5)          # faster or slower than others as far out: the hills' part
k=np.clip((r-30)/60,0,1);dx,dz=(1-k)*X/r+k*ux/l,(1-k)*Z/r+k*uz/l;d=np.hypot(dx,dz);dx,dz=dx/d,dz/d
speed=np.where(r>FOOT,(FOOT/np.maximum(r,FOOT))**.5,1)*(1+(mod-1)*np.clip((r-40)/60,0,1))
# back along the way it took, from everywhere at once
Q=256;x,z=np.meshgrid(*(2*[(np.arange(Q)+.5)*1200/Q-600]));x,z=x.ravel().copy(),z.ravel().copy();come=np.zeros(Q*Q);on=np.hypot(x,z)>FOOT;H=3.
for i in range(420):
    j=np.flatnonzero(on)
    if not len(j):break
    f=lambda a,x,z:M(a,[(z+600)/S-.5,(x+600)/S-.5],order=1,mode='nearest');px,pz=x[j],z[j];mx,mz=px-H/2*f(dx,px,pz),pz-H/2*f(dz,px,pz)
    x[j]=px-H*f(dx,mx,mz);z[j]=pz-H*f(dz,mx,mz);come[j]+=H/f(speed,mx,mz);on[j]=np.hypot(x[j],z[j])>FOOT
left=on.sum();e=np.hypot(x,z);come+=count(e);ax,az=(x/np.maximum(e,1e-3)).reshape(Q,Q),(z/np.maximum(e,1e-3)).reshape(Q,Q);come=come.reshape(Q,Q)
gx,gz=np.meshgrid(*(2*[(np.arange(Q)+.5)*1200/Q-600]));gr=np.hypot(gx,gz);w=np.clip((gr-60)/60,0,1);q=1200/Q
# how far round it went and how much longer it took than over flat ground, softened: fog from both sides of a hill meets behind it, and following
# that exactly would smear the pattern there
round_=np.angle((ax+1j*az)*np.exp(-1j*np.arctan2(gz,gx)));longer=come-count(gr)
def soften(A,B):
    t=np.arctan2(gz,gx)+TURN*G(round_*w,A/q);return np.cos(t),np.sin(t),count(gr)+LATE*G(longer*w,B/q)
TURN,LATE=1.,1.
ax,az,come=soften(SOFT_A,SOFT_B)
# straight outwards
th=np.arctan2(gz,gx);R=np.arange(0,860,2.);A=np.linspace(-np.pi,np.pi,1440,endpoint=False);px=(np.outer(np.cos(A),R)+600)/S-.5;pz=(np.outer(np.sin(A),R)+600)/S-.5
s=np.where(R>FOOT,(FOOT/np.maximum(R,FOOT))**.5,1)*(1+(M(mod,[pz,px],order=1,mode='nearest')-1)*np.clip((R-40)/60,0,1)*.7)
c=np.cumsum(2/s,1)-2/s[:,:1];c=np.vstack([c,c[:1]]);far=M(c,[(th+np.pi)/(2*np.pi)*1440,gr/2],order=1,mode='nearest')
np.dstack([ax,az,come,far]).astype('<f4').tofile('out.bin')
if __name__=='__main__':
    print('ways that never got back',left)
    def where(t):rr=back(come-t);return ax*rr,az*rr
    q0=(gr>70)&(gr<520)
    for t in(-168,-84,0,84,168):
        a,b=where(t);J=[np.gradient(v,q) for v in(a,b)];m=np.stack([np.stack([J[0][1],J[0][0]],-1),np.stack([J[1][1],J[1][0]],-1)],-2);sv=np.linalg.svd(m[q0],compute_uv=False)
        print(f'carried {t} m: patches drawn {np.percentile(1/np.maximum(sv[:,0],1e-3),[5,50,95]).round(2)} to {np.percentile(1/np.maximum(sv[:,1],1e-3),[5,50,95]).round(2)} times their size, folded {(np.linalg.det(m[q0])<0).mean():.3f}')
    a=np.unwrap(np.unwrap(np.arctan2(az,ax),axis=0),axis=1);ga=[np.angle(np.exp(1j*np.diff(np.arctan2(az,ax),axis=k,prepend=0))) for k in(1,0)];gb=np.gradient(come,q);det=ga[0]/q*gb[0]-ga[1]/q*gb[1]
    vx,vz=-ga[1]/q/det,ga[0]/q/det;ux_,uz_=gx/gr,gz/gr;V0=3.5;out=(vx*ux_+vz*uz_)*V0;bend=np.degrees(np.arctan2(ux_*vz-uz_*vx,vx*ux_+vz*uz_));np.save('meant.npy',np.dstack([vx,vz]))
    fx,fz=(M(v,[(gz+600)/S-.5,(gx+600)/S-.5],order=1) for v in(dx,dz));wb=np.degrees(np.arctan2(ux_*fz-uz_*fx,fx*ux_+fz*uz_))
    for m in(60,100,150,200,300,400):
        k=abs(gr-m)<6;print(m,'m: outwards',np.percentile(out[k],[5,50,95]).round(2),'m/s, turned',np.percentile(abs(bend[k]),[50,95]).round(0),'deg, the ground flow turns',np.percentile(abs(wb[k]),[50,95]).round(0),'alike',np.corrcoef(bend[k],wb[k])[0,1].round(2))
