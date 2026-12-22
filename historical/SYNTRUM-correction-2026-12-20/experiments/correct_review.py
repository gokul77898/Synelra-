"""Read the saved evidence. Reconstruct branch measurements and seed-level inference."""
import csv, json, time, io, zlib, pickle
from concurrent.futures import ProcessPoolExecutor
from collections import Counter
from hashlib import sha256
import numpy as np
from experiments.correct_trial import (ROOT, SEEDS, ARMS, HORIZONS, rollout, sample, branches,
    DOSE, BLOCKS, REPS, unpack, guard, rules, RULES, metrics, write, lock)
from experiments.correct_precision import read, summarize
from experiments.correct_predict import read_model,predict
from experiments.motor_trial import train

def check_case(job):
    phase,seed,arm=job
    d,meta=read(phase,seed,arm)
    assert d['arm']==arm==meta['arm'] and d['seed']==seed==meta['seed']
    hist=Counter(); layouts=[]; rows=[]; details=[]
    assert len(d['events'])==10
    if seed%25==0:
        parents,logs=train(seed,arm)
        for a,b in zip(logs,d['training'],strict=True): np.testing.assert_array_equal(a,b)
        assert guard(d['terminal'])==guard(parents[-1])
        hist['live_training_replays']+=1
    for idx,e in enumerate(d['events']):
        assert e['event']==idx
        layouts.extend(e['layouts'])
        brain=e['pre']
        assert brain.steps==24*24+(e['stage']-1)*384+e['ep']*24+e['t']
        assert brain.contacts.sum()==30 and brain.contacts[e['index'][1:]]
        episode=d['training'][e['stage']][e['ep'],e['t']]
        assert episode['action']==brain.motor.argmax() and episode['reward']==e['reward']
        assert tuple(episode['next'])==e['world_after'].obs()
        assert episode['prediction']==brain.predicted_reward
        hist['single_contact_opportunities']+=1
        variants=branches(e)
        assert [guard(b) for b in variants]==e['checks']
        hist['dose_hashes']+=len(variants)
        ix=e['index']; step=variants[2].bank[ix]-variants[0].bank[ix]
        assert variants[0].bank[ix]==brain.bank[ix] and variants[1].bank[ix]==brain.bank[ix]+.5*step
        assert e['local'].fields(brain,ix,step,e['reward'])==e['features']
        hist['zero_step']+=int(step==0)
        hist['surprise_fallback']+=int(idx%2==1 and e['features']['x_absdelta']<.35)
        tr=unpack(e)
        assert tr.shape==(len(rules(e)),3,BLOCKS,REPS,100,2)
        if seed%25==0:
            rollout(seed,e)
            np.testing.assert_array_equal(tr,unpack(e))
            hist['full_rollout_events_replayed']+=1
        hist['frozen_decisions']+=tr[...,1].size
        # Infer movement and reward from recorded inputs independently of scoring.
        cmd=tr[...,1]%4
        obs=tr[...,0]
        assert obs.max()<81 and tr[...,1].max()<16
        for j,k in enumerate(rules(e)):
            lut=3**np.asarray(RULES[k],dtype='u1')
            tile=obs[j]//lut[cmd[j]]%3
            assert np.array_equal(tile==1,(tr[j,...,1]&4)>0)
            paid=np.roll(tile==2,1,axis=-1)
            paid[...,::24]=False
            assert np.array_equal(paid,(tr[j,...,1]&8)>0)
        for m in metrics(seed,arm,e):
            h=m['horizon']
            ch=np.any(cmd[:,2,...,:h]!=cmd[:,0,...,:h],axis=-1)
            half=np.any(cmd[:,1,...,:h]!=cmd[:,0,...,:h],axis=-1)
            reward=((tr[...,1]>>3)-.03-.2*((tr[...,1]>>2)&1))[...,:h]
            means=reward.sum(-1).mean((2,3))
            for j,name in enumerate(('off','half','full')):
                assert abs(means[0,j]-m[name+'_now'])<1.e-11
                assert abs(means[1:,j].mean()-m[name+'_old'])<1.e-11
            rows.append(m)
            details.append(dict(div_current=ch[0].mean(),div_previous=ch[1:].mean(),
                                half_div_current=half[0].mean(),half_div_previous=half[1:].mean()))
    hist['training_decisions']=sum(log.size for log in d['training'])
    return meta,hist,layouts,d['starts'],rows,details

