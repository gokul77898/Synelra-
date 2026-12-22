"""Independent archive readback, restart checks and simulator comparison."""
from experiments.reuse import *
from experiments.reuse_ref import pickle,zlib
import csv

def read(seed,phase):
    p=OUT/phase/str(seed)
    meta=json.loads(p.with_suffix('.json').read_bytes())
    assert meta['seed']==seed
    if phase in ('reference','refdev'):
        blob=p.with_suffix('.pklz')
        assert digest(blob)==meta['sha']
        return pickle.loads(zlib.decompress(blob.read_bytes())),meta
    blob=p.with_suffix('.zst')
    assert digest(blob)==meta['sha']
    with np.load(io.BytesIO(zstd.decompress(blob.read_bytes())),allow_pickle=False) as f:
        return {k:f[k] for k in f.files},meta

def ret(l):
    packed=l[:,:,1]
    tile=(packed//4)%4;paid=packed//16
    assert tile.max()<3 and l[:,:,0].max()<81 and paid.max()<2
    assert np.array_equal(paid[:,1:],tile[:,:-1]==2) and not paid[:,0].any()
    assert np.array_equal(l[:,1:,2]==l[:,:-1,2],tile[:,:-1]==1)
    return float(np.mean(paid.sum(1)-.20*(tile==1).sum(1)-.72))

def replay(a,seed):
    tr,te=a['train'],a['test']
    c=Retrieval(seed).noise.standard_exponential((5760,24,4))
    t=np.random.default_rng([seed,24003]).standard_exponential((96,24,4))
    return tr,te,c,t,np.random.default_rng([seed,24004]).random((5760,24))

def verify(pair):
    phase,seed=pair
    a,d=read(seed,phase)
    v=d['values'];training=checks=0;totals=[0,0];scores={}
    assert np.array_equal(order(seed),a['perms']) and np.unique(a['perms'],axis=0).shape==(24,4)
    assert {x[:50].tobytes() for x in a['train']}.isdisjoint(x[:50].tobytes() for x in a['test'])
    assert len(set(x[:50].tobytes() for x in a['test'][:24]))==24
    for tag,rec in d['audit'].items():
        log=a[tag+'_log'];scores[tag]=ret(log)
        key=tag+'_state'
        totals[int(key in a)]+=log.shape[0]*24
        if key in a:
            s=a[key];training+=1
            assert rec[1]==sha(s) and np.isfinite(s).all()
            if len(s)==280:
                assert np.all((s[166:214]==1)|(s[166:214]==0))
                assert np.all(s[118:166][s[166:214]==0]==0)
                assert np.allclose(s[262:278].reshape(4,4).sum(1),1)
            else:assert 2<=s[0]<=8 and s[MASK:1240].sum()==30*s[0]
        else:
            checks+=1;assert rec[0]==rec[1]
    assert totals==d['totals']
    for arm in (*ARMS,'equal'):
        for k in STAGES:
            tag=f'{arm}_{k}'
            r=np.array([scores[tag+f'r{j}'] for j in range(k)])
            assert abs(v[tag+'_mean']-r.mean())<1.e-10
            assert v[tag+'_joint']==(min(r)>0) and v[tag+'_retained']==sum(r>0)
            assert v[f'equal_{k}_params']==v[f'reuse_{k}_params']
            assert v[f'open_{k}_work']==v[f'reuse_{k}_work']==v[f'fixed4_{k}_work']
    ss=replay(a,seed)
    out=dict(seed=seed,checks=checks,states=training,train=totals[1],frozen=totals[0],cpu=d['seconds'],rss=d['rss'])
    for arm in ('reuse','adaptive','open'):
        for k in (8,24):
            m=a[f'{arm}_t{k-1}_state'].copy()
            l,z,_,_=play(m,arm,ss,a['perms'][k-1],240*(k-1),240,True,True)
            assert np.array_equal(l,a[f'{arm}_t{k}_log']) and np.array_equal(m,a[f'{arm}_t{k}_state'])
            if k==8 and arm=='reuse':assert np.array_equal(z,a['reuse_t8_trace'])
            for j in range(k):
                l=play(m.copy(),arm,ss,a['perms'][j],0,24)[0]
                assert np.array_equal(l,a[f'{arm}_{k}r{j}_log'])
    for k in (8,24):
        for mode in ('nopool','nolocal','uniform','zeropred','zeroactor'):
            out[f'{k}_{mode}_changes']=sum(np.count_nonzero(a[f'reuse_{k}r{j}_log'][:,:,1]%4!=
                a[f'reuse_{k}_{mode}r{j}_log'][:,:,1]%4) for j in range(k))
    for k in range(1,25):
        tag=f'reuse_t{k}'
        s=a[tag+'_state'];oldm=a[f'reuse_t{k-1}_state'] if k>1 else fresh(seed,'reuse')
        assert (s[166:214]>=oldm[166:214]).all()
        assert (s[166:214]-oldm[166:214]).sum()==a[tag+'_log'][:,:,3].sum()
        assert np.array_equal(s[166:214]>0,s[214:262]>=25)
    return out
def refverify(pair):
    phase,seed=pair
    a,d=read(seed,phase)
    y,p=read(seed,'refdev' if phase=='dev' else 'reference')
    out=dict(seed=seed,cpu=p['seconds'],rss=p['rss'])
    for arm in ('reuse','adaptive'):
        for k in (2,4,6,8,24):
            key=f'{arm}_{k}'
            if key+'_state' not in y:
                for m in ['mean','gap','joint','mismatch','train_diff','test_diff']:out[key+'_'+m]=np.nan
                continue
            returns=[ret(y[key+f'r{j}']) for j in range(k)]
            avg=np.mean(returns)
            assert abs(p['values'][key+'_mean']-avg)<1.e-10
            out[key+'_mean']=avg
            out[key+'_gap']=avg-d['values'][key+'_mean']
            out[key+'_joint']=int(min(returns)>0)
            out[key+'_mismatch']=int(out[key+'_joint']!=d['values'][key+'_joint'])
            def different(tag):return np.count_nonzero(a[tag+'_log'][:,:,1]%4!=y[tag][:,:,1]%4)
            out[key+'_train_diff']=sum(different(arm+f'_t{j+1}') for j in range(k))
            out[key+'_test_diff']=sum(different(key+f'r{j}') for j in range(k))
        assert y[arm+'_delay'][1][2,:,3].mean()==p['values'][arm+'_old']
    return out

def report(phase,ref):
    seeds=DEV if phase=='dev' else FINAL
    with ProcessPoolExecutor(3) as pool:
        rows=list(pool.map(refverify if ref else verify,[(phase,s) for s in seeds]))
    tag=phase+('-python' if ref else '-native')
    with (OUT/f'{tag}-verify.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    for name in list(rows[0])[1:]:
        x=np.array([r[name] for r in rows]);x=x[np.isfinite(x)]
        if not len(x):continue
        print(name,len(x),round(float(x.sum()),6),round(float(x.mean()),6),round(float(abs(x).max()),6),sum(abs(x)>1e-9))
if __name__=='__main__':
    registration()
    report(sys.argv[1],sys.argv[2]=='reference')
