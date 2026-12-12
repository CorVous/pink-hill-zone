import numpy as np
from PIL import Image
from scipy import ndimage as nd
D='tex/src/hessian_230/hessian_230_'
L=lambda n:np.asarray(Image.open(D+n+'_2k.jpg').convert('RGB').resize((1024,1024),Image.LANCZOS)).astype(float)/255
d,a,n=L('diff'),L('arm'),L('nor_gl')*2-1; lin=d**2.2; lum=lin@[.21,.72,.07]
lo=nd.gaussian_filter(lum,60,mode='wrap'); r=lum/lo                       # even out large blotches so it tiles
hue=lin/lum[...,None]; hue=hue*.5+.5*hue.mean((0,1))
thread=np.clip((lum/np.percentile(lum,60)-.35)/.75,0,1); thread=nd.gaussian_filter(thread,.8,mode='wrap')
sun=np.array([-(-.486),-.53*0+.53,-.695])                                # towards the sun: x, up, z
s=np.clip(n[...,0]*sun[0]+n[...,1]*sun[2]+n[...,2]*sun[1],0,1)/sun[1]; shade=np.clip(.45+.55*s,.4,1.5)*(.55+.45*a[...,0])
base=np.array([.60,.385,.33])                                           # jute, gone rosy with rubbed-off dye
col=base*(.35+.65*hue/hue.mean((0,1)))*np.clip(r,.1,1.7)[...,None]*shade[...,None]; gap=np.array([.10,.035,.045]); col=gap+(col-gap)*(.15+.85*thread[...,None])
out=np.dstack([np.clip(col,0,1)**(1/2.2),thread]); Image.fromarray((out*255).round().astype('u1'),'RGBA').save('/d/Unity Projects/Pink Hill Zone/Assets/PinkHillZone/Rug/Rug_Backing.png'.replace('/d/','D:/')); print(col.mean((0,1)))
Image.fromarray((out[:500,:500,:3]*255).astype('u1')).save('v.png')
