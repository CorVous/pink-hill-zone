import sys,json,numpy as np,os;from umcp import *;from PIL import Image
tag=sys.argv[1];only=sys.argv[2] if len(sys.argv)>2 else '';pin();src=open('oth.cs').read().replace('@TAG@',tag).replace('@ONLY@',only);rows=[];i=0;N=1
while i<N:
    r=call('execute_code',dict(action='execute',code=src.replace('@FROM@',str(i)).replace('@TO@',str(i+25))));r=r if isinstance(r,str) else json.dumps(r)
    try:r=json.loads(r)['data']['result']
    except Exception:print(r[:1500]);break
    l=r.replace('\r','').split('\n');N=int(l[0][2:]);rows+=[q for q in l[1:] if q];i+=25
I=lambda f:np.asarray(Image.open(f).convert('RGB'),float)/255;res=[]
for q in rows:
    f=q.split('\t')
    for s,z in enumerate(f[3:]):
        z=z.split(',');d=float(z[0]);o=[];px=[];ar=[];co=[]
        for a in range(3):
            m=[];c=[]
            for k in(0,1):
                p=f'oth/{tag}/{f[0]}_{s}_{a}_{k}';b,w=I(p+'b.png'),I(p+'w.png');A=np.clip(1-(w-b).mean(-1),0,1);m.append(A);c.append((b*1).sum((0,1))/max(A.sum(),1))
            U=np.maximum(*m).sum();fov=float(z[1+a]);sc=(fov*20/256)**2   # about 20 pixels a degree in a headset
            o.append(np.minimum(*m).sum()/max(U,1e-6));px.append(np.abs(m[0]-m[1]).sum()*sc);ar.append(m[1].sum()/max(m[0].sum(),1e-6));co.append((c[1]-c[0])*255)
        res.append((np.mean(px),np.mean(o),np.mean(ar),np.mean(co,0).round().astype(int).tolist(),d,f[0],s,f[1]))
res.sort(key=lambda r:-r[0]);json.dump(res,open(f'oth/{tag}.json','w'));print(N,'groups',len(res),'switches; overlap <.8:',sum(r[1]<.8 for r in res))
for r in res[:70]:print('%7.0f px  over %.2f area x%.2f col %s at %.0f m  #%s L%d>%d %s'%(r[0],r[1],r[2],r[3],r[4],r[5],r[6],r[6]+1,r[7][-95:]))
