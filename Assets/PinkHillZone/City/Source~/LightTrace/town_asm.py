# lay every group into the atlas and write the half floats for Unity to pick up
import numpy as np,json,sys;sys.path.insert(0,'tl');from pack_all import vol,B
A=json.load(open('tl/atlas.json'));W,H,D=A['W'],A['H'],A['D'];at=np.zeros((D,H,W,4),'f2');pos={tuple(j):q for j,q,s in A['p']};assert pos[(-1,0)]==[0,0,0]
for i in range(len(B)):
    T,_,_=vol(i)
    for k in range(3):
        x,y,z=pos[(i,k)];s=T[k].shape;at[z:z+s[0],y:y+s[1],x:x+s[2]]=T[k]
    T[:,1:-1,1:-1,1:-1].astype('f2').tofile(f'tl/v{i}.f16')
at.tofile('tl/atlas.f16');open('tl/layout.txt','w').write(f'{W} {H} {D}\n'+'\n'.join(' '.join(map(str,b['o']+b['n']+sum([pos[(i,k)] for k in range(3)],[]))) for i,b in enumerate(B)));print(W,H,D,at.nbytes)
