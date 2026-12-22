"""Descriptive diagnostics only. No tuning, inferential changes or exclusions."""
from experiments.general import *
import csv,zlib,pickle
def details():
    rows=[]
    for seed in FINAL:
        path=ROOT/'final'/str(seed)
        d=json.loads(path.with_suffix('.json').read_bytes());x=d['values']
        py=ROOT/'reference'/str(seed)
        ref=json.loads(py.with_suffix('.json').read_bytes())
        assert d['sha']==digest(path.with_suffix('.npz')) and ref['sha']==digest(py.with_suffix('.pklz'))
        q=pickle.loads(zlib.decompress(py.with_suffix('.pklz').read_bytes()))
        y=dict(seed=seed,cpu=d['seconds'],refcpu=ref['seconds'],rss=d['rss'],refrss=ref['rss'])
        with np.load(path.with_suffix('.npz'),allow_pickle=False) as raw:
            prev={}
            for j,w in enumerate(raw['test']):
                key=w[:50].tobytes()
                if key in prev:print('repeated held layout',seed,prev[key],j,'same spawn stream',np.array_equal(raw['test'][prev[key]],w))
                prev[key]=j
            for i in range(2):
                for k,tag in [('train',f'lock_learn{i}_log'),('frozen','frozen_'+'AB'[i]+'_log')]:
                    assert np.array_equal(q[k+str(i)],raw[tag][:,:,:3])
            if seed%100<20:
                y['py3']=np.mean([ref['values'][f'k3_{i}'] for i in range(3)])
                y['native3']=x['k3_mean']
                y['third_test_mismatch']=sum(np.count_nonzero(raw[f'k3_r{i}_log'][:,:,1]%4!=q[f'multi_test{i}'][:,:,1]%4) for i in range(3))
            y['solo3']=x['solo3']
            y['third']=x['first3']
            y['third_forced']=x['k3_r2_path'+str(int(x['k3_r2_cal1']>x['k3_r2_cal0']))]
            y['third_both_fail']=int(max(x['k3_r2_path0'],x['k3_r2_path1'])<=0)
            y['third_solo_success']=int(y['solo3']>0)
            y['third_success']=int(y['third']>0)
            y['old_loss']=.5*sum(x[f'k2_r{i}']-x[f'k3_r{i}'] for i in range(2))
            y['old_mean']=.5*(x['k3_r0']+x['k3_r1'])
            y['dwell_changes']=np.count_nonzero(np.diff(raw['switches'].reshape(-1,4)[:,0])!=0)
        rows.append(y)
    with (ROOT/'exploratory.csv').open('w') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0])
        writer.writeheader();writer.writerows(rows)
    for k in list(rows[0])[1:]:
        a=np.array([row[k] for row in rows if k in row])
        print(k,a.size,a.mean(),a.sum(),a.max())
    print('third comparison max return difference',max(abs(r['py3']-r['native3']) for r in rows if 'py3' in r))
if __name__=='__main__':details()
