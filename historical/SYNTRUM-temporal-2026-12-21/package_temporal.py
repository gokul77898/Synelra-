from pathlib import Path
import zipfile
paths=sorted(p for p in Path('.').rglob('*') if p.is_file() and p.suffix not in ('.so','.zip','.dylib','.pyc') and p.parts[0]!='evidence' and p.name not in ('SHA256SUMS.txt','archive.log','relocated.log') and not p.name.startswith('.'))
with zipfile.ZipFile('temporal-source.zip','w',zipfile.ZIP_DEFLATED,compresslevel=8) as z:
    for p in paths:z.write(p)
print('archive files',len(paths))
