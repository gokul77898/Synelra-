"""Replay all archived exposures including time-limited runs. No overwrite of archived outcomes."""
from diversity_verify import *
import os
def replay(seed):
    src=Path(os.environ.get('DIVERSITY_ARCHIVE','.'))/OUT/'final'/str(seed)
    meta=json.loads(src.with_suffix('.json').read_bytes())
    assert meta['seed']==seed and meta['sha']==digest(src.with_suffix('.zst'))
    raw,d=study(seed,replay=meta['counts'])
    assert d['counts']==meta['counts']
    for tag,row in d['audit'].items():
        ref=meta['audit'][tag]
        assert row[:5]==ref[:5] and row[6:]==ref[6:],(seed,tag)
    with np.load(io.BytesIO(zstd.decompress(src.with_suffix('.zst').read_bytes())),allow_pickle=False) as arch:
        assert set(raw)==set(arch.files)
        for key,val in raw.items():assert np.array_equal(val,arch[key]),(seed,key)
    return seed,len(raw),len(d['audit'])
if __name__=='__main__':
    registration()
    with ProcessPoolExecutor(4) as pool:
        for line in pool.map(replay,FINAL):print(*line,flush=True)
