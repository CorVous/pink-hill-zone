# shared state: current corners V (kept triangles), all triangles, assembly labels; fast ray helper
import numpy as np,subprocess,time
SP='WORKDIR/'
import os;os.chdir(SP)
L=lambda n:np.load('st/'+n+'.npy',mmap_mode='r')
dt=np.dtype([('r','<i4'),('s','<i4'),('v','<f4',(9,))]);al=np.fromfile('tris.bin',dt)
tid=np.load('st/tid.npy');V=al['v'][tid].reshape(-1,3,3);la=np.asarray(L('la'));q=np.asarray(L('q'));path=open('st/path.txt').read().split('\n')
P=V.reshape(-1,3).astype(float);lc=np.repeat(la,3);o=L('o');ls=lc[o]
lab=np.full(len(al),-1,np.int32);lab[tid]=la
def pts(x): i,j=np.searchsorted(ls,np.array([x,x+1],ls.dtype));return np.asarray(o[i:j])
def world(name='ta.bin'):
    with open(name,'wb') as f: np.int32(len(al)).tofile(f);al['v'].tofile(f);lab.tofile(f)
_sv={}
def rays(O,R,t,own,name='ta.bin'):
    if name not in _sv:
        _sv[name]=p=subprocess.Popen([SP+'ttbs/tts.exe','serve',SP+name],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
        while 'ready' not in p.stdout.readline(): pass
    p=_sv[name];k=len(O);Q=np.zeros((k,8),np.float32);Q[:,:3]=O;Q[:,3:6]=R;Q[:,6]=t;Q[:,7]=np.asarray(own,np.int32).view(np.float32)
    with open('ra.bin','wb') as f: np.int32(k).tofile(f);Q.tofile(f)
    p.stdin.write(SP+'ra.bin '+SP+'ra.out\n');p.stdin.flush();p.stdout.readline()
    b=open('ra.out','rb').read();return np.frombuffer(b[:4*k],np.float32).copy(),np.frombuffer(b[4*k:],np.int32).copy()
import atexit
@atexit.register
def _stop():
    for p in _sv.values(): p.stdin.close();p.wait(10)
i=np.arange(300)+.5;ph=np.arccos(1-2*i/300);th=np.pi*(1+5**.5)*i
SPH=np.stack([np.cos(th)*np.sin(ph),np.cos(ph),np.sin(th)*np.sin(ph)],1)
def near(O,own,t=2.):
    "closest hit over 300 directions from each point: distance, vector"
    n=len(O);d,h=rays(np.repeat(O,300,0),np.tile(SPH,(n,1)),t,np.repeat(own,300));d[d<0]=9;d=d.reshape(n,300);k=d.argmin(1);return d.min(1),SPH[k]*d.min(1)[:,None],h.reshape(n,300)[np.arange(n),k]
