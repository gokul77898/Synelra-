"""Complete verification when the original run stops at its documented aggregation error."""
from payment52 import *
def lagcheck(s):
 path=Path(f'lag52/{s}.json');v=json.loads(path.read_bytes());z=path.with_suffix('.zst').read_bytes()
 assert digest(z)==v['shaLag']
 r=np.load(io.BytesIO(zstd.decompress(z)));p=r['p'];_,a=unpack(s)
 assert np.array_equal(p,a['p'])
 t=tuple([a['testq'],a['testr'],np.zeros((576,24,4),'B'),a['testc']])
 for k in ['lagC','lagD','extended']:
  assert frozen((r[k+'w'],p))==r[k+'hash'].item()
 for k,data,base in [('lagC',prepare(temporal(t),s,4),'lagC'),('lagD',prepare(pick(t,t[0]==3),s,7),'lagD'),('quiet',delayed(s)[0],'extended'),('distract',delayed(s,False,True)[0],'extended')]:
  l=play((r[base+'w'],p),data,*arms['both'])[0]
  assert np.array_equal(l,r[k+'log'])
 print(s,'3 supplementary hashes 4 frozen checks',flush=True)
def extend(name,func):
 path=Path(name+'.csv');rows=path.read_text().splitlines()
 out=Path('evidence')/(name+'.csv')
 assert rows[0].startswith('seed,')
 with out.open('w') as f:
  present=[]
  for l in rows:print(l,file=f)
  for l in rows[1:]:present.append(int(l.split(',')[0]))
  assert present==[*ranges['final'],*ranges['rep']][:len(present)]
  if present:assert 320000 in present
  for s in [*ranges['final'],*ranges['rep']][len(present):]:
   while not Path(f'runs52/{s}.json').exists():
    if Path('rep52.log').exists() and 'Traceback' in Path('rep52.log').read_text():raise RuntimeError('check replication')
    time.sleep(5)
   row=func(s)
   if isinstance(row,dict):row=[s,*row.values()]
   print(','.join(map(str,row)),file=f,flush=True)
if __name__=='__main__':
 load51()
 for s in [*ranges['final'],*ranges['rep']]:
  while not Path(f'runs52/{s}.json').exists() or not Path(f'lag52/{s}.json').exists():time.sleep(5)
  lagcheck(s)
 extend('verify52',check)
 extend('payment52',audit)
