"""Independent archive readback, restart and original simulator fidelity checks."""
from experiments.expansion import *
from compression import zstd
import io,csv,pickle,zlib

def read(p):
    d=json.loads(p.with_suffix('.json').read_bytes())
    blob=p.with_suffix('.zst')
    assert digest(blob)==d['sha']
    with np.load(io.BytesIO(zstd.decompress(blob.read_bytes())),allow_pickle=False) as f:
        a={k:f[k] for k in f.files}
    return a,d

def ret(l):
    a,tile,paid=unpack(l)
    assert (tile<3).all() and (l[:,:,0]<81).all()
    assert np.array_equal(paid[:,1:],tile[:,:-1]==2) and not paid[:,0].any()
    assert np.array_equal(l[:,1:,2]==l[:,:-1,2],tile[:,:-1]==1)
    return np.mean(paid.sum(1)-.20*(tile==1).sum(1)-.72)

def checkseed(pair):
    phase,seed=pair
    a,d=read(ROOT/phase/str(seed))
    path=ROOT/('reference' if phase=='final' else 'refdev')/str(seed)
    py=json.loads(path.with_suffix('.json').read_bytes())
    assert digest(path.with_suffix('.pklz'))==py['sha']
    y=pickle.loads(zlib.decompress(path.with_suffix('.pklz').read_bytes()))
    assert d['seed']==py['seed']==seed
    totals=[0,0];v=d['values'];scores={};out={'seed':seed,'states':0,'checks':0}
    assert len(np.unique(a['perms'],axis=0))==8 and len(np.unique(a['special'],axis=0))==5
    assert {x[:50].tobytes() for x in a['train']}.isdisjoint({x[:50].tobytes() for x in a['test']})
    out['repeat_layout']=480-len({x[:50].tobytes() for x in a['test']})
    for key,record in d['audit'].items():
        l=a[key+'_log']
        scores[key]=ret(l)
        trained=key+'_state' in a
        totals[int(trained)]+=len(l)*24
        if trained:
            out['states']+=1
            s=a[key+'_state'];assert guard(s)==record[1]
            assert np.isfinite(s).all() and 2<=s[0]<=8
            mask=s[MASK:1240].reshape(8,48);w=s[MOTOR:MASK].reshape(8,48)
            assert np.all((mask==1)|(mask==0)) and np.all(w[mask==0]==0)
            assert np.all(mask.sum(1)==30*(np.arange(8)<s[0]))
        else:
            out['checks']+=1
            assert record[0]==record[1]
    assert totals==d['totals']
    out['train'],out['frozen']=totals[1],totals[0]
    for prefix,arms,stages in [('',FIXED+CONTROL,WIDTHS),('seq_',SEQUENCE_ARMS,range(1,10))]:
        for arm in arms:
            for k in stages:
                key=f'{prefix}{arm}_k{k}'
                n=len(set(SEQUENCE[:k])) if prefix else k
                r=[scores[key+f'r{i}'] for i in range(n)]
                assert abs(v[key+'_mean']-np.mean(r))<1.e-10
                assert v[key+'_retained']==np.sum(np.array(r)>0)
                assert v[key+'_joint']==(min(r)>0)
                if arm=='compute':
                    assert abs(v[key+'_work']-v[key.replace('compute','adaptive')+'_work'])<=188*k
    for name in ['fixed2','fixed8','adaptive']:
        for i in (1,2,3):
            native=a[f'{name}_t{i}_log']
            ref=y[f'{name}_t{i}']
            out[f'{name}_train_diff{i}']=int(np.sum(native[:,:,1]%4!=ref[:,:,1]%4))
            if i>1:
                key=f'{name}_k{i}'
                r=[ret(y[key+f'r{j}']) for j in range(i)]
                assert abs(py['values'][name+f'_{i}mean']-np.mean(r))<1e-10
                out[key+'_gap']=np.mean(r)-v[key+'_mean']
                out[key+'_joint_diff']=int((min(r)>0)!=bool(v[key+'_joint']))
                out[key+'_width_diff']=len(y[f'{name}_t{i}_parent'].routing) if name=='fixed2' else y[f'{name}_t{i}_parent'].width
                out[key+'_width_diff']-=v[key+'_active']
        assert py['values'][name+'_delay']==y[name+'_delay'][1][2,:,3].mean()
    for k in (3,8):
        tag=f'adaptive_k{k}'
        for change in ('silence','remove_new'):
            out[tag+'_'+change+'_changes']=sum(np.count_nonzero(
                a[tag+change+str(j)+'_log'][:,:,1]%4!=a[tag+f'r{j}_log'][:,:,1]%4) for j in range(k))
    out['sequence_native']=v['seq_adaptive_k9_mean']
    out['sequence_python']=np.mean([ret(y[f'end{j}']) for j in range(5)]) if 'end' in y else np.nan
    out['cpu']=d['seconds'];out['rss']=d['rss'];out['python_rss']=py['rss'];out['python_cpu']=py['seconds']
    # Restore from the exact two-rule checkpoint and recompute the third skill.
    ss=streams(seed)
    for name in ('adaptive','fixed2','fixed8'):
        m=a[name+'_t2_state'].copy()
        l,z,_,_=run(m,name,ss,a['perms'][2],480,240,True,True)
        assert np.array_equal(m,a[name+'_t3_state']) and np.array_equal(l,a[name+'_t3_log'])
        if name=='adaptive':assert np.array_equal(z,a[name+'_t3_trace'])
        for j in range(3):
            l=run(m.copy(),name,ss,a['perms'][j],0,24)[0]
            assert np.array_equal(l,a[name+f'_k3r{j}_log'])
    # Replay all reported growth and pruning events to the corresponding masks.
    for prefix,stages in [('',8),('seq_',9)]:
        mask=init(seed,'adaptive')[MASK:1240].reshape(8,48).copy()
        active=2
        for i in range(1,stages+1):
            tag=prefix+'adaptive_t'+str(i)
            for e in d['events']:
                if e[0]!=tag:continue
                k,src,dst=map(int,e[23:26])
                if e[22]>active:
                    mask[active]=mask[0];active+=1
                if k>=0:
                    assert mask[k,src] and not mask[k,dst]
                    mask[k,src]=0;mask[k,dst]=1
            state=a[tag+'_state']
            assert np.array_equal(mask.ravel(),state[MASK:1240]) and active==state[0]
    return out
if __name__=='__main__':
    phase=sys.argv[1];lock()
    seeds=DEV if phase=='dev' else FINAL
    with ProcessPoolExecutor(3) as pool:rows=list(pool.map(checkseed,[(phase,s) for s in seeds]))
    with (ROOT/f'{phase}-verification.csv').open('w') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0])
        writer.writeheader();writer.writerows(rows)
    for key in list(rows[0])[1:]:
        arr=np.array([r[key] for r in rows])
        print(key,'sum',round(float(np.nansum(arr)),6),'mean',round(float(np.nanmean(arr)),6),
              'max',round(float(np.nanmax(abs(arr))),6),'nonzero',np.sum(abs(arr)>1e-10))
