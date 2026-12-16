import numpy as np, json
from scipy.spatial import cKDTree
from scipy import ndimage as nd
NA=3600; TH=np.linspace(-np.pi,np.pi,NA,endpoint=False)
def make():
    c,s=np.abs(np.cos(TH)),np.abs(np.sin(TH)); R=580/(c**2.5+s**2.5)**(1/2.5)
    def bay(deg,w,k): a=(TH-np.radians(deg)+np.pi)%(2*np.pi)-np.pi; return 1-k*np.exp(-(a/np.radians(w))**2)
    for b in [(-8,17,.2),(22,8,.05),(-48,12,.13),(-80,9,.06),(-112,14,.2),(-152,9,.12),(68,8,.06),(118,6,.05),(165,6,.05)]: R=R*bay(*b)
    rng=np.random.default_rng(21)
    def noi(sig,amp): a=nd.gaussian_filter1d(rng.standard_normal(NA),sig,mode='wrap'); return 1+amp*a/a.std()
    R=R*noi(45,.018)*noi(14,.009)*noi(4,.0035)
    P=np.concatenate([np.array(t['p']) for t in json.load(open('network_outline.json'))])      # keep clear of every trail
    ang=np.arctan2(P[:,1],P[:,0]); need=np.zeros(NA); r=np.hypot(*P.T)+20
    i=((ang+np.pi)/(2*np.pi)*NA).astype(int)%NA; np.maximum.at(need,i,r); need=nd.maximum_filter1d(need,130,mode='wrap'); need=nd.gaussian_filter1d(need,35,mode='wrap')
    R=np.maximum(R,need); lim=596/np.maximum(np.abs(np.cos(TH)),np.abs(np.sin(TH))); return np.minimum(R,lim)
R=make(); OUT=np.c_[np.cos(TH)*R,np.sin(TH)*R]
_d=np.r_[OUT,OUT[:1]]; _s=np.r_[0,np.cumsum(np.hypot(*np.diff(_d,axis=0).T))]; _t=np.arange(0,_s[-1],.25); _D=np.c_[np.interp(_t,_s,_d[:,0]),np.interp(_t,_s,_d[:,1])]; _kd=cKDTree(_D); PERIM=_s[-1]
def sd(q):
    """metres inside the rim, negative outside"""
    d=_kd.query(q)[0]; r=np.interp(np.arctan2(q[:,1],q[:,0]),np.r_[TH,np.pi],np.r_[R,R[0]]); return np.where(np.hypot(*q.T)<r,d,-d)
def droop(s): t=np.clip(1-s/8,0,1.3); return -2.4*t*t*t
if __name__=='__main__':
    import csv
    from PIL import Image, ImageDraw
    T=np.array([(float(r[1]),float(r[3])) for r in csv.reader(open('trees.csv'))]); U=np.array([[float(v) for v in r[:4]] for r in csv.reader(open('hummocks.csv'))])
    P=np.concatenate([np.array(t['p']) for t in json.load(open('network_outline.json'))])
    print('perimeter',PERIM,'trail to rim min',sd(P).min(),'trees lost',(sd(T)<6).sum(),'of',len(T),'hummocks lost',(sd(U[:,[0,2]])<7).sum(),'square edge touched deg',(np.abs(OUT).max(1)>595).mean()*360)
    I=Image.open('map.png').convert('RGB'); D=ImageDraw.Draw(I)
    for t in json.load(open('network_outline.json')): D.line([(x+600,600-z) for x,z in t['p']],fill=(255,255,255),width=2)
    M=Image.new('L',I.size,0); ImageDraw.Draw(M).polygon([(x+600,600-z) for x,z in OUT],fill=255); Image.composite(I,Image.new('RGB',I.size,(60,90,170)),M).resize((900,900)).save('map2.png')
