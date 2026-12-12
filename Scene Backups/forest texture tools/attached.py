import sys; sys.path.insert(0,'tools'); from lib import *
# keep only what is attached to the plant, so no seed heads float in the air
for p in sys.argv[1:]:
    a=np.asarray(Image.open(p)).copy(); l,n=ndi.label(ndi.binary_dilation(a[...,3]>60,iterations=1)); k=np.argmax(np.bincount(l.ravel())[1:])+1; b=a[...,3].copy(); b[l!=k]=0; print(p,n,'pieces, removed %.2f%% of coverage'%(100*(1-b.sum()/a[...,3].sum()))); a[...,3]=b; Image.fromarray(a).save(p)
