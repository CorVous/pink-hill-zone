# hole finder: first surface seen along many rays from every place a visitor's eyes can be
from S import *
import sys
GAP=.06
RN=int(os.environ.get('RN','3000'))
meta={}
for li in open('meta.tsv',encoding='utf8'):
    f=li.rstrip('\n').split('\t');meta[(int(f[0]),int(f[1]))]=f
r_,s_=al['r'],al['s'];key=r_.astype(np.int64)*64+s_;uk,inv=np.unique(key,return_inverse=True)
ONE={'PinkHillZone/WovenCord','PinkHillZone/RugGround','PinkHillZone/LanternCloth','PinkHillZone/ForestBark','PinkHillZone/IslandRock','Standard'}   # shaders that cull back faces
one=np.array([meta[(int(k//64),int(k%64))][4] in ONE for k in uk])[inv]
v=al['v'].reshape(-1,3,3).astype(np.float64)
sp=np.concatenate([np.loadtxt('sin2.txt',ndmin=2,usecols=(0,1,2)),np.loadtxt('sout.txt',ndmin=2,usecols=(0,1,2))])
sp=np.concatenate([sp+[0,h,0] for h in (.45,1.,1.6)])
i=np.arange(RN)+.5;ph=np.arccos(1-2*i/RN);th=np.pi*(1+5**.5)*i;dirs=np.stack([np.cos(th)*np.sin(ph),np.cos(ph),np.sin(th)*np.sin(ph)],1)
gm=np.array([meta[(int(k//64),int(k%64))][3]=='RugGround' for k in uk])[inv]
def cworld():
    "same world, but the rays pass through the undrawn side of one-sided materials"
    with open('tc.bin','wb') as f: np.int32(len(al)).tofile(f);al['v'].tofile(f);one.astype(np.int32).tofile(f)
    os.environ['CULL']='1';rays(sp[:1],np.array([[0,1.,0]]),1.,np.full(1,-7),'tc.bin');os.environ['CULL']='0'
if __name__=='__main__':
    T=time.time();world('ta.bin');cworld()
    with open('tg.bin','wb') as f: np.int32(int(gm.sum())).tofile(f);al['v'][gm].tofile(f);np.full(int(gm.sum()),-1,np.int32).tofile(f)
    t0,_=rays(sp,np.tile([0,1.,0],(len(sp),1)),200.,np.full(len(sp),-7),'tg.bin');under=t0>=0;print('spots under the ground',under.sum())
    CH=1000;H=[];TT=[]
    for a in range(0,len(sp),CH):
        q_=sp[a:a+CH];O=np.repeat(q_,RN,0);R=np.tile(dirs,(len(q_),1));m7=np.full(len(O),-7)
        t,h=rays(O,R,25.,m7);t2,h2=rays(O,R,60.,m7,'tc.bin');t2=np.where(h2<0,99,t2)
        bk=(h>=0)&(t2-t>GAP)&~np.repeat(under[a:a+CH],RN);k=np.nonzero(bk)[0]
        frac=bk.reshape(-1,RN).mean(1);H.append(np.stack([a+k//RN,k%RN,h[k],h2[k]],1));TT.append(np.stack([t[k],frac[k//RN],t2[k]-t[k]],1))
    H=np.concatenate(H);TT=np.concatenate(TT);np.savez(os.environ.get('OUT','hr.npz'),H=H,T=TT);print('sec %.0f'%(time.time()-T))
    fs=np.zeros(len(sp));fs[H[:,0]]=TT[:,1];print('spots',len(sp),'inside something',(fs>.2).sum(),'seeing >0.2%',(fs>.002).sum(),'mean back share (sane spots) %.5f'%fs[fs<.2].mean())
