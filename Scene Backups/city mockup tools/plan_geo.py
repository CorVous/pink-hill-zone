import numpy as np
def inside(p,poly):
    x,y=p[:,0],p[:,1];r=np.zeros(len(p),bool)
    for (a,b),(c,d) in zip(poly,np.roll(poly,-1,0)):
        if b!=d:r^=((b>y)!=(d>y))&(x<(c-a)*(y-b)/(d-b)+a)
    return r
