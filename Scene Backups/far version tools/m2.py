import sys,numpy as np,glob;from umcp import *;from PIL import Image
tag,names=sys.argv[1],sys.argv[2];pin()
if len(sys.argv)<4:
    r=call('execute_code',dict(action='execute',code=open('m2.cs').read().replace('@TAG@',tag).replace('@NAMES@',names).replace('@BIAS@','1')));open(tag+'.txt','w').write(r.replace('\\n','\n').replace('\\r',''));print(r.replace('\\n','\n').replace('\\r','')[:200])
L=lambda f:np.asarray(Image.open(f).convert('RGB'),float)/255
def one(p):
    b,w=L(p+'b.png'),L(p+'w.png');a=np.clip(1-(w-b).mean(-1),0,1);return a,b
for n in names.split(','):
    tiles=[]
    for i in range(3):
        R=[];row=[]
        for a in range(6):
            P=f'{tag}/{n}_{i}_{a}_'
            try:r=one(P+'r');B=one(P+'1');A=one(P+'0') if i else r
            except FileNotFoundError:break
            if B[0].max()<.5 or r[0].max()<.5:print(n,i,a,"EMPTY");continue
            yy,xx=np.mgrid[0:768,0:768];H=np.ptp(np.where((r[0]>.5).any(1))[0]) or 1
            # 8 px boxes = what the eye reads at the switch distance, not single threads
            bx=lambda M:M.reshape(192,4,192,4).mean((1,3))
            iou=lambda A,B:np.minimum(bx(A),bx(B)).sum()/np.maximum(bx(A),bx(B)).sum();cx=lambda M:np.array([(xx*M).sum(),(yy*M).sum()])/M.sum()
            top=lambda M:np.where((M>.5).sum(1)>2)[0][[0,-1]];m=lambda q:(q[1].sum((0,1))/q[0].sum())*255
            d=lambda A,B:(iou(A[0],B[0]),*np.abs((cx(B[0])-cx(A[0]))/H*100),*((top(B[0])-top(A[0]))/H*100),B[0].sum()/A[0].sum(),*(m(B)-m(A)))
            R.append((*d(A,B),*d(r,B)))
            if a==2:row=[A[1],B[1],np.dstack([r[0],B[0],B[0]])]
        if R:
            R=np.array(R);f=lambda R:f'overlap {R[:,0].mean():.2f} (min {R[:,0].min():.2f}) shift {R[:,1].max():.1f}/{R[:,2].max():.1f}% top {-R[:,3].mean():+.1f}% foot {-R[:,4].mean():+.1f}% area x{R[:,5].mean():.2f} col {R[:,6:9].mean(0).round().astype(int)}'
            print(f'{n:12s} {i}->{i+1} {f(R[:,:9])} || to LOD0 {f(R[:,9:])}');tiles.append(np.hstack(row))
    tiles=[t for t in tiles]
    if tiles:Image.fromarray(np.uint8(np.hstack(tiles)*255)).resize((256*3*len(tiles),256)).save(f'{tag}_{n}.png')
fs=[f'{tag}_{n}.png' for n in names.split(',')]
import os;fs=[f for f in fs if os.path.exists(f)];s=Image.new('RGB',(2304,256*len(fs)))
for j,f in enumerate(fs):s.paste(Image.open(f),(0,j*256))
s.save(f'{tag}.jpg',quality=90)
