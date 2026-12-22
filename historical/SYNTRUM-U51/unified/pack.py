"""Make a standalone U1 archive with pinned historical dependencies only."""
from pathlib import Path
import zipfile
include=[p for g in ['experiments','syntrum','temporal','unified'] for p in Path(g).rglob('*')
         if p.is_file() and p.suffix in ['.py','.c','.hpp','.cpp','.inc','.json','.log','.txt']]
include.extend([Path(f) for f in ['unified.lock','hybrid.lock','run_unified.sh','HYBRID_AUDIT.md','GAIN_PROTOCOL.md','gain.lock','gain.time']])
include.extend(Path('.').glob('UNIFIED*.md'))
with zipfile.ZipFile('unified-source.zip','w',zipfile.ZIP_DEFLATED,compresslevel=7) as z:
    for f in sorted(set(include)):z.write(f)
