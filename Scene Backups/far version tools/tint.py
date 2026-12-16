import numpy as np;from PIL import Image;import sys
L=lambda f:np.asarray(Image.open(f).convert('RGB'),float)/255
lin=lambda x:np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
o=[]
for n in sys.argv[2].split(','):
    i=1 if n[:3]=='Fan' else 2;R=[]
    for a in range(6):
        P=f'{sys.argv[1]}/{n}_{i}_{a}_';m=[]
        for k in'r1':
            b,w=L(P+k+'b.png'),L(P+k+'w.png');al=1-(w-b).mean(-1);m.append(lin(b[al>.95]).mean(0))
        R.append(m[0]/m[1])
    t=np.clip(np.mean(R,0),.7,1.4);o.append(n+' '+' '.join('%.3f'%x for x in t));print(o[-1],'spread',np.ptp(R,axis=0).round(2))
open('tint.txt','w').write('\n'.join(o))
