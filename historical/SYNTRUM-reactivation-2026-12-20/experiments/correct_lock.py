"""Local sequential preregistrations. Independent endpoint families, immutable manifests."""
import datetime, json, hashlib, argparse, platform
from pathlib import Path
import numpy as np
BASE=Path('experiments/correction')
def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def lock(name, files=None):
    path=BASE/(name+'-lock.json')
    if files is not None:
        data={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'python':platform.python_version(),
              'numpy':np.__version__,'files':{str(p):sha(p) for p in sorted(set(files))}}
        with path.open('x') as f: json.dump(data,f,indent=1)
    data=json.loads(path.read_bytes())
    for filename,h in data['files'].items():
        if sha(filename)!=h: raise RuntimeError('Changed '+filename)
    if (data['python'],data['numpy'])!=(platform.python_version(),np.__version__): raise RuntimeError('Versions')
    print(name,len(data['files']),sha(path),data['utc'],flush=True)
def register(name):
    orig=Path('experiments/motor/preregistration.json')
    from experiments.motor_lock import verify
    verify()
    source=[*json.loads(orig.read_bytes())['files'],str(orig),'experiments/correct_lock.py']
    if name=='validation':
        if (BASE/'validation/final').exists(): raise FileExistsError('final')
        files=source+['CORRECTION_VALIDATION.md','experiments/correct_validate.py']
    elif name=='causal':
        if (BASE/'fit').exists() or (BASE/'test').exists(): raise FileExistsError('cohort')
        files=source+['CORRECTION_PROTOCOL.md','experiments/correct_kernel.py','experiments/correct_kernel.c',
                      'experiments/correct_trial.py','tests/test_correct.py']
    elif name=='prediction':
        if (BASE/'test').exists(): raise FileExistsError('test')
        files=['CORRECTION_PREDICTION.md','experiments/correct_predict.py',str(BASE/'causal-lock.json')]
    else: raise KeyError(name)
    lock(name,files)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('name')
    p.add_argument('--register',action='store_true')
    a=p.parse_args()
    (register if a.register else lock)(a.name)
