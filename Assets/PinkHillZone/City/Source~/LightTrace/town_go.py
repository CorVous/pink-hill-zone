import json,subprocess,sys,time,os
sys.path.insert(0,'tl');from ex import ex,B
for i in range(len(B)):
    if not os.path.exists(f'tl/g{i}.bin'):ex(i)
for i,b in enumerate(B):
    if os.path.exists(f'tl/r{i}.bin'):continue
    c=[b['o'][k]+b['n'][k]/2 for k in range(3)];sd=[-314-c[0],205-c[1],134-c[2]]
    r=subprocess.run([os.path.abspath('lt/tr/bin/Release/net8.0/tr.exe'),f'tl/g{i}.bin',f'tl/r{i}.bin']+[str(x) for x in b['o']+b['n']]+['1','2048','5']+['%.3f'%x for x in sd],capture_output=True,text=True,creationflags=0x4000)
    print('trace',i,r.stdout.strip().replace('\n',' | '),r.stderr[-200:],open('phz.mem').read().strip().split('\n')[-1],flush=True)
