# vr2_table.py <out> : the per-spot GPU deltas of a run as one table
import sys,re
cur=None;T={};order=[];spots=[]
for l in open(sys.argv[1]+'/vr2_report.txt'):
    m=re.match(r'== (\S+): GPU ([\d.]+) ms (\(.*?\))',l)
    if m: cur=m[1];spots.append(cur);print(m[1],m[2],m[3]);continue
    m=re.match(r'(.+?)\s+gpu\s+([\d.]+) \(([-+][\d.]+)\)',l)
    if m:
        if m[1] not in T: T[m[1]]={};order.append(m[1])
        T[m[1]][cur]=m[3]
print('%-34s'%'',*['%10s'%s for s in spots])
for o in order: print('%-34s'%o,*['%10s'%T[o].get(s,'') for s in spots])
