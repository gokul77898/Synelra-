"""Independent readback and command comparison. Load only trusted local Python archives."""
from experiments.general import *
import pickle,zlib,csv

def inspect_one(job):
    phase,seed=job
    path=ROOT/phase/str(seed)
    ref=ROOT/('reference' if phase=='final' else 'refdev')/str(seed)
    d=json.loads(path.with_suffix('.json').read_bytes());r=json.loads(ref.with_suffix('.json').read_bytes())
    assert d['seed']==r['seed']==seed and r['before']==r['after']
    assert digest(path.with_suffix('.npz'))==d['sha'] and digest(ref.with_suffix('.pklz'))==r['sha']
    with np.load(path.with_suffix('.npz'),allow_pickle=False) as f:raw={k:f[k] for k in f.files}
    py=pickle.loads(zlib.decompress(ref.with_suffix('.pklz').read_bytes()))
    assert py['before']==py['after']==r['before']
    measures=d['values'];m=fresh(seed,16);m[0][:]=raw['lock_learn1_state']
    parent=guard(m)
    out=dict(seed=seed,frozen=0,trained=0,states=0,checks=0,reruns=0)
    assert np.array_equal(raw['perms'],structure(seed)[0]) and len(np.unique(raw['perms'],axis=0))==8
    assert raw['durations'].min()>=192 and raw['durations'].max()<=288
    te=raw['test']
    assert {x[:50].tobytes() for x in te}.isdisjoint({x[:50].tobytes() for x in raw['train']})
    out['held_duplicates']=len(te)-len({x[:50].tobytes() for x in te})
    for key,x in raw.items():
        if key.endswith('_state'):
            out['states']+=1;assert np.isfinite(x).all()
        if not key.endswith('_log'):continue
        tag=key[:-4]
        a,tile,paid=unpack(x)
        lag=3 if tag.endswith('_delayed') else 1
        assert not paid[:,:lag].any() and np.array_equal(paid[:,lag:],tile[:,:-lag]==2)
        assert (tile<3).all() and np.array_equal(tile[:,:-1]==1,x[:,1:,2]==x[:,:-1,2])
        assert abs(measures[tag]-(paid.sum(1)-.72-.20*(tile==1).sum(1)).mean())<1e-10
        if not tag.endswith('_noisy'):assert np.array_equal(x[:,:,0],x[:,:,3])
        if tag in d['hashes']:
            out['checks']+=1;out['frozen']+=len(x)*24
        else:out['trained']+=len(x)*24
    assert [out['frozen'],out['trained']]==d['steps']
    for key in ARMS:
        for ab in 'AB':
            assert d['hashes'][key+'_'+ab]==parent
    clock=np.random.default_rng([seed,22003]).standard_exponential((480,24,4))
    for j,ab in enumerate('AB'):
        sl=slice(240*j,240*(j+1));tag='frozen_'+ab
        l,z,_=run(m,te[sl],clock[sl],raw['aux'][sl],(A,B)[j])
        assert np.array_equal(l,raw[tag+'_log']) and guard(m)==parent
        assert np.array_equal(z.astype('f4'),raw[tag+'_trace'])
        assert np.allclose(z[:,:,:4].sum(2),1.)
        for train in (True,False):
            label='train' if train else 'frozen'
            x=raw[f'lock_learn{j}_log'] if train else l
            y=py[label+str(j)]
            out[label+ab+'_diff']=np.sum(x[:,:,1]%4!=y[:,:,1]%4)
            out[label+ab+'_gap']=score(x).mean()-score(y).mean()
        assert abs(r['values'][ab]-score(py[f'frozen{j}']).mean())<1.e-12
        for name in ['frozen','original','local','disabled','random','shuffled','fixed0','fixed1']:
            x=raw[f'{name}_{ab}_log'];a,tile,_=unpack(x)
            prev=tile[:,:-1]==1
            out[name+'_'+ab+'_repeat']=np.mean((a[:,1:]==a[:,:-1])[prev]) if prev.any() else np.nan
    for name,control in [('base','local'),('base','off'),('lock','noroute')]:
        for i in [0,1]:
            out[f'{name}_{control}_{i}']=int(np.array_equal(py['delay_'+name][i],py['delay_'+control][i]))
    for name in ['base','lock','off','local','noroute','norec']:
        for j,k in [(0,'acquire'),(2,'retain'),(3,'new')]:
            assert py['delay_'+name][1][j,:,3].mean()==r['values'][name+'_'+k]
    for i in range(3):
        out[f'py_k3_{i}']=r['values'].get(f'k3_{i}',None)
        out[f'native_k3_{i}']=measures[f'k3_r{i}']
    if seed%25==0:
        reproduced,copy=study(seed)
        assert copy['hashes']==d['hashes'] and copy['values']==measures
        assert raw.keys()==reproduced.keys()
        for k,x in raw.items():assert np.array_equal(x,reproduced[k]),k
        out['reruns']=1
    return out

if __name__=='__main__':
    lock();phase=sys.argv[1]
    with ProcessPoolExecutor(4) as pool:
        seq=FINAL if phase=='final' else DEV
        rows=list(pool.map(inspect_one,[(phase,seed) for seed in seq]))
    with (ROOT/(phase+'-verification.csv')).open('w') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
    for k in rows[0]:
        if k=='seed':continue
        a=np.array([x[k] for x in rows if x[k] is not None])
        print(k,'sum',round(float(np.nansum(a)),6),'mean',round(float(np.nanmean(a)),6),
              'nonzero',int(np.count_nonzero(np.abs(a)>1e-10)))
