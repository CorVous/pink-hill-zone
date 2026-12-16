# ids 201.. : one per shed. ground patches, put.txt, names.txt
import sys,os,json,math;os.chdir('../ln');sys.path.insert(0,'.')
exec(open('route.py').read().split('# trails already worn')[0])
R=json.load(open('routes.json'));N={int(l.split('|')[0]):l.strip().split('|') for l in open('../th/names.txt',encoding='utf8') if '|' in l};P=[];Q=[]
G=np.where(np.isnan(g),-99,g)
for s in R['sheds']:
    i=200+s['n'];dx,dz=s['dx']-s['x'],s['dz']-s['z'];a=math.atan2(-dx,-dz);f=math.atan2(dz,dx);P.append(f"{i} {s['x']} {s['z']} {f}");Q.append(f"{i}|{N[s['n']][1]}|{N[s['n']][2]}|{s['w']:.2f}|{s['d']:.2f}")
    v,u=np.mgrid[0:61,0:61]*.5-15;x=s['x']+u*math.cos(a)+v*math.sin(a);z=s['z']-u*math.sin(a)+v*math.cos(a);fx,fz=x*2-i0,z*2-j0;o=np.full(x.shape,-99.);I,J=np.floor(fx).astype(int),np.floor(fz).astype(int);m=(I>=0)&(J>=0)&(I<W-1)&(J<Hh-1);I,J=np.where(m,I,0),np.where(m,J,0);p,q=fx-I,fz-J;c=[G[I,J],G[I+1,J],G[I,J+1],G[I+1,J+1]];m&=np.min(c,0)>-90
    o[m]=(c[0]*(1-p)*(1-q)+c[1]*p*(1-q)+c[2]*(1-p)*q+c[3]*p*q)[m];o.astype('<f4').tofile(f'../sd/g/{i}.bin')
open('../sd/put.txt','w').write('\n'.join(P));open('../sd/names.txt','w',encoding='utf8').write('\n'.join(Q));print(len(P))
