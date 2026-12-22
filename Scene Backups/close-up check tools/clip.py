import numpy as np,subprocess,sys
SP='WORKDIR/'
z=np.load('ana.npz');meta={}
for l in open('meta.tsv',encoding='utf8'):
    f=l.rstrip('\n').split('\t');meta[(int(f[0]),int(f[1]))]=f
r,s,comp=z['r'],z['s'],z['comp']
key=r.astype(np.int64)*64+s;uk,inv=np.unique(key,return_inverse=True)
OFF={'PinkHillZone/LaceStone','PinkHillZone/RugDrape','PinkHillZone/RugGround','PinkHillZone/GroundPile','PinkHillZone/WarpThreads','PinkHillZone/ForestMoss','PinkHillZone/ForestCard'}
fk=np.zeros(len(uk),np.uint8);files=[l.split('\t')[0] for l in open('meshes.tsv',encoding='utf8')]
for i,k in enumerate(uk):
    m=meta[(int(k//64),int(k%64))];f=0
    if m[4] in OFF or m[6]=='0': f|=1
    if not files[int(k//64)].startswith(('Assets/PinkHillZone/City','Assets/PinkHillZone/Buildings','Assets/PinkHillZone/Lantern')): f|=2
    fk[i]=f
fk[inv].astype(np.uint8).tofile('flags.bin');z['A'].astype(np.float32).tofile('rank.bin')
print(subprocess.run([SP+'ttb/tt.exe','clip',SP+'tt.bin',SP+'rank.bin',SP+'flags.bin',sys.argv[1] if len(sys.argv)>1 else '0.001',SP+'clip.out'],capture_output=True,text=True))
