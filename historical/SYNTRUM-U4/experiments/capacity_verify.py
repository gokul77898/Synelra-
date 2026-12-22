"""Read-only audit of recorded transitions, probe scores, hashes and restarts."""
from experiments.capacity import *

def verify(seed):
    prefix=ROOT/('dev' if seed in DEV else 'final')/str(seed)
    d=json.loads(prefix.with_suffix('.json').read_bytes())
    assert d['seed']==seed and d['sha']==digest(prefix.with_suffix('.npz'))
    with np.load(prefix.with_suffix('.npz'),allow_pickle=False) as a:
        data={k:a[k] for k in a.files}
    train,tests=data['train'],data['tests']
    assert len({x[:50].tobytes() for x in tests})==len(tests)
    assert not {x[:50].tobytes() for x in tests}&{x[:50].tobytes() for x in train}
    total=probes=0
    for name,log in data.items():
        if not name.endswith(('_live','_test')):continue
        a,tile,paid=unpack(log)
        assert log.shape[1:]==(24,4) and (tile<3).all() and not paid[:,0].any()
        assert np.array_equal(paid[:,1:],tile[:,:-1]==2)
        if name.endswith('_live'):
            total+=len(log)*24
        else:
            probes+=len(log)*24
            ret=paid.sum(1).astype(float)-.03*24-.2*(tile==1).sum(1)
            for suffix,y in [('',ret[:HELD].mean()),('_iid',ret[HELD:].mean()),
                             ('_positive',(ret[:HELD]>0).mean())]:
                assert abs(y-d['rows'][name[:-5]+suffix])<1e-10
    assert total==d['steps'] and probes==d['probes']
    # Restore every width, one rotating fixed rule. Exact replay of held-out decisions
    # and late training, including the serialized terminal state.
    k=seed%4
    _,_,c,t,r=streams(seed)
    for size in SIZES:
        key=f'n{size}{"ABCR"[k]}'
        model=data[key+'_240_state'].copy(),data[f'cells{size}'],data[f'mask{size}'].astype('d')
        assert protect(model)==d['hashes'][key+'_240']
        log=run(model,train[240:],c[240:],r[[k]*240])[0]
        assert np.array_equal(log,data[key+'_live'][240:])
        assert np.array_equal(model[0],data[key+'_480_state'])
        assert protect(model)==d['hashes'][key+'_480']
        frozen=run(model,tests[:HELD],t[:HELD],r[[k]*HELD],False)[0]
        assert np.array_equal(frozen,data[key+'_480_test'][:HELD])
    if seed%25==0:
        fresh,raw=seed_run(seed,False)
        assert fresh['hashes']==d['hashes'] and fresh['rows']==d['rows']
        assert finite(fresh['diag'])==d['diag']
        assert raw.keys()==data.keys()
        for k in data:assert np.array_equal(data[k],raw[k]),k
    return seed,total,probes,len(d['hashes']),sum(k.endswith('_state') for k in data),seed%25==0

if __name__=='__main__':
    phase=sys.argv[1]
    if phase=='final':lock()
    with ProcessPoolExecutor(4) as pool:
        for r in pool.map(verify,DEV if phase=='dev' else FINAL):print(*r,flush=True)
