from zipfile import ZipFile,ZIP_DEFLATED
from pathlib import Path
files=[*Path('syntrum').glob('*.py'),*Path('experiments').glob('*.py'),*Path('experiments').glob('*.c'),
       *Path('experiments').glob('*/registration.json'),*Path().glob('reuse_*.py'),
       *Path().glob('*_PROTOCOL.md'),Path('expansion_verify.py'),Path('REUSE_AUDIT.md'),Path('REUSE_REPRODUCE.md')]
with ZipFile('reuse-source.zip','x',compression=ZIP_DEFLATED) as z:
    for f in sorted(files):z.write(f)
with ZipFile('reuse-source.zip') as z:assert z.testzip() is None
