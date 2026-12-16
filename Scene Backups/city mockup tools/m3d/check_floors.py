# Measures every floor, deck, step, table top and pool of the 84 houses: level, and at the designed height.
import bpy,sys,os
HERE=os.path.dirname(os.path.abspath(__file__));sys.argv=[sys.argv[0],'--','audit','1']
src=open(os.path.join(HERE,'shot.py')).read().split("if 'audit' in arg:")[0];exec(compile(src,'shot','exec'))
import kit,wonk
K=list(map(int,open(HERE+'/keep.txt').read().split()));rec=None;base=kit.B.poly
def tap(kind,f):
    def g(s,*a,**k):
        o=getattr(s,'tap',None);s.tap=kind
        try:return f(s,*a,**k)
        finally:s.tap=o
    return g
def poly(s,pts,faces,m,*a,**k):
    if s.fit and rec is not None:
        kind=getattr(s,'tap',None) or ('floor' if m[0]=='x' and m[1]=='Plant7' else None)
        if kind:
            M=getattr(s,'fr',None);q=[V(p) for p in pts];w=[M@p for p in q] if M is not None else q
            for f in faces:
                z=[q[i].z for i in f]
                if max(z)-min(z)<1e-4:rec.append((kind,max(w[i].z for i in f)-min(w[i].z for i in f),abs(w[f[0]].z-z[0])))
    return base(s,pts,faces,m,*a,**k)
kit.B.poly=poly;kit.B.box=tap('box',kit.B.box);kit.B.disc=tap('disc',kit.B.disc)
for n in ('deck','stair','spiral','table','pool'):setattr(H_,n,tap(n,getattr(H_,n)))
tot={};bad=[]
for n in K:
    rec=[];b=build(J['H'][n-1],'hero')
    for k,t,dz in rec:
        tot[k]=tot.get(k,0)+1
        if t>1e-4 or dz>1e-4:bad.append((n,k,round(t,4),round(dz,4)))
    if b.rooms and len({round(r[2],3) for r in b.rooms})==0:bad.append((n,'rooms'))
print('CHECK houses',len(K),'level faces',tot,'bad',len(bad),bad[:20])
