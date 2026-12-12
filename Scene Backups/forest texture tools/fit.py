import numpy as np
from scipy.optimize import linprog
def envelope(ext,knots,pos,pad=0.,hi=None):
    """smallest piecewise-linear profile through `knots` that covers ext(pos) (nan = nothing there)"""
    ok=np.isfinite(ext); p=pos[ok]; e=ext[ok]+pad; K=len(knots); A=np.zeros((len(p),K))
    j=np.clip(np.searchsorted(knots,p,side='right')-1,0,K-2); f=(p-knots[j])/(knots[j+1]-knots[j])
    A[np.arange(len(p)),j]=1-f; A[np.arange(len(p)),j+1]+=f
    c=np.gradient(np.array(knots,float)); r=linprog(c,A_ub=-A,b_ub=-e,bounds=[(None,hi)]*K,method='highs'); return r.x if r.x is not None else np.full(K,np.nan)
