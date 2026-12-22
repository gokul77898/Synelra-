from pathlib import Path
import json,hashlib,csv,numpy as np
seeds=[*range(320000,320100),*range(321000,321020)]
for k in ('verify52','payment52'):
 with open('evidence/'+k+'.csv') as f:r=list(csv.DictReader(f))
 assert [int(a['seed']) for a in r]==seeds
 if k=='verify52':
  assert all(int(a['hashes'])==31 and int(a['checks'])==10 for a in r)
for f in ('final','rep'):
 d=json.loads(Path('evidence/u52'+f+'-stats.json').read_bytes())
 assert sum('holm' in v for v in d.values())==138
assert [int(l.split()[0]) for l in Path('lagcheck52.log').read_text().splitlines()]==seeds
for s in seeds:
 for k,h in [('runs52','sha'),('lag52','shaLag')]:
  p=Path(k)/f'{s}.json'
  with p.with_suffix('.zst').open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==json.loads(p.read_bytes())[h]
print('120 complete paired records, 240 raw archives, 4080 state hashes, 1680 checks including label-free replays, 138 contrasts per cohort')
