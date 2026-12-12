import sys; sys.path.insert(0,'tools'); from lib import *
N=1024
def bark(out,diff,nor,rough,cols,keep,con,flat=.0,rot=False):
    c=load(diff,N); n=load(nor,N); r=load(rough,N)
    r=r[...,1] if 'arm' in rough else r[...,0]
    if flat:  # remove big soft blotches so tiling doesn't read
        L=c.mean(-1,keepdims=True); c=np.clip(c*(L.mean()/ndi.gaussian_filter(L,(N/14,N/14,0),mode='wrap'))**flat,0,1)
    q=recolor(c,*cols,keep=keep,contrast=con); L=(q@LW).mean()
    # shader multiplies macro tint * detail * 4 (linear .25 = neutral grey)
    q=q/ q.reshape(-1,3).mean(0)*.25 if cols[1]=='neutral' else q*(.25/L)
    sm=np.clip(1-r,0,1)
    save(f'out/{out}_Albedo.png',np.dstack([srgb(q),sm])); save(f'out/{out}_Normal.png',n); print(out,q.reshape(-1,3).mean(0),'clip',(q>1).mean(), 'smooth',sm.mean())

P=S+'palm_bark/palm_bark_'; bark('Bark_Palm',P+'diff_2k.jpg',P+'nor_gl_2k.jpg',P+'arm_2k.jpg',('4a3448','a89ca4','f4e4e0'),.15,.95,1.)
P=S+'knitted_fleece/knitted_fleece_'; bark('Yarn_Knit',P+'diff_2k.jpg',P+'nor_gl_2k.jpg',P+'arm_2k.jpg',('6c6470','b4b0b4','f0ece8'),.2,1.2,.5)
P=S+'hessian_380/hessian_380_'; bark('Yarn_Jute',P+'diff_2k.jpg',P+'nor_gl_2k.jpg',P+'arm_2k.jpg',('5c5464','acA8ac','f4f0e8'),.2,1.1,.5)
for n in('Parasol','LaceParasol','NetCanopy','Bristlecone','SkeinParasol','YarnColumn','KnotTree','LoomBanyan'):
    d=lin(load(f'bl/bake/{n}_DIFFUSE.png')); a=load(f'bl/bake/{n}_AO.png')[...,:1]; g=ndi.gaussian_filter(a,(1,1,0)); k=np.clip(g,.12 if n in('KnotTree','YarnColumn') else 0,1)
    if n=='KnotTree': d=np.where(d.max(-1,keepdims=True)<.06,d*1.5+[.012,.008,.018],d*1.1)
    o=d*(.25+.75*k**1.1); m=d.max(-1)>0; o=np.where(m[...,None],o,0); o=dilate(o,m*1.,.5); save(f'out/{n}_Trunk_Albedo.png',np.dstack([srgb(o),np.zeros(o.shape[:2])])); Image.open(f'bl/bake/{n}_NORMAL.png').convert('RGB').save(f'out/{n}_Trunk_Normal.png'); print(n,(srgb(o[m].mean(0))*255).astype(int))