def report(rows):
    seeds=SEEDS['test']
    rng=np.random.default_rng(1738421)
    n=len(seeds)
    boot=rng.multinomial(n,np.ones(n)/n,size=20000)/n
    flips=2.*rng.integers(2,size=(50000,n),dtype='i1')-1
    tests={}; summary={}
    for h in HORIZONS:
        for sub in ('all','importance','ewc','uniform','surprise'):
            use=[r for r in rows if r['horizon']==h and sub in ('all',r['arm'],r['sample'])]
            assert [a['seed'] for a in use]==np.repeat(list(seeds),len(use)//n).tolist()
            key=lambda col:np.array([r[col] for r in use])
            z={s:key(s) for s in ('current','previous','half_current','half_previous',
                'div_current','div_previous','half_div_current','half_div_previous',
                'changed_current','changed_previous','off_now','off_old','full_now','full_old','half_now','half_old')}
            for name in ('label','strict_label','half_label'):
                for k in range(1,6): z[name+str(k)]=key(name)==k
            z['split_repeat']=(key('strict_label')!=5)
            z['split_mismatch']=(key('split1')!=key('split2'))&(key('split1')!=5)&(key('split2')!=5)
            arr=np.stack(list(z.values()),axis=1).reshape(n,-1,len(z)).mean(axis=1)
            lo,hi=np.quantile(boot@arr,[.025,.975],axis=0)
            metrics_out={}
            for j,name in enumerate(z):
                a=arr[:,j]
                result=dict(mean=float(a.mean()),lo=float(lo[j]),hi=float(hi[j]))
                if sub=='all' and name in ('current','previous','half_current','half_previous'):
                    p=(1+(abs(flips@a)>=abs(a.sum())-1.e-10).sum())/50001
                    tests[str(h)+'_'+name]=dict(**result,p=float(p),dz=float(a.mean()/a.std(ddof=1)))
                metrics_out[name]=result
            summary[str(h)+'_'+sub]=dict(n=len(use),**metrics_out)
    assert len(tests)==12
    running=0.
    for j,t in enumerate(sorted(tests.values(),key=lambda z:z['p'])):
        running=max(running,min(1.,(len(tests)-j)*t['p']))
        t['holm']=running
    return dict(tests=tests,summary=summary)

def verify():
    for name in ['validation','causal','prediction']: lock(name)
    start=time.monotonic()
    archive={}; held={}; allout={}
    for phase in ('fit','test'):
        stats=[]; seen=[]; training=[]; hist=Counter(); source=[]; results=[]
        jobs=[(phase,s,a) for s in SEEDS[phase] for a in ARMS]
        with ProcessPoolExecutor(max_workers=5) as pool:
            for meta,c,layouts,starts,rows,extra in pool.map(check_case,jobs):
                stats.append(meta); hist.update(c)
                source+=rows
                results.extend(dict(**r,**x) for r,x in zip(rows,extra,strict=True))
                if meta['arm']==ARMS[0]:
                    seen.extend(layouts)
                    training.extend(starts)
                else:
                    assert seen[-len(layouts):]==layouts and training[-len(starts):]==starts
        held[phase]=set(seen)
        assert not held[phase].intersection(training)
        data=io.StringIO()
        writer=csv.DictWriter(data,fieldnames=list(source[0]))
        writer.writeheader(); writer.writerows(source)
        assert data.getvalue().encode()==(ROOT/phase/'events.csv').read_bytes()
        hist['all_csv_rows_reconstructed']=len(source)
        allout[phase]=dict(counts=dict(hist),training_layouts=len(training),unique_training=len(set(training)),
            held_layouts=len(seen),unique_held=len(held[phase]),train_overlap=0,
            seconds_cpu=sum(z['cpu'] for z in stats),max_rss=max(z['rss_mib'] for z in stats),
            size=sum(z['size'] for z in stats),archives=stats)
        print(phase,hist,flush=True)
        if phase=='test':
            with (ROOT/'test/prediction/predictions.csv').open() as f:
                choices={(r['seed'],r['arm'],r['event'],r['horizon']):r for r in csv.DictReader(f)}
            model,_=read_model('fit')
            for h in HORIZONS:
                sel=[r for r in source if r['horizon']==h]
                preds,cont=predict(sel,model[str(h)])
                for i,r in enumerate(sel):
                    q=choices[tuple(str(r[k]) for k in ('seed','arm','event','horizon'))]
                    for name in preds:
                        for method in ('local','majority','simple'):
                            assert preds[name][method][i]==int(q[name+'_'+method])
            assert len(choices)==len(source)
            allout['prediction_rows_recomputed']=len(choices)
            out=report(results)
            if (ROOT/'effects.json').exists():
                assert json.loads((ROOT/'effects.json').read_bytes())==out
            else:
                write(ROOT/'effects.json',json.dumps(out,indent=1,allow_nan=False).encode())
    allout['shared_held_fingerprints']=len(held['fit']&held['test'])
    content=(ROOT/'precision.pklz').read_bytes()
    saved=json.loads((ROOT/'precision.json').read_bytes())
    assert sha256(content).hexdigest()==saved.pop('sha256')
    records=pickle.loads(zlib.decompress(content))
    assert json.loads(json.dumps(summarize(records)))==saved
    allout['precision_decisions']=0
    for r in records:
        v=r['scores'][:,1,...,-1]-r['scores'][:,0,...,-1]
        assert v[0].mean()/5==r['current'] and v[1:].mean()/5==r['previous']
        allout['precision_decisions']+=v.size*2*100
    allout['seconds']=time.monotonic()-start
    allout['passed']=True
    return allout

if __name__=='__main__':
    result=verify()
    print('OK',result['shared_held_fingerprints'],result['seconds'])
    if not (ROOT/'verified.json').exists():
        write(ROOT/'verified.json',json.dumps(result,indent=1).encode())
