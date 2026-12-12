# Tiling cord surfaces drawn from maths: 0 twisted rope, 1 coiled thread, 2 crochet chain, 3 basket weave. RGB = fibre colour (grey, .5 neutral), A = height
import numpy as np
from scipy import ndimage as nd
from PIL import Image
N=1024;v,u=np.mgrid[0:N,0:N]/N;rng=np.random.default_rng(4)
def wn(sx,sy,seed):
    a=nd.gaussian_filter(np.random.default_rng(seed).standard_normal((N,N)),(sy,sx),mode='wrap');return a/a.std()
def strand(x):                       # round profile across one strand, x in 0..1
    return np.sqrt(np.clip(1-(2*(x%1)-1)**2,0,1))
def warp(h,amt,seed):                # nothing handmade is even
    dx,dy=wn(38,38,seed)*amt,wn(38,38,seed+1)*amt;return nd.map_coordinates(h,[(v*N+dy)%N,(u*N+dx)%N],order=1,mode='wrap')
FN=nd.gaussian_filter(rng.standard_normal((N,N)),(26,1.1),mode='wrap');FN/=FN.std();FN2=nd.gaussian_filter(rng.standard_normal((N,N)),(60,3.2),mode='wrap');FN2/=FN2.std()
def ply(across,along,n,seed):        # hair-fine fibres and a few plies that twist round the strand
    tw=across*n+along;p_=strand(tw)                       # plies
    x_=(across*300+along*90+seed*37)%N;y_=(along*420+seed*91)%N
    f=nd.map_coordinates(FN,[y_,x_],order=1,mode='wrap')*.16+nd.map_coordinates(FN2,[y_,x_],order=1,mode='wrap')*.12
    return np.clip(.28+.5*p_+f,0,1.2)
L=[]
p=u*3+v*3;h=strand(p);f=ply(p%1,(v-u)*6,4,10);L.append((h*.8+f*.22*h,.55+.45*f,p))                         # rope
p=v*12+.0*u;h=strand(p+.04*np.sin(2*np.pi*u*2));f=ply(p%1,u*8,2,20);L.append((h*.72+f*.22*h,.6+.4*f,p))         # coil
def chain():
    H=np.zeros((N,N));F=np.zeros((N,N));ID=np.zeros((N,N));cols,rows=3,5                                     # V stitches, columns of crochet
    for c in range(cols):
        for sgn in(-1,1):
            for r in range(-1,rows+1):
                cx=(c+.5+sgn*.23)/cols;cy=(r+.5)/rows;dx=(u-cx+.5)%1-.5;dy=v-cy
                a=sgn*.46;X=dx*cols*1.0;Y=dy*rows*1.0;xr=X*np.cos(a)+Y*np.sin(a)*.62;yr=-X*np.sin(a)+Y*np.cos(a)
                q=1-(xr/.27)**2-(yr/.86)**2;hh=np.sqrt(np.clip(q,0,1))*(.8+.2*np.clip(.5+yr,0,1));ff=ply(xr*1.9,yr*2.2,3,30+c*7+r);m=hh>H;H=np.where(m,hh,H);F=np.where(m,ff,F);ID=np.where(m,c*13+r*3+sgn,ID)
    return H*.8+F*.14*H,.6+.4*F,ID
L.append(chain())
def basket():
    n=6;x,y=u*n,v*n*2;ix,iy=np.floor(x),np.floor(y);over=((ix+iy)%2==0);fx,fy=x%1,y%1
    a=strand(fy)**.7*(.55+.45*np.sin(np.pi*fx));b=strand(fx)**.7*(.45+.4*np.sin(np.pi*fy));H=np.where(over,a,b*.85);F=np.where(over,ply(fy,u*12,3,50),ply(fx,v*12,3,51));return H*.8+F*.14*H,.6+.4*F,np.where(over,iy*7+ix,ix*11+iy+3)
L.append(basket())
for k,(h,f,i) in enumerate(L):
    h=warp(h,1.3,60+k*3);f=warp(f,1.3,60+k*3);fuzz=wn(.8,.8,80+k)*.008;h=np.clip(h+fuzz,0,1.05)
    ao=np.clip(.30+.85*h/np.percentile(h,97)-.35*(nd.gaussian_filter(h,9,mode='wrap')-h).clip(0),0,1);idn=np.modf(np.sin(np.floor(i)*12.9898)*43758.5)[0];idn=nd.gaussian_filter(idn-idn.mean(),1.2,mode='wrap')
    c=ao**1.15*(.5+.5*f)*(1+.06*idn)*(1+.015*wn(30,30,99+k));c=c/c.mean()*.5
    rgb=np.stack([c*(1+.006*wn(40,40,120+k)),c,c*(1-.006*wn(40,40,120+k))],2);s=9.
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))*s*.9;gy=(np.roll(h,-1,0)-np.roll(h,1,0))*s*.9;nn=np.stack([-gx,-gy,np.ones_like(gx)],2);nn/=np.linalg.norm(nn,axis=2)[:,:,None]
    fl=lambda a:a[::-1]          # image rows run down, v runs up
    Image.fromarray((np.clip(np.dstack([rgb,h]),0,1)*255).astype('u1')[::-1],'RGBA').save(f'weave/Cord{k}.png');Image.fromarray(((nn*.5+.5)*255).astype('u1')[::-1]).save(f'weave/Cord{k}_N.png')
im=Image.new('RGB',(2048,1024))
for k in range(4):
    im.paste(Image.open(f'weave/Cord{k}.png').convert('RGB').resize((512,512)),(k*512,0));im.paste(Image.open(f'weave/Cord{k}_N.png').resize((512,512)),(k*512,512))
im.save('weave/sheet.png')
