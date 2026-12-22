# runap.sh <run> : apply in 12 parts
cd "$(dirname "$0")";export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
for p in 0 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15; do timeout 170 python apply.py $1 $p 16 > $1/a$p.txt 2>&1 & done; wait; tail -qn1 $1/a?.txt $1/a??.txt|sort -t' ' -k9|tail -3; grep -l Error $1/a*.txt; python rep.py $1 > $1/rep.txt; grep -v "missing   0" $1/rep.txt| cut -c1-${2:-2600}
