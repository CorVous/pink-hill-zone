import re
def load():
    Q=[];H=[]
    for l in (open('homes_a.txt',encoding='utf8').read()+'\n'+open('homes_b.txt',encoding='utf8').read()).splitlines():
        if not l.strip() or l[0]=='#': continue
        f=l.split('|')
        if f[0]=='Q': Q.append(dict(zip(('name','col','shape','build','places','rule'),f[1:]),q=len(Q)));continue
        assert len(f)==6,l
        h=dict(zip(('name','who','count','story','seen','draw'),f));h.update(n=len(H)+1,q=len(Q)-1,count=int(f[2]))
        h['refs']=[int(x) for x in re.findall(r'[Nn]o\. (\d+)',h['who']+h['story']+h['seen'])];H.append(h)
    for h in H: h['ties']=sorted({r for r in h['refs']}|{o['n'] for o in H if h['n'] in o['refs']})
    import art
    for h in H:
        sp=[]
        for p in h['draw'].split(';'):
            f=p.split(':');sp.append((f[0],int(f[1]),f[2],f[3] if len(f)>3 else None))
        h['specs']=sp
        h['stripes']=[art.QC[H[t-1]['q']] for t in h['ties'][:4]] or ['#22173d']
    return Q,H
if __name__=='__main__':
    import collections
    Q,H=load();print(len(Q),len(H),collections.Counter(h['q'] for h in H).values(),'pop',sum(h['count'] for h in H))
    print('names unique',len({h['name'] for h in H}),'details unique',len({h['seen'] for h in H}))
    w=[len(h['story'].split()) for h in H];print('words',sum(w),min(w),max(w))
    for h in H:
        for r in h['refs']:print(f"{h['n']:>3} {h['name']:<20}-> {r:>3} {H[r-1]['name']}")
    print(sorted({p.split(':')[0] for h in H for p in h['draw'].split(';')}))
