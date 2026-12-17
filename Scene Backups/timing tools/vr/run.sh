#!/bin/bash
# run.sh <world.vrcw> <out folder> : one VR client on the local world, with SteamVR's own frame timings. Start SteamVR first.
cd "$(dirname "$0")"; W="$1"; O="$2"; mkdir -p "$O"
tasklist | grep -qi "^vrchat.exe" && { echo "VRChat already running"; exit 1; }
tasklist | grep -qi vrserver || { echo "SteamVR not running"; exit 1; }
powershell -NoProfile -ExecutionPolicy Bypass -File launch_vr.ps1 -World "$W" | tee "$O/launch.txt"
PID=$(grep -o "pid [0-9]*" "$O/launch.txt" | awk '{print $2}'); [ -z "$PID" ] && exit 1
rm -f "$O/vrframes.csv.stop"; python vr_frametiming.py "$O/vrframes.csv" > "$O/frametiming.txt" 2>&1 &
nvidia-smi --query-gpu=timestamp,utilization.gpu,clocks.gr,clocks.mem,temperature.gpu --format=csv,noheader -lms 200 > "$O/gpu_util.csv" & S=$!
L=$(ls -t "$USERPROFILE/AppData/LocalLow/VRChat/VRChat"/output_log* | head -1)
for i in $(seq 1 900); do grep -q "\[Prof\] done" "$L" && break; tasklist //FI "PID eq $PID" | grep -q $PID || { echo "client gone"; break; }; sleep 4; done
cp "$L" "$O/vrc.log"; touch "$O/vrframes.csv.stop"; sleep 1; taskkill //PID $PID //F; kill $S
python report.py "$O" > /dev/null; python vr2_table.py "$O"; python stats.py "$O"
