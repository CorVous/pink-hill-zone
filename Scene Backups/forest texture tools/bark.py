import sys; sys.path.insert(0,'tools'); from lib import *
N=1024
def bark(out,diff,nor,rough,cols,keep,con,flat=.0,rot=False):
    c=load(diff,N); n=load(nor,N); r=load(rough,N)
    r=r[...,1] if 'arm' in rough else r[...,0]
    if flat:  # remove big soft blotches so tiling doesn't read
        L=c.mean(-1,keepdims=True); c=np.clip(c*(L.mean()/ndi.gaussian_filter(L,(N/6,N/6,0),mode='wrap'))**flat,0,1)
    q=recolor(c,*cols,keep=keep,contrast=con); L=(q@LW).mean()
    # shader multiplies macro tint * detail * 4 (linear .25 = neutral grey)
    q=q/ q.reshape(-1,3).mean(0)*.25 if cols[1]=='neutral' else q*(.25/L)
    sm=np.clip(1-r,0,1)
    save(f'out/{out}_Albedo.png',np.dstack([srgb(q),sm])); save(f'out/{out}_Normal.png',n); print(out,q.reshape(-1,3).mean(0),'clip',(q>1).mean(), 'smooth',sm.mean())
P=S+'metasequoia_bark/metasequoia_bark_'; bark('Bark_FirFibre',P+'diff_2k.jpg',P+'nor_gl_2k.jpg',P+'arm_2k.jpg',('2a1430','8a7078','f0c8c8'),.3,1.0,.6)
P=S+'japanese_camphor_bark/japanese_camphor_bark_'; bark('Bark_IvoryWood',P+'diff_2k.jpg',P+'nor_gl_2k.jpg',P+'arm_2k.jpg',('5a4058','b0a8a0','f4ece0'),.35,1.0,.8)
P=S+'Bark009/Bark009_2K-JPG_'; bark('Bark_GumPeel',P+'Color.jpg',P+'NormalGL.jpg',P+'Roughness.jpg',('5c4a66','aca8a8','e8dcd0'),.8,1.0,.3)
P=S+'Bark002/Bark002_2K-JPG_'; bark('Bark_Coral',P+'Color.jpg',P+'NormalGL.jpg',P+'Roughness.jpg',('4c2450','a89aa4','f2d8e4'),.4,1.0,.6)
