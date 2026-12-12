# Wood surfaces for the buildings, made from the island trees' own bark textures. Grey (0.5 neutral) so a vertex colour can tint them; A = height.
# 0 twig (parasol bark), 1 ringed palm bark, 2 twisted bristlecone wood with plum strands, 3 ivory root bark, 4 fibrous bark, 5 planks (fir heartwood), 6 log end, 7 bark-fibre rope
import numpy as np,sys,shutil
from scipy import ndimage as nd
from PIL import Image
D='D:/Unity Projects/Pink Hill Zone/Assets/PinkHillZone/Forest/Game/Textures/Bark/';N=1024
def src(k):
    c=np.asarray(Image.open(D+k+'_Albedo.png').convert('RGB')).astype(float)/255;n=np.asarray(Image.open(D+k+'_Normal.png').convert('RGB')).astype(float)/127.5-1;l=c@[.3,.59,.11];l=l/nd.gaussian_filter(l,170,mode='wrap');return c,n,l/l.mean()
def save(k,v,h,n,hue=None):
    v=v/v.mean()*.5;rgb=np.clip(v[...,None]*(1 if hue is None else hue),0,1);h=np.clip((h-np.percentile(h,1))/(np.percentile(h,99)-np.percentile(h,1)),0,1);n=n/np.linalg.norm(n,axis=2)[...,None]
    Image.fromarray((np.dstack([np.broadcast_to(rgb,(N,N,3)),h])*255).astype('u1'),'RGBA').save(f'weave/Cord{k}.png');Image.fromarray(((n*.5+.5)*255).astype('u1')).save(f'weave/Cord{k}_N.png')
con=lambda l,g:np.clip(l,.05,3)**g
for k,s,g,ns in((0,'Bark_Coral',1.15,1.1),(1,'Bark_Palm',1.3,1.4),(3,'Bark_IvoryWood',1.25,1.6),(4,'Bark_FirFibre',.8,1.3),(5,'Wood_FirInside',1.15,1.1)):
    c,n,l=src(s);save(k,con(l,g),nd.gaussian_filter(l,1.5,mode='wrap'),n*[ns,ns,1])
# twisted wood: six strands that wind round, two of them plum, with fine ivory bark running along each strand
y,x=np.mgrid[0:N,0:N];u=(x+.5)/N;v=1-(y+.5)/N;_,n,l=src('Bark_IvoryWood');sx,sy=(x+y*0)%N,y
wb=.10*np.sin(2*np.pi*(u-v))+.05*np.sin(2*np.pi*(2*u+v)+1);ph=6*(u+v)+wb;f=ph%1;i=np.floor(ph).astype(int)%6;h=np.sqrt(np.clip(1-(2*f-1)**2,0,1))
xa=((u+v)*N*2).astype(int)%N;ya=((u-v)*N).astype(int)%N;d=l[ya,xa];nn=n[ya,xa]
gu=np.gradient(np.sqrt(nd.gaussian_filter(h,5,mode='wrap')),axis=1)*28;r=np.sqrt(.5);tw=np.stack([-gu+(nn[...,0]*r+nn[...,1]*r)*1.5,-gu+(nn[...,0]*r-nn[...,1]*r)*1.5,np.ones((N,N))],2)
pl=np.isin(i,(1,)).astype(float);pl=nd.gaussian_filter(pl,2.5,mode='wrap');hue=1-pl[...,None]*(1-np.array([.56,.33,.39]));save(2,con(d,1.2)*(.42+.62*h**.6),h,tw,hue)
# log end: growth rings, cracks and a bark edge (a disc in the middle of the picture)
X,Y=(u-.5)*2,(v-.5)*2;R=np.hypot(X,Y);A=np.arctan2(Y,X);Rw=R*(1+.03*np.sin(3*A+1)+.02*np.sin(5*A)+.012*np.sin(11*A+2));_,n5,l5=src('Wood_FirInside');fr=19*Rw+.8*np.sin(Rw*9);ring=.5+.5*np.cos(2*np.pi*fr)
ck=np.zeros((N,N))
for a,w,q in((.3,.010,.8),(1.7,.006,.6),(2.6,.009,.9),(-2.2,.007,.55),(-1.1,.011,.75),(-.3,.005,.5)): da=(A-a-.12*np.sin(R*7+a)+np.pi)%(2*np.pi)-np.pi;ck=np.maximum(ck,np.exp(-(da*R/(w*(.4+R)))**2)*(R<q+.12)*(R>.05))
hh=1-.35*ring**3-.9*ck;e=np.clip((R-.93)/.05,0,1);val=(1.12-.42*ring**2.5)*(1-.75*ck)*(.8+.2*l5)*(1-.55*e);gy,gx=np.gradient(nd.gaussian_filter(hh,1.2));save(6,val,hh,np.stack([-gx*9,gy*9,np.ones((N,N))],2))
shutil.copy('weave/yarn/Cord0.png','weave/Cord7.png');shutil.copy('weave/yarn/Cord0_N.png','weave/Cord7_N.png')
# barkcloth for the lantern's skin: beaten bark fibres, mostly upright, with a few crossing
_,_,a=src('Bark_FirFibre');_,_,b=src('Bark_IvoryWood');_,_,c=src('Yarn_Jute');a=np.clip(a/nd.gaussian_filter(a,30,mode='wrap'),.6,1.5);v_=1+(a-1)*.5+(b-1)*.45+(c-1)*.35;v_=v_/v_.mean()*.5;Image.fromarray((np.clip(v_,0,1)*255).astype('u1')).save('weave/LanternWeave.png')
s=Image.new('RGB',(2048,1024))
for k in range(8):s.paste(Image.open(f'weave/Cord{k}.png').convert('RGB').resize((256,512)) if 0 else Image.open(f'weave/Cord{k}.png').convert('RGB').resize((512,512)),((k%4)*512,k//4*512))
s.save('weave/sheet.png')
