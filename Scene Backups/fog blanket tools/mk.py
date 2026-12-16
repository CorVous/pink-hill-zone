import numpy as np,math,json,base64,re
R='D:/VRChat Worlds/PinkHillZone/Assets/PinkHillZone/Fog/Blanket/FogBlanket.cginc'
g=np.load('g2048.npy');g=np.where(np.isnan(g),-60,g);N=384;S=1200/2048
T=[(l.split()[0].split('/')[1],*map(float,l.split()[1:])) for l in open('../ln/trees.txt')]
H=[l.split() for l in open('../ln/houses.txt')];H=[(int(h[0]),*map(float,h[1:5])) for h in H]
Ls=np.array([-314,205,134.]);b64=lambda a:base64.b64encode(a.tobytes()).decode()
def at(x,z):
    u=(x+600)/S-.5;v=(z+600)/S-.5;i=np.floor(u).astype(int);j=np.floor(v).astype(int);f=u-i;h=v-j;return (g[j,i]*(1-f)+g[j,i+1]*f)*(1-h)+(g[j+1,i]*(1-f)+g[j+1,i+1]*f)*h
def shape(k,s):
    big={'Fir':(13,2.6,2.5),'Gum1':(12,3.4,5),'Gum2':(12,3.4,5),'Fan1':(8,3,5),'Fan2':(8,3,5)}.get(k.replace('_(young)',''),(11,3.6,5.5));q=.55 if 'young' in k else 1.;r=np.random.default_rng(int(s*1e6)%99991).uniform(.8,1.2);return big[0]*q*r,big[1]*q*r,big[2]*q*r
out={}
for name,(cx,cz) in dict(clearing=(-44,276),square=(118,-207)).items():
    i0=int(round((cx+600)/S-N/2));j0=int(round((cz+600)/S-N/2));P=g[j0:j0+N,i0:i0+N];x=(np.arange(N)+i0+.5)*S-600;z=(np.arange(N)+j0+.5)*S-600;X,Z=np.meshgrid(x,z)
    tr=[];lit=np.ones((N,N));allow=np.ones((N,N));Y=P+.4
    for k,tx,tz,s in T:
        if not(x[0]-60<tx<x[-1]+60 and z[0]-60<tz<z[-1]+60):continue
        h,r,c=shape(k,s+abs(tx));y=float(at(np.array([tx]),np.array([tz]))[0])
        if x[0]<tx<x[-1] and z[0]<tz<z[-1]:tr.append([round(tx,2),round(y,2),round(tz,2),round(h,1),round(r,2),round(c,1),int(k.startswith('Fir'))])
        # shade: how close the line from here to the lantern goes to the trunk and the crown
        dx,dz=Ls[0]-X,Ls[2]-Z;D=np.hypot(dx,dz);ux,uz=dx/D,dz/D;a=(tx-X)*ux+(tz-Z)*uz;m=(a>0)&(a<90)
        si=abs((tx-X)*uz-(tz-Z)*ux);yy=Y+(Ls[1]-Y)*a/D-y
        tk=np.clip((.28-si)/.12+.5,0,1)*(yy<c+1)*(yy>-.5);wd=r*np.sqrt(np.clip(1-((yy-(c+h)/2)/((h-c)/2+.01))**2,0,1));cr=np.clip((wd-si)/.8+.3,0,1)*(wd>0)*.8
        lit=np.where(m,lit*(1-np.maximum(tk,cr)),lit)
    hs=[]
    for n,hx,hy,hz,ya in H:
        if x[0]<hx<x[-1] and z[0]<hz<z[-1]:
            hs.append([hx,round(hy,2),hz,4.2]);d=np.hypot(X-hx,Z-hz);allow*=np.clip((d-4.4)/1.2,0,1)
            dx,dz=Ls[0]-X,Ls[2]-Z;D=np.hypot(dx,dz);a=((hx-X)*dx+(hz-Z)*dz)/D;si=abs((hx-X)*dz-(hz-Z)*dx)/D;yy=Y+(Ls[1]-Y)*a/D-hy;lit*=1-(a>0)*(a<60)*np.clip((4.2-si)/.8+.5,0,1)*np.clip((6-yy)/1.5+.5,0,1)
    ns=np.load('noise.npy')[...,0].astype(float)/255;u=X/45*64%64;v=Z/45*64%64;i=u.astype(int);j=v.astype(int);fu=u-i;fv=v-j;nn=lambda a,b:ns[b%64,20,a%64];big=(nn(i,j)*(1-fu)+nn(i+1,j)*fu)*(1-fv)+(nn(i,j+1)*(1-fu)+nn(i+1,j+1)*fu)*fv;allow*=np.clip(1-big,.15,1)
    out[name]=dict(x0=float(x[0]-S/2),z0=float(z[0]-S/2),size=N*S,h=b64(np.round(P*100).astype('<i2')),m=b64(np.stack([allow,lit],-1).__mul__(255).astype(np.uint8)),trees=tr,houses=hs,eye=[cx,round(float(at(np.array([cx]),np.array([cz]))[0])+1.62,2),cz]);print(name,len(tr),'trees',len(hs),'houses','lit share',lit.mean().round(2))
far=g[4::8,4::8]
core=open(R).read();core=core[core.index('#define BLANKET_STEPS'):core.index('#endif')]
for a,b in(('float3','vec3'),('float2','vec2'),('float4','vec4'),('lerp(','mix('),('saturate(','sat(')):core=core.replace(a,b)
core=re.sub(r'(?<![\w.])(out|in)\s+float',r'\1 float',core)
uni=re.findall(r'^(?:static )?float(2?) (_\w+);',open(R).read(),re.M)
html=open('page.html',encoding='utf8').read().replace('/*CORE*/',''.join(f'uniform {"vec2" if a else "float"} {n};\n' for a,n in uni)+'float sat(float v){return clamp(v,0.,1.);}\n#define SAMPLERS\n'+core).replace('/*DATA*/','const RUG="'+base64.b64encode(open('rugmap.jpg','rb').read()).decode()+'",SWIRL="'+base64.b64encode(open('swirls.jpg','rb').read()).decode()+'";const D='+json.dumps(out,separators=(',',':'))+f';const FAR="{b64(np.round(far*100).astype("<i2"))}";const NOISE="{b64(np.load("noise.npy")[...,0])}";')
open('../page11/index.html','w',encoding='utf8').write(html);print(len(html)//1024,'KB')
