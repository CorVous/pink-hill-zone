from uvs_chk import *
keep=((mt=='WovenPlant')&(L>=1)&(L<=6))|((mt=='WovenCord')&(L==7))
q=z.reshape(-1,3)[keep].ravel()
with open('uvsel.bin','wb') as f: np.int32(len(q)).tofile(f);q.tofile(f)
print('kept',keep.sum(),'of',len(keep))
