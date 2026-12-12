import sys; sys.path.insert(0,'tools'); from lib import *
G='D:/Unity Projects/Pink Hill Zone/Assets/PinkHillZone/Forest/Game/Textures/'; B='D:/Unity Projects/Pink Hill Zone/Scene Backups/2026-12-10 before frame time, fog and fir wood/ForestGame/Textures/'
P='tex/src/rough_wood/rough_wood_'; N=1024
c=load(P+'diff_2k.jpg',N); n=load(P+'nor_gl_2k.jpg',N); r=load(glob.glob(P+'arm_2k.jpg')[0] if glob.glob(P+'arm_2k.jpg') else P+'rough_2k.jpg',N); r=r[...,1]
L=c.mean(-1,keepdims=True); c=np.clip(c*(L.mean()/ndi.gaussian_filter(L,(N/5,N/5,0),mode='wrap'))**.7,0,1)
q=recolor(c,'6a3038','c9a284','fbe6cc',keep=.2,contrast=.95); q=q*(.25/(q@LW).mean())
save('out/Wood_FirInside_Albedo.png',np.dstack([srgb(q),np.clip(1-r,0,1)])); save('out/Wood_FirInside_Normal.png',n)
# trunk maps: alpha = signed distance to the split's edge (.5 = edge, +-10 px), bark paint everywhere in RGB
a=np.asarray(Image.open(B+'Fir_Trunk_Albedo.png')).astype(np.float32)/255; nm=np.asarray(Image.open(B+'Fir_Trunk_Normal.png').convert('RGB')).astype(np.float32)/255*2-1
H,W=a.shape[:2]; m=a[...,3]>.5; T=lambda x:np.concatenate([x[:,-64:],x,x[:,:64]],1); U=lambda x:x[:,64:-64]
m=T(m); m=ndi.binary_closing(m,np.ones((61,9)),border_value=0)|m; m=ndi.binary_opening(m,np.ones((25,5)))
d=ndi.distance_transform_edt(m)-ndi.distance_transform_edt(~m); d=U(ndi.gaussian_filter(d,(6,1.5)))
rng=np.random.default_rng(4); z=lambda sy,sx:(lambda q:q/q.std())(ndi.gaussian_filter(rng.normal(size=(H,W)),(sy,sx),mode='wrap'))
d=d+z(90,14)*4.5+z(22,4)*1.8            # split widens and narrows, with torn slivers
A=np.clip(.5+d/20,0,1)
bark=a[...,:3][~(a[...,3]>.5)]; bark=np.median(bark,0); rgb=np.ones((H,W,3),np.float32)*bark
h=ndi.gaussian_filter(1/(1+np.exp(d*1.1)),(1,1),mode='wrap')*5.0   # bark stands ~6 cm proud of the wood (px units)
gx=(np.roll(h,-1,1)-np.roll(h,1,1))/2; gy=(np.roll(h,-1,0)-np.roll(h,1,0))/2
w=np.clip(d/4+.5,0,1)[...,None]; f=nm*np.array([1,1,1]); flat=ndi.gaussian_filter(nm,(60,10,0),mode='wrap'); f=f*(1-w)+flat*w
f=f/np.maximum(f[...,2:],.15); f[...,0]-=gx; f[...,1]+=gy; f[...,2]=1; f/=np.linalg.norm(f,axis=-1,keepdims=True)
save('out/Fir_Trunk_Albedo.png',np.dstack([rgb,A])); save('out/Fir_Trunk_Normal.png',f*.5+.5)
print('wood share before',(a[...,3]>.5).mean(),'after',(A>.5).mean(),'bark paint',bark*255)
v=np.concatenate([np.repeat(A[...,None],3,2),f*.5+.5],1)[::2,::2]; v=np.concatenate([v[:512],v[512:]],1); save('v.png',v); Image.fromarray((np.concatenate([srgb(q*2.2*hexl('e8cfae')),n],1).clip(0,1)*255).astype(np.uint8)).resize((1200,600)).save('v2.png')
