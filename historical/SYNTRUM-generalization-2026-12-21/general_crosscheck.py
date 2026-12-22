"""Additional Python verification after the preregistered tests. No model changes."""
from experiments.general_reference import *
import csv

def cross(seed):
    start=time.process_time()
    ps,durations=structure(seed)
    path=ROOT/'final'/str(seed)
    native=json.loads(path.with_suffix('.json').read_bytes())
    assert digest(path.with_suffix('.npz'))==native['sha']
    x=native['values']
    data={};out={'seed':seed}
    with np.load(path.with_suffix('.npz'),allow_pickle=False) as raw:
        if seed%100<20:
            p=ROOT/'reference'/str(seed)
            assert digest(p.with_suffix('.pklz'))==json.loads(p.with_suffix('.json').read_bytes())['sha']
            old=pickle.loads(zlib.decompress(p.with_suffix('.pklz').read_bytes()))
            data.update({k:v for k,v in old.items() if str(k).startswith('multi')})
        else:
            b=Persistence(seed);start_ep=0
            for i,n in enumerate(durations[:3]):
                end=start_ep+int(n)
                data[f'multi_train{i}']=np.stack([episode(b,seed,j,ps[i],False) for j in range(start_ep,end)])
                start_ep=end
            data['multi_state']=b
            for i in range(3):
                m=deepcopy(b);m.training=False;m.noise=np.random.default_rng([seed,22003])
                h=frozen_hash(m)
                data[f'multi_test{i}']=np.stack([episode(m,seed,j,ps[i],True,h) for j in range(24)])
        scores=[]
        for i in range(3):
            train=data[f'multi_train{i}'];test=data[f'multi_test{i}']
            scores.append(score(test).mean())
            out[f'training_diff{i}']=int(np.count_nonzero(train[:,:,1]%4!=raw[f'train{i+1}_log'][:,:,1]%4))
            out[f'test_diff{i}']=int(np.count_nonzero(test[:,:,1]%4!=raw[f'k3_r{i}_log'][:,:,1]%4))
        out.update(k3=np.mean(scores),joint=int(min(scores)>0),third=scores[2],
                   macro_gap=np.mean(scores)-x['k3_mean'])
        b=EpisodeLocal(seed)
        for i,rule in enumerate((A,B)):
            data[f'local_train{i}']=np.stack([episode(b,seed,j,rule,False) for j in range(240*i,240*i+240)])
        data['local_state']=deepcopy(b)
        b.training=False;b.noise=np.random.default_rng([seed,22003]);h=frozen_hash(b)
        for i,rule in enumerate((A,B)):
            l=np.stack([episode(b,seed,j,rule,True,h) for j in range(i*240,i*240+240)])
            data[f'local_test{i}']=l;out[f'local{i}']=score(l).mean()
            out[f'local_diff{i}']=int(np.count_nonzero(l[:,:,1]%4!=raw['local_'+'AB'[i]+'_log'][:,:,1]%4))
        assert h==frozen_hash(b)
        data.update(before=h,after=frozen_hash(b))
    q=ROOT/'extra'/f'{seed}.pklz'
    with q.open('xb') as f:f.write(zlib.compress(pickle.dumps(data,5),3))
    out['cpu']=time.process_time()-start;out['sha']=digest(q)
    return out

if __name__=='__main__':
    lock()
    (ROOT/'extra').mkdir()
    tic=time.monotonic()
    with ProcessPoolExecutor(5) as pool:rows=list(pool.map(cross,FINAL))
    print('wall',time.monotonic()-tic)
    with (ROOT/'extra.csv').open('x') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0])
        writer.writeheader();writer.writerows(rows)
    for key in list(rows[0])[1:-1]:
        a=np.array([x[key] for x in rows])
        print(key,'mean',a.mean(),'nonzero',np.sum(np.abs(a)>1.e-10))
