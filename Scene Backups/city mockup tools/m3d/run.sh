#!/bin/sh
# usage: run.sh <first> <last> [draft] [views]
cd "$(dirname "$0")"; a=$1; b=$2; shift 2
"/c/Program Files/Blender Foundation/Blender 4.5/blender.exe" -b --factory-startup -P shot.py -- "$@" $(seq -s ' ' $a $b) > log.txt 2>&1
grep -E "Traceback|^\w*Error" -A14 log.txt | head -40
echo "rendered: $(grep -c '^HOUSE' log.txt)"
