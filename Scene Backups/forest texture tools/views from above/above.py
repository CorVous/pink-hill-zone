import sys,json,os; sys.path.insert(0,'imp'); from lib import *; from fit import envelope
T='D:/Unity Projects/Pink Hill Zone/Assets/PinkHillZone/Forest/Game/Textures/'
N=["Fir","Gum1","Gum2","Fan1","Fan2","Parasol","LaceParasol","LoomBanyan","Bristlecone","NetCanopy","SkeinParasol","KnotTree","YarnColumn"]; OUT={}; sheet=Image.new('RGB',(7*300,2*300),(90,90,90))
for q,n in enumerate(N):
    f=[float(x) for x in open(f'imp/{n}.txt').read().split()]; R,hc=f[:2]; rng=[f[2:4],f[4:6],f[6:8]]
    cw,ch=256,512 if n=='Fir' else 256; AC=np.zeros((ch*4,cw*4,4),np.float32); AN=np.zeros((ch*4,cw*4,3),np.float32); ext=[[],[],[]]; rmax=0
    for v in range(16):
        c=np.asarray(Image.open(f'imp/{n}_{v}_c.png')).astype(np.float32)[...,:3]/255; raw=np.asarray(Image.open(f'imp/{n}_{v}_n.png')).astype(np.float32)[...,:3]/255
        m=(raw.sum(-1)>.3).astype(np.float32); Nn=raw*2-1; k=c.shape[0]//ch; g=lambda x:x.reshape(ch,k,cw,k,-1).mean((1,3))
        a=g(m[...,None])[...,0]; A=np.maximum(a,1e-4)[...,None]; l=g(lin(c)*m[...,None])/A; nn=g(Nn*m[...,None]); nn/=np.maximum(np.linalg.norm(nn,axis=-1,keepdims=True),1e-4)
        r=ch*(3-v//4); s=cw*(v%4); AC[r:r+ch,s:s+cw,:3]=srgb(dilate(l,a,.2)); AC[r:r+ch,s:s+cw,3]=1-(1-a)**(1.5 if n in('LaceParasol','NetCanopy','LoomBanyan') else 1.25); AN[r:r+ch,s:s+cw]=dilate(nn,a,.2)*.5+.5
        ring=0 if v<8 else 1 if v<15 else 2; b=(a>.12)[::-1]; e=np.full((2,ch),np.nan)
        for y in np.nonzero(b.any(1))[0]: x=np.nonzero(b[y])[0]; e[0,y]=-(x[0]/cw-.5)*2*R; e[1,y]=((x[-1]+1)/cw-.5)*2*R
        ext[ring].append(e)
        if ring==2: yy,xx=np.nonzero(b); rmax=np.hypot((xx+.5)/cw-.5,(yy+.5)/ch-.5).max()*2*R+2*R/cw
    X=[]; spans=[]
    for ring in (0,1):
        e=np.nanmax(np.where(np.isnan(ext[ring]),-99,np.array(ext[ring])),0); e[e<-90]=np.nan; y0,y1=rng[ring]; pos=(np.arange(ch)+.5)/ch*(y1-y0)+y0
        ok=np.nonzero(np.isfinite(e).any(0))[0]; lo=y0+ok[0]/ch*(y1-y0); hi=y0+(ok[-1]+1)/ch*(y1-y0); spans.append((lo,hi)); pad=2*R/cw*1.5
        K=np.linspace(lo,hi,9); w=[envelope(np.minimum(e[i],R*.985-pad),K,pos,pad,R*.995) for i in(0,1)]; assert not np.isnan(w).any(),(n,ring); X.append([(-w[0]).round(4).tolist(),w[1].round(4).tolist()])
    yy=np.linspace(-rmax,rmax,9); c=np.sqrt(np.maximum(rmax**2-yy**2,0)); c=np.maximum(c,rmax*.42*(np.abs(yy)>rmax*.99)); c=np.minimum(c*1.04,R); X.append([(-c).round(4).tolist(),c.round(4).tolist()]); spans.append((-rmax,rmax))
    OUT[n]=dict(R=R,hc=hc,rng=rng,spans=spans,x=X); save(T+f'{n}_Above.png',AC); save(T+f'{n}_Above_Normal.png',AN)
    im=Image.fromarray((AC[...,:3]*AC[...,3:]*255+80*(1-AC[...,3:])).clip(0,255).astype(np.uint8)).resize((298,298)); sheet.paste(im,(q%7*300,q//7*300)); print(n,'ok rmax %.2f R %.2f'%(rmax,R))
json.dump(OUT,open('imp/above.json','w')); sheet.save('imp/above_sheet.png')
