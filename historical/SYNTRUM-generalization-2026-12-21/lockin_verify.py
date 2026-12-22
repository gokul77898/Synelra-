"""Archive integrity and original simulator comparisons, no policy selection."""
from experiments.lockin import *
from experiments.lockin_reference import pickle,zlib
import csv

def verifylog(l):
    a,tile,paid=unpack(l)
    assert (l[:,:,0]<81).all() and (l[:,:,2]<49).all() and (tile<=2).all()
    assert not paid[:,0].any() and np.array_equal(paid[:,1:],tile[:,:-1]==2)
    assert np.array_equal(l[:,1:,2]==l[:,:-1,2],tile[:,:-1]==1)
    assert np.allclose(score(l),paid.sum(1)-.72-.2*(tile==1).sum(1))

def verify(job):
    seed,phase=job
    p=ROOT/phase/str(seed)
    d=json.loads(p.with_suffix('.json').read_bytes())
    assert d['seed']==seed and d['sha']==digest(p.with_suffix('.npz'))
    with np.load(p.with_suffix('.npz'),allow_pickle=False) as arch:a={k:arch[k] for k in arch.files}
    out={'seed':seed,'states':0,'probes':0,'restarts':0,'cpu':d['total'],'rss':d['rss']}
    for k,x in a.items():
        if k.endswith('_probe'):
            out['probes']+=1
            verifylog(x)
            assert abs(d['measures'][k[:-6]]-score(x).mean())<1.e-10
        if k.endswith('_state'):
            out['states']+=1
            assert np.isfinite(x).all()
        if k.endswith('_log'):verifylog(x)
        if k.endswith('_z'):
            assert np.allclose(x[:,:,:4].sum(2),1) and (x[:,:,:4]>=0).all()
            _,tile,paid=unpack(a[k[:-2]+'_log'][:20])
            assert np.allclose(x[:,:,4]+x[:,:,5],paid-.03-.2*(tile==1),atol=3e-7)
    tr,te,c,t=streams(seed)
    assert np.array_equal(tr,a['train']) and np.array_equal(te,a['test'])
    for size,prefix in [(16,''),(32,'wide_')]:
        for name in ['base','primary','route']:
            key=prefix+name
            m=(a[key+'_0_state'].copy(),a[prefix+'cells'],a[prefix+'mask'])
            assert guard(m)==d['hashes'][key+'_0A']
            l,z,sec=run(m,tr[240:480],c[240:480],1,ARMS[name])
            assert np.array_equal(l,a[key+'_1_log']) and np.array_equal(m[0],a[key+'_1_state'])
            assert np.array_equal(z[:20].astype('f4'),a[key+'_1_z'])
            assert guard(m)==d['hashes'][key+'_1B']
            for i,k in enumerate('AB'):
                l,z,sec=run(clone(m),te,t,i,ARMS[name],False)
                assert np.array_equal(l,a[key+'_1'+k+'_probe'])
            out['restarts']+=1
    for name in ('base','primary'):
        ref=ROOT/('original' if phase=='final' else 'refdev')/f'{seed}-{name}'
        b=json.loads(ref.with_suffix('.json').read_bytes())
        assert b['sha']==digest(ref.with_suffix('.pklz'))
        py=pickle.loads(zlib.decompress(ref.with_suffix('.pklz').read_bytes()))
        out[name+'_cpu']=b['cpu'];out[name+'_rss']=b['rss']
        for stage in range(4):
            agent,l=py[stage]
            verifylog(l)
            key=f'{name}_{stage}'
            out[key+'_mismatch']=int(np.sum(l[:,:,1]%4!=a[key+'_log'][:,:,1]%4))
            out[key+'_bank_error']=float(np.max(abs(a[key+'_state'][H:-11]-agent.bank.ravel())))
            for i,k in enumerate('AB'):
                y=py[stage,i]
                verifylog(y)
                assert abs(score(y).mean()-b[f'r{stage}{i}'])<1.e-10
                out[key+k+'_diff']=b[f'r{stage}{i}']-d['measures'][key+k]
                out[key+k+'_probe_disagreements']=int(np.sum(y[:,:,1]%4!=a[key+k+'_probe'][:,:,1]%4))
        for k,i in [('delay_acq',0),('delay',2),('delay_new',3)]:
            assert py['delay'][1][i,:,3].mean()==b[k]
    if seed%25==0:
        raw,copy=collect(seed)
        assert a.keys()==raw.keys()
        for k in a:assert np.array_equal(raw[k],a[k]),k
        assert copy['measures']==d['measures'] and copy['diag']==d['diag']
        out['rerun']=1
    else:out['rerun']=0
    return out

if __name__=='__main__':
    phase=sys.argv[1]
    check()
    seeds=DEV if phase=='dev' else FINAL
    with ProcessPoolExecutor(4) as pool:
        results=list(pool.map(verify,[(s,phase) for s in seeds]))
    with (ROOT/f'{phase}-verification.csv').open('w') as f:
        writer=csv.DictWriter(f,fieldnames=results[0].keys())
        writer.writeheader();writer.writerows(results)
    for k in results[0]:
        if k=='seed':continue
        x=np.array([r[k] for r in results])
        print(k,'sum',x.sum(),'maxAbs',np.abs(x).max(),'nonzero',np.count_nonzero(abs(x)>1e-10))
