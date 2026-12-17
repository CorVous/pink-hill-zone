import numpy as np,json
H=[]
for l in open('tl/foot.txt'):
    if '|' not in l:continue
    n,p,b,k=l.strip().split('|');H.append((n,p,[float(x) for x in b.split()]))
B=np.array([h[2] for h in H]);print(len(H),B.min(0),B.max(0))
lo=B[:,:3]-[1.6,1.1,1.6];hi=B[:,3:]+[1.6,.8,1.6]
vol=lambda l,h:np.prod(np.ceil(h-l)+2)
C=[[i] for i in range(len(H))]
def bx(c):return lo[c].min(0),hi[c].max(0)
V=[vol(*bx(c)) for c in C]
hist={}
while len(C)>1:
    best=(1e18,0,0)
    Ls=np.array([bx(c)[0] for c in C]);Hs=np.array([bx(c)[1] for c in C]);Vs=np.array(V)
    for i in range(len(C)-1):
        l=np.minimum(Ls[i],Ls[i+1:]);h=np.maximum(Hs[i],Hs[i+1:]);v=np.prod(np.ceil(h-l)+2,axis=1);d=v-Vs[i]-Vs[i+1:]
        j=d.argmin()
        if d[j]<best[0]:best=(d[j],i,i+1+j)
    _,i,j=best;C[i]=C[i]+C[j];V[i]=vol(*bx(C[i]));del C[j],V[j]
    hist[len(C)]=([list(c) for c in C],sum(V))
for k in(8,10,12,14,16,18,20,24,28):print(k,int(hist[k][1]),'cells, %.1f MB'%(hist[k][1]*24/1e6))
json.dump({str(k):v[0] for k,v in hist.items() if k<32},open('tl/hist.json','w'))
for c in hist[14][0]:
    l,h=bx(c);print(len(c),np.round(l),np.ceil(h-l),sorted({H[i][1] for i in c}))
