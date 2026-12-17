import json,subprocess,sys,time
B=json.load(open('tl/boxes.json'))
def ex(i,show=0):
    b=B[i];m=45;c=[b['o'][k]+b['n'][k]/2 for k in range(3)];s=[b['n'][0]+2*m,140,b['n'][2]+2*m];t=time.time()
    a=[f'C{"XYZ"[k]}={c[k]}' for k in range(3)]+[f'S{"XYZ"[k]}={s[k]}' for k in range(3)]+[f'OUT=g{i}.bin',f'SHOW={show}']
    r=subprocess.run([sys.executable,'phz.py','tl/geo.cs']+a,capture_output=True,text=True);print(i,r.stdout.strip()[:6000],r.stderr[-200:],'%.0f s'%(time.time()-t),flush=True)
if __name__=='__main__':ex(int(sys.argv[1]),150)
