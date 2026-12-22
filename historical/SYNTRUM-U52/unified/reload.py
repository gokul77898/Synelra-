"""Read-only replication and examiner checks. No dependency on hidden controller state."""
from unified.study import *
def load(phase,s):
    p=ROOT/phase/str(s);d=json.loads(p.with_suffix('.json').read_bytes());b=p.with_suffix('.zst').read_bytes()
    assert s==d['seed'] and digest(b)==d['raw_sha']
    return d,np.load(io.BytesIO(zstd.decompress(b)),allow_pickle=False)
def tests(s,deep=False):
    ds,solo=load('solo',s);d,m=load('main',s)
    w,p=network(s);W=lib().state(2);L=lib().state(1)
    assert np.array_equal(p,m['projection']) and np.array_equal(w,m['initial'])
    assert np.array_equal(m['test_stim'],solo['test_stim'])
    q=m['test_q'];rows=m['test_rows'];stim=m['test_stim']
    te=mix(s,cat([tape(s,k,96,405,2) for k in ids]),95)
    assert all(np.array_equal(z,a) for z,a in zip(te,[q,rows,stim]))
    hashes=[];traces=0
    def check(r,a,key,w,t=te,arm='full'):
        nonlocal traces
        before=guard(w,p)
        copied=w.copy()
        log,_,z,_=run((copied,p),t,False,arm,trace=key+'_neural' in a.files)
        assert r['audit'][key][0]==before==r['audit'][key][1]==guard(copied,p)
        assert np.array_equal(a[key+'_log'],compact(t,log)),(s,key)
        if z is not None:
            assert np.array_equal(z,a[key+'_neural']);traces+=1
        for task in np.unique(t[0]):
            assert r['v'][key+'_'+dv.TASKS[task]]==scores(t,log,[task])[0]
        hashes.append(before)
    for j,k in enumerate(ids):
        check(ds,solo,'solo'+TASKS[j],solo['learn'+TASKS[j]+'_state'],pick(te,q==k))
    for a in ['full','fixed','no_time','no_recurrence','no_prediction','blind','lagged']:
        check(d,m,a,m['train'+a+'_state'],te,'full' if a=='lagged' else a)
    last=guard(w,p)
    for j in range(6):
        key='block'+str(j)
        assert last==d['audit'][key][0]
        last=d['audit'][key][1]
        check(d,m,'after'+str(j),m[key+'_state'])
    check(d,m,'blocked',m['block5_state'])
    nw=m['trainfull_state']
    for k,ix in [('top',m['common'][:1]),('top32',m['common']),('match',m['match'][:1]),('match32',m['match']),('births',m['born'])]:
        tmp=nw.copy();tmp[ix]=0;check(d,m,k,tmp)
    for k in [4,7]:
        a=dv.TASKS[k];t=tape(s,k,128,421,2)
        for name,base in [('prior',nw),('fresh',w),('other',m['unrelated_state'])]:
            assert d['audit'][name+'48train'+a][0]==guard(base,p)
            for n in (48,240,1200):
                key=name+str(n);check(d,m,key+a,m[key+'train'+a+'_state'],t)
    # Counterfactual inspection. The same first observation and random clocks
    # must give identical motor distributions even if the private map changes.
    for task in ids:
        i=int(np.flatnonzero(q==task)[0]);t=pick(te,slice(i,i+1))
        g=run((nw.copy(),p),t,trace=True)[2]
        u=tuple(x.copy() for x in t);u[1][:,80:84]=(u[1][:,80:84]+1)%4
        z=run((nw.copy(),p),u,trace=True)[2]
        assert np.array_equal(g[0,0,:76],z[0,0,:76])
    assert len(m['born'])>0 and np.any(nw[m['born']]!=0)
    assert np.count_nonzero(nw[W:2*W])==3606
    assert np.any(nw[:W]>w[:W]) and np.any(nw[:W]<w[:W])
    if deep:
        tr,_=data(s);t=mix(s,cat(tr),0)
        for key in ['full','fixed']:
            wc=w.copy();log=run((wc,p),t,True,key)[0]
            assert np.array_equal(wc,m['train'+key+'_state']) and np.array_equal(compact(t,log),m['train'+key+'_log'])
        for j,i in enumerate(m['order']):
            l=run((w,p),tr[i],True)[0]
            assert np.array_equal(w,m['block'+str(j)+'_state'])
    m.close();solo.close()
    return dict(seed=s,probes=len(hashes),traces=traces,hidden_checks=len(ids),deep=deep)
if __name__=='__main__':
    checklock();results=[]
    for s in range(292000,292100):
        p=ROOT/'main'/f'{s}.json'
        deadline=time.monotonic()+300
        while not p.exists() and time.monotonic()<deadline:time.sleep(2)
        results.append(tests(s,s in (292000,292049,292099)))
        print(results[-1],flush=True)
    (ROOT/'reloaded.json').write_text(json.dumps(results))
