"""Timestamped, local precommitment to sources, comparisons and test agents."""
from pathlib import Path
from hashlib import sha256
import json,datetime,platform,sys
import numpy as np
ROOT=Path('experiments/reactivation')
LOCK=ROOT/'registration.json'
def digest(p):
    return sha256(Path(p).read_bytes()).hexdigest()
def register():
    if any((ROOT/p).exists() for p in ['final','probe/final','contact/final']):
        raise RuntimeError('wrong order')
    from experiments.correct_lock import lock
    lock('validation')
    dirs=('experiments','syntrum','tests')
    files=[p for name in dirs for p in Path(name).glob('*.py')]+[Path('experiments/correct_kernel.c'),
           *Path('.').glob('REACT*.md')]
    content=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),python=platform.python_version(),
            numpy=np.__version__,platform=platform.platform(),dev=[181000,181002],final=[182000,182099],
            files={str(name):digest(name) for name in sorted(files)})
    ROOT.mkdir(exist_ok=True,parents=True)
    with LOCK.open('x') as f:json.dump(content,f,indent=1)
def verify():
    d=json.loads(LOCK.read_bytes())
    assert d['python']==platform.python_version() and d['numpy']==np.__version__
    assert d['final']==[182000,182099]
    for name,h in d['files'].items():
        if digest(name)!=h:raise RuntimeError(name)
    print('Verified',len(d['files']),d['utc'],digest(LOCK),flush=True)
if __name__=='__main__':
    if '--register' in sys.argv: register()
    verify()
