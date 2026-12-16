# island-wide maps for the blanket: real ground height (16 bit), and where fog gathers
import numpy as np;from PIL import Image;from scipy import ndimage as nd
O='D:/VRChat Worlds/PinkHillZone/Assets/PinkHillZone/Fog/Blanket/';N=2048;S=1200/N
g=np.load('g2048.npy').astype(float);off=np.isnan(g);print('ground',np.nanmin(g),np.nanmax(g),'off island',off.mean().round(3))
i=nd.distance_transform_edt(off,return_distances=False,return_indices=True);g=g[tuple(i)]
H=np.clip((g+40)/100*65535+.5,0,65535).astype(np.uint16);Image.fromarray(H).save(O+'BlanketGround.png')
c=(np.arange(N)+.5)*S-600;X,Z=np.meshgrid(c,c);ns=np.load('noise.npy')[...,0].astype(float)/255
u=X/45*64%64;v=Z/45*64%64;a=u.astype(int);b=v.astype(int);fu=u-a;fv=v-b;nn=lambda p,q:ns[q%64,20,p%64];big=(nn(a,b)*(1-fu)+nn(a+1,b)*fu)*(1-fv)+(nn(a,b+1)*(1-fu)+nn(a+1,b+1)*fu)*fv
hollow=np.clip((nd.gaussian_filter(g,12/S)-g)/2.5,-1,1);G=np.clip(1-big+hollow*.22,.15,1)
G*=np.clip((nd.distance_transform_edt(~off)*S-2)/10,0,1)
# houses and sheds: anything solid in the town scan wider than a trunk
t=np.fromfile('../ln/occ.bin',np.dtype([('i','<i4'),('j','<i4'),('g','<f4')]));t=t[t['g']>5000];i0,j0=t['i'].min()-2,t['j'].min()-2;B=np.zeros((t['i'].max()-i0+3,t['j'].max()-j0+3),bool);B[t['i']-i0,t['j']-j0]=True
B=nd.binary_fill_holes(nd.binary_closing(B,iterations=2));lab,n=nd.label(B);sz=nd.sum(B,lab,range(1,n+1));keep=np.isin(lab,1+np.where(sz*.25>6)[0]);print('solid pieces',n,'kept as buildings',(sz*.25>6).sum())
d=nd.distance_transform_edt(~keep)*.5;ui=(X*2-i0);vj=(Z*2-j0);near=nd.map_coordinates(d,[ui.ravel(),vj.ravel()],order=1,cval=99).reshape(N,N);G*=np.clip((near-.2)/1.2,0,1)
import re
m=open('D:/VRChat Worlds/PinkHillZone/Assets/PinkHillZone/Fog/RollingFog.mat').read()
for k in range(6):
    q=re.search(rf'_Clear{k}: {{r: (\S+), g: (\S+), b: (\S+), a: (\S+)}}',m);x,y,z,r=map(float,q.groups());print('clear zone',x,y,z,r)
    if r>0:G*=np.clip((np.hypot(X-x,Z-z)-r)/1.5,0,1)
Image.fromarray(np.stack([(G*255+.5).astype(np.uint8),np.full((N,N),255,np.uint8),np.zeros((N,N),np.uint8)],-1)).save(O+'BlanketGather.png')
Image.fromarray(np.flipud((G*255).astype(np.uint8))).crop((1000,1200,1500,1700)).save('gather.png');Image.fromarray(np.flipud((G*255).astype(np.uint8))).resize((900,900)).save('gatherall.png')
