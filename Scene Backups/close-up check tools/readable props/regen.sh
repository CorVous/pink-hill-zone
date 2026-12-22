# regen.sh <run folder> : rebuild all records in six parts into a new folder
cd "$(dirname "$0")"; B="/c/Program Files/Blender Foundation/Blender 4.5/blender.exe"; W=$(cygpath -m $PWD); D=$1; mkdir -p $D/out
i=0; for h in $(python -c "
n=sorted({int(l.split('|')[0]) for l in open('w/names.txt',encoding='utf8') if '|' in l}|{48});print(' '.join(','.join(map(str,n[i::5])) for i in range(5)))"); do
"$B" -b --factory-startup -P repo.py -- $W/w $W/$D/rw$i.pkl $h > $D/lw$i.txt 2>&1 & i=$((i+1)); done
i=0; for h in $(python -c "
n=list(range(201,400));print(' '.join(','.join(map(str,n[i::2])) for i in range(2)))"); do "$B" -b --factory-startup -P repo.py -- $W/sd $W/$D/rs$i.pkl $h > $D/ls$i.txt 2>&1 & i=$((i+1)); done
wait; grep -h "FAIL\|Error\|DONE\|LOD0" $D/lw?.txt $D/ls?.txt
