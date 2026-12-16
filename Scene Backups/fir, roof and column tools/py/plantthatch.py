# thatch surfaces made only from the island's own plant textures: each piece is a cut plant, stem up the slope, tip down it
import numpy as np
from PIL import Image
from scipy import ndimage as nd
T='D:/VRChat Worlds/PinkHillZone/Assets/PinkHillZone/Forest/Game/Textures/'
N=1024
lin=lambda x:np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
srgb=lambda x:(lambda x:np.where(x<=.0031308,x*12.92,1.055*x**(1/2.4)-.055))(np.clip(x,0,1))
def img(n):return Image.open(T+n+'.png').convert('RGBA')
def trim(im):
    return im.crop(im.getchannel('A').point(lambda v:255 if v>90 else 0).getbbox())
def cell(im,c,r,n=4):
    w,h=im.size[0]//n,im.size[1]//n;return trim(im.crop((c*w,r*h,(c+1)*w,(r+1)*h)))
F=Image.FLIP_TOP_BOTTOM;R=Image.ROTATE_270
mu=trim(img('MuhlyTassels'));w,h=mu.size
muhly=[trim(mu.crop((int(w*a),0,int(w*b),h))).transpose(F) for a,b in((.1,.9),(.2,.62),(.38,.8))]
fb=img('Fir_Bough');fir=[trim(fb.crop((0,a,2048,a+1024))).transpose(R) for a in(0,1024)]
gl=img('Grove_Leaves');bc=[cell(gl,1,2).transpose(F)];sk=[cell(gl,1,1).transpose(F)]
gy=img('Grove_Yarn');yarn=[cell(gy,c,r) for c,r in((1,1),(3,0),(1,1),(3,0),(1,0))]
#      name, pieces, count, length px, width px, tilt, linear tint, faded share, (dried colour)
S=[('muhly',muhly,230,(430,600),(150,230),7,(1,1,1),.22,(1.15,1.0,.8)),
   ('fir',fir,190,(330,470),(135,195),11,(.84,1.06,.96),.2,(1.25,.95,.6)),
   ('bristlecone',bc,360,(260,380),(105,160),10,(1,1,1),.18,(1.5,1.1,.65)),
   ('skein',sk,360,(250,370),(105,160),11,(1,1,1),.2,(1.15,.95,.7)),
   ('yarn',yarn,260,(330,480),(120,175),6,(1,1,1),.2,(1.1,1.0,.85))]
CURE=(.16,.1,.1,.06,.28);LIFT=(1.22,1.35,1.75,1.22,1.32)  # cut plants dry a little
def make(k):
    name,P,n,L,W,tilt,tint,fade,dry=S[k];g=np.random.default_rng(40+k)
    C=np.zeros((N,N,3),np.float32);Z=np.full((N,N),-9.,np.float32);base=[]
    side=int(np.ceil(n**.5))
    cells=[(i,j) for i in range(side) for j in range(side)];g.shuffle(cells)
    for i,j in cells:
        im=P[g.integers(len(P))];l=int(g.uniform(*L));w=int(g.uniform(*W));im=im.resize((w,l),Image.LANCZOS)
        if g.random()<.5:im=im.transpose(Image.FLIP_LEFT_RIGHT)
        im=im.rotate(g.uniform(-tilt,tilt),Image.BICUBIC,expand=True);a=np.asarray(im).astype(np.float32)/255;h,w=a.shape[:2]
        m=a[...,3]>.42;c=lin(a[...,:3])*np.array(tint)
        if g.random()<fade:y=(c@np.array([.3,.59,.11]))[...,None];c=(c*.55+y*.45)*np.array(dry)
        y=(c@np.array([.3,.59,.11]))[...,None];c=(c*(1-CURE[k])+y*np.array([1.12,1.0,.8])*CURE[k])*LIFT[k]
        c=c*g.uniform(.82,1.14);t=np.linspace(0,1,h)[:,None]*np.ones((1,w))
        x0=int((i+g.random())*N/side-w/2);y0=int((j+g.random())*N/side-h/2)
        z=t+g.uniform(-.12,.12)+.07*np.clip(a[...,3],0,1)+.05*np.sqrt(np.maximum(0,1-(np.linspace(-1,1,w)**2)))[None]
        yy=(np.arange(h)+y0)%N;xx=(np.arange(w)+x0)%N;ix=np.ix_(yy,xx);old=Z[ix];put=m&(z>old);old[put]=z[put];Z[ix]=old
        cur=C[ix];cur[put]=c[put];C[ix]=cur;base.append(c[m].mean(0))
    hole=Z<-5;bg=np.mean(base,0)*.35;C[hole]=bg;Z[hole]=-.15
    z=np.clip((Z-np.percentile(Z,2))/(np.percentile(Z,98)-np.percentile(Z,2)),0,1)
    over=np.clip((nd.gaussian_filter(z,7,mode='wrap')-z)*1.5,0,.35)
    C=C*((.62+.45*z)-over)[...,None]
    big=nd.gaussian_filter(C@np.array([.3,.59,.11]),90,mode='wrap');C*=(big.mean()/big)[...,None]**.7
    h=nd.gaussian_filter(z*.5+.5*np.clip((C@np.array([.3,.59,.11]))/max(C.mean(),1e-3)*.5,0,1),.8,mode='wrap')
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*3.4;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*3.4
    n_=np.dstack([-dx,dy,np.ones_like(h)]);n_/=np.linalg.norm(n_,axis=2)[...,None]
    Image.fromarray((np.dstack([srgb(C),h.clip(0,1)])*255+.5).astype('u1'),'RGBA').save(f'plant/{name}.png')
    Image.fromarray(((n_*.5+.5)*255+.5).astype('u1')).save(f'plant/{name}_N.png')
    print(name,'holes %.2f%%'%(hole.mean()*100),'mean srgb',srgb(C.mean((0,1))).round(3))
for k in range(5):make(k)
o=Image.new('RGB',(3*520,2*520),'white')
for k,s in enumerate(S):
    im=Image.open(f'plant/{s[0]}.png').convert('RGB');t=Image.new('RGB',(2048,2048))
    for i in range(4):t.paste(im,(i%2*1024,i//2*1024))
    o.paste(t.resize((512,512)),(k%3*520,k//3*520))
o.save('crit/plantthatch.png')
