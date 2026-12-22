for f in zz_0?; do echo $1_$f > vistag.txt; echo $f > visfile.txt; timeout 60 python phz.py realdiff2.cs; done
python - "$1" <<'P'
import sys,glob
t=0;h=0;n=0
for f in sorted(glob.glob('rd_%s_zz_*.txt'%sys.argv[1])):
    for l in open(f):
        a=l.split();b=int(a[1]);n+=int(a[3])>0
        if b: h+=1;t+=b
print(sys.argv[1],'views flickering',h,'flicker pixels',t,'noisy views',n)
P
