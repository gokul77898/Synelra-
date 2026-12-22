"""Assemble standalone sources without changing historical files."""
from zipfile import ZipFile,ZIP_DEFLATED
from pathlib import Path
import xml.etree.ElementTree as tree
r=Path('experiments/diversity_data')
tree.parse(r/'navigation.svg')
files=[*Path('syntrum').glob('*.py'),*Path('experiments').glob('*.py'),*Path('experiments').glob('*.c'),
       *Path('experiments').glob('*.cpp'),*Path('experiments').glob('*.hpp'),*Path('experiments').glob('*/registration.json'),
       *Path().glob('diversity_*.py'),*Path().glob('*.md')]
with ZipFile('diversity-source.zip','x',compression=ZIP_DEFLATED) as z:
    for f in sorted(files):z.write(f)
with ZipFile('diversity-source.zip') as z:
    assert z.testzip() is None and all(Path(f).read_bytes()==z.read(f) for f in z.namelist())
