# Woven and thatched surfaces for the island's buildings, from CC0 scans. Grey (0.5 neutral) so a vertex colour can stain them; A = height.
import numpy as np,glob
from scipy import ndimage as nd
from PIL import Image
N=1024;O='D:/Unity Projects/Pink Hill Zone/Assets/PinkHillZone/Buildings/Textures/'
import os;os.makedirs(O,exist_ok=True)
S=[('ThatchedRoof001A',1.5,1.5,60),('Wicker010A',1.1,1.2,200),('Wicker004',.8,1.2,200),('Wicker013',1.2,1.4,200),('hessian_380',1.,1.3,200),('knitted_fleece',1.,1.2,200),('bark_willow',1.15,1.3,170),('tatami_mat',1.2,1.2,200)]
sh=Image.new('RGB',(2048,1024))
for k,(n,g,ns,bl) in enumerate(S):
    f=glob.glob(f'src/{n}__*');o=lambda *w:next((q for q in f if any(x in q.lower() for x in w)),None);im=lambda p:np.asarray(Image.open(p).convert('RGB').resize((N,N),3)).astype(float)/255
    c=im(o('_color','_diff'));l=c@[.3,.59,.11]
    if n=='Wicker004': l=nd.gaussian_filter(l,1);l=.6+.4*l/l.mean()                                  # the two-tone check would fight the stain
    l=l/nd.gaussian_filter(l,bl,mode='wrap');l=np.clip(l/l.mean(),.04,3)**g;v=np.clip(l/l.mean()*.5,0,1);nm=(im(o('_normalgl','_nor_gl'))*255/127.5-1)*[ns,ns,1];nm/=np.linalg.norm(nm,axis=2)[...,None]
    d=o('_displacement');h=im(d)[...,0] if d else nd.gaussian_filter(l,1.5,mode='wrap');h=np.clip((h-np.percentile(h,1))/(np.percentile(h,99)-np.percentile(h,1)),0,1)
    a=Image.fromarray((np.dstack([v,v,v,h])*255).astype('u1'),'RGBA');a.save(O+f'Plant{k}.png');Image.fromarray(((nm*.5+.5)*255).astype('u1')).save(O+f'Plant{k}_N.png');a.save(f'weave/Plant{k}.png');Image.open(O+f'Plant{k}_N.png').save(f'weave/Plant{k}_N.png');sh.paste(a.convert('RGB').resize((512,512)),(k%4*512,k//4*512))
sh.resize((1200,600)).save('plants.png')
