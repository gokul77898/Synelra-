from lab51 import *
load51()
for s in range(316000,316100):
 path=Path('../SYNTRUM-U5/runs5')/f'{s}.zst'
 x=path.read_bytes()
 assert hashlib.sha256(x).hexdigest()==json.loads(path.with_suffix('.json').read_bytes())['hash']
 raw=np.load(io.BytesIO(zstd.decompress(x)))
 b=network(s);w=b[0];u=raw['mixw']; w[:16751]=u[:16751];w[core.lib().state(1):-2]=u[16751:]
 t=pair5(s);row,l,z=test(b,t,J+BRAIN)
 assert np.array_equal(b[1],raw['p']) and np.array_equal(l,raw['fulllog']) and np.array_equal(z[:,:,76:],raw['fullsignals'])
 print(s,'exact',flush=True)
