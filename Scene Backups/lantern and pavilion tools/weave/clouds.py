# Two tiling noise pictures for the sea-glass sky, drawn from scratch: R = soft cloud shapes, G = finer wisps
import numpy as np,sys
from PIL import Image
from scipy import ndimage as nd
N=1024;r=np.random.default_rng(11);f=np.fft.fftfreq(N)*N;k=np.hypot(*np.meshgrid(f,f));k[0,0]=1
def fbm(b,lo): s=np.fft.fft2(r.standard_normal((N,N)))*np.where((k>=lo)&(k<380),k**-b,0);x=np.fft.ifft2(s).real;return x/x.std()
def rank(x): o=np.argsort(np.argsort(x.ravel()));return (o/o.max()).reshape(N,N)
w=[fbm(2.4,2)*26 for _ in range(2)];y,x=np.mgrid[:N,:N]
R=nd.map_coordinates(fbm(1.75,2),[y+w[0],x+w[1]],order=1,mode='grid-wrap')
g=fbm(1.6,5);G=nd.map_coordinates(g-np.abs(fbm(1.7,5))*.8,[y*1.+w[1]*.6,x+w[0]*.6],order=1,mode='grid-wrap')
Image.fromarray((np.dstack([rank(R),rank(G),0*R])*255).astype('u1')).save(sys.argv[1])
