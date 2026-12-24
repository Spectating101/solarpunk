import sys,json;sys.path[:0]=['../usual-use'];import os,numpy as np,datetime as D
os.chdir('../usual-use');import load;U=load.homes()[:,182:];M=load.masks();os.chdir('../chance')
print(U.shape);np.random.default_rng(7).permutation(len(U)).astype('int32').tofile('perm.bin')
(U.reshape(len(U),-1)*1000).round().astype('int32').tofile('homes.bin')
json.dump({k:np.asarray(m)[182:].reshape(-1).astype(int).tolist() for k,m in M.items()},open('masks.json','w'))
