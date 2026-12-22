"""Local timestamped precommitment and reproducible source manifest."""
import hashlib, json, platform, datetime, sys
from pathlib import Path
import numpy as np

ROOT=Path('experiments/motor')
LOCK=ROOT/'preregistration.json'
FILES=sorted([*Path('syntrum').glob('*.py'), *Path('tests').glob('test*.py'),
              *Path('experiments').glob('motor*.py'),
              *(Path('experiments')/(name+'.py') for name in
                '__init__ continual connectivity_trial discovery_tasks diagnosis_world diagnosis_trial diagnosis_delay diagnosis_verify diagnosis_information'.split()),
              Path('MOTOR_AUDIT_PROTOCOL.md'),Path('MOTOR_CONTROLS.md'),Path('MOTOR_PROTOCOL.md')])

def digest(files):
    return {str(p):hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in files}

def verify():
    d=json.loads(LOCK.read_text())
    if digest(d['files'])!=d['files'] or d['final']!=[162000,162099]:
        raise ValueError('Source or cohort mismatch')
    if d['numpy']!=np.__version__ or d['python']!=platform.python_version():
        raise ValueError('Use matching versions')
    print('Verified',len(d['files']),'files',digest([LOCK])[str(LOCK)],flush=True)

if __name__=='__main__':
    if '--register' in sys.argv:
        ROOT.mkdir(exist_ok=True)
        if (ROOT/'final').exists() or (ROOT/'audit').exists():
            raise ValueError('Final directory exists')
        with LOCK.open('x') as fp:
            json.dump(dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                           platform=platform.platform(),numpy=np.__version__,python=platform.python_version(),
                           final=[162000,162099],files=digest(FILES)),fp,indent=1)
    verify()
