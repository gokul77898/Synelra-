"""Exploratory controls for inference versus storage, reward credit and static width.
No additional confirmatory tests. Does not change the original binaries or scores.
"""
from reuse_verify import *
import tempfile
def shuffle_build():
    # Feed back a random ordering of the last completed episode's actual rewards.
    # Withhold learning during the initial episode. Observation learning is retained.
    src=Path('experiments/reuse.c').read_text()
    def sub(a,b):
        nonlocal src
        assert src.count(a)==1
        src=src.replace(a,b)
    sub('int trial(', 'int shuffled(const uint8_t *ixs,double *feedback,')
    sub('double r=pending-.03-.2*(tile==1),delta=r-pred;', '''double r=pending-.03-.2*(tile==1);
            feedback[ix]=r;
            double delta=e?feedback[24*(e-1)+ixs[ix]]-pred:0;''')
    with tempfile.TemporaryDirectory() as td:
        f=Path(td)/'credit.c';f.write_text(src)
        subprocess.run(['clang','-std=c11','-Wall','-O3','-ffp-contract=off','-Iexperiments',
                        *(['-dynamiclib'] if sys.platform=='darwin' else ['-shared','-fPIC']),
                        str(f),'-o',str(DLL.with_name('reuse_shuffled'+LIB.suffix)),'-lm'],check=True)
def investigate(seed):
    a,d=read(seed,'final');ss=replay(a,seed);rs=a['perms']
    out=dict(seed=seed);raw={}
    rng=np.random.default_rng([seed,24098])
    randomizer=rng.random((240,24)).argsort(axis=1).astype('u1')
    s=fresh(seed,'reuse')
    f=ct.CDLL(str(DLL.with_name('reuse_shuffled'+LIB.suffix).resolve())).shuffled
    f.argtypes=[ct.c_void_p]*3+[ct.c_int]*3+[ct.c_void_p]*7
    f.restype=ct.c_int
    log=np.empty((240,24,4),'u1');feedback=np.empty((240,24))
    mass=np.zeros(16);maps=np.tile(rs[0],(240,24,1))
    assert f(randomizer.ctypes.data,feedback.ctypes.data,s.ctypes.data,240,1,0,CELLS.ctypes.data,
        ss[0].ctypes.data,maps.ctypes.data,ss[2].ctypes.data,log.ctypes.data,None,mass.ctypes.data)==0
    assert abs(ret(log)-feedback.sum(1).mean())<1e-10
    raw.update(shuffled=log,credit=randomizer,shuffled_state=s)
    # Separate unused held panel for the additional probes.
    for name,source in [('one',a['reuse_t1_state']),('shuffled',s),('complete',a['reuse_t24_state']),
                        ('cold',fresh(seed,'reuse'))]:
        l=[]
        for j,r in enumerate(rs):
            m=source.copy();neutral(m)
            l.append(play(m,'reuse',ss,r,24,24)[0])
        raw[name+'_logs']=np.stack(l)
        returns=np.array(list(map(ret,l)))
        out[name+'_seen']=returns[0];out[name+'_others']=returns[1:].mean()
        out[name+'_positive']=sum(returns[1:]>0)
        out[name+'_early']=np.mean([ret(e[:1]) for e in l[1:]])
        out[name+'_late']=np.mean([ret(e[-12:]) for e in l[1:]])
    # Repeatedly clear all context between episodes. Same layouts, clocks, same immutable controller.
    l=[]
    for r in rs:
        m=a['reuse_t24_state'].copy();neutral(m)
        l.append(np.vstack([play(m.copy(),'reuse',ss,r,24+e,1)[0] for e in range(24)]))
    raw['every_reset']=np.stack(l)
    assert np.array_equal(raw['every_reset'][:,0],raw['complete_logs'][:,0])
    out['reset_each']=np.mean([ret(e) for e in l[1:]])
    for width in (2,4,6,8):
        m=fresh(seed,f'fixed{width}')
        for j in range(8):
            tag=f'width{width}_block{j+1}'
            raw[tag]=play(m,'protected8',ss,rs[j],240*j,240,True)[0]
            raw[tag+'_state']=m.copy()
            if width==8:assert np.array_equal(m,a[f'protected8_t{j+1}_state'])
            if j+1 in (4,6,8):
                logs=[play(m.copy(),'protected8',ss,r,0,24)[0] for r in rs[:j+1]]
                raw[tag+'_logs']=np.stack(logs)
                values=[ret(l) for l in logs]
                out[tag+'_mean']=np.mean(values);out[tag+'_joint']=int(min(values)>0)
    p=OUT/'extra'/f'{seed}.zst'
    buf=io.BytesIO();np.savez(buf,**raw)
    with p.open('xb') as f:f.write(zstd.compress(buf.getvalue(),level=5))
    out['sha']=digest(p)
    return out
if __name__=='__main__':
    registration()
    (OUT/'extra').mkdir()
    shuffle_build()
    with ProcessPoolExecutor(3) as pool:rows=list(pool.map(investigate,FINAL))
    with (OUT/'exploratory.csv').open('x') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    for key in list(rows[0])[1:-1]:
        x=np.array([r[key] for r in rows])
        print(key,np.mean(x))
