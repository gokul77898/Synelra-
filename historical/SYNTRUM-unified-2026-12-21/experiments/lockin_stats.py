"""One row per seed, one Holm family, paired bootstrap and sign randomization."""
from experiments.lockin import *
import csv
import io

def analyze(phase):
    seq=DEV if phase=='dev' else FINAL
    data=[json.loads((ROOT/phase/f'{s}.json').read_bytes()) for s in seq]
    assert [d['seed'] for d in data]==list(seq)
    values={k:np.array([d['measures'][k] for d in data],float) for k in data[0]['measures']}
    for arm in ('primary','base'):
        ref=[json.loads((ROOT/('refdev' if phase=='dev' else 'original')/f'{s}-{arm}.json').read_bytes()) for s in seq]
        for k in ref[0]:
            if k!='sha':values[f'py_{arm}_{k}']=np.array([x[k] for x in ref],float)
    for arm in data[0]['diag']:
        for metric in data[0]['diag'][arm]:
            values[f'd_{arm}_{metric}']=np.array([d['diag'][arm][metric] for d in data],float)
    for arm in ['base','primary','wide_base','wide_primary','route']:
        values[arm+'_seconds']=np.array([sum(d['cpu'][f'{arm}_{j}'] for j in range(4)) for d in data])
    tests={}
    v=values
    for prefix in ('','wide_'):
        a=prefix+'primary_';b=prefix+'base_'
        for key in ['1B','1A','2A','3B','3A']:
            tests[a+key]=v[a+key]
            tests[a+key+'_gain']=v[a+key]-v[b+key]
        for key in ['0A','indB']:
            tests[a+key+'_margin']=v[a+key]-v[b+key]+.2
            values[a+key+'_difference']=v[a+key]-v[b+key]
        tests[a+'wall_margin']=.4-v[a+'1_wall']
        tests[a+'wall_gain']=v[b+'1_wall']-v[a+'1_wall']
        for j in (2,3):
            tests[a+f'latency{j}_gain']=v[b+f'{j}_latency']-v[a+f'{j}_latency']
            tests[a+f'return{j}_faster']=v[a+f'{j-2}_latency']-v[a+f'{j}_latency']
        tests[a+'writes']=v[a+'1B']-v[a+'freezeB']
    for key in ('r11','r10'):
        tests['py_primary_'+key]=v['py_primary_'+key]
        tests['py_gain_'+key]=v['py_primary_'+key]-v['py_base_'+key]
    tests['py_margin_wall']=.40-v['py_primary_w1']
    for key in ('delay','delay_acq','delay_new'):
        values[key+'_diff']=v['py_primary_'+key]-v['py_base_'+key]
        tests[key+'_margin']=values[key+'_diff']+.02
    for k in ('stable','isolated','noise'):
        for key in ('shift','alarm'):
            tests[f'changed_vs_{k}_{key}']=v['primary_changed_'+key]-v['primary_'+k+'_'+key]
        tests['low_shift_'+k]=.1-v['primary_'+k+'_shift']
    tests['high_shift']=v['primary_changed_shift']-.7
    for arm in SINGLES:
        for clamp in (True,False):
            key='clamp_'+arm if clamp else arm+'_1'
            for metric in ('wall','repeat'):
                tests[key+'_gain_'+metric]=v['d_base_1_'+metric]-v['d_'+key+'_'+metric]
            for skill in 'AB':
                tests[key+'_gain_'+skill]=v[key+skill]-v['base_1'+skill]
    for arm in ['route','instant','nohistory','weak']:
        for key in ('1A','1B','1_wall','noise_shift'):
            if arm+'_'+key in v:
                tests['primary_vs_'+arm+'_'+key]=v['primary_'+key]-v[arm+'_'+key]
    for k in 'AB':
        tests['bare_'+k]=v['primary_1bare'+k]-v['primary_1'+k]
        tests['motor0_minus_motor1_'+k]=v['primary_10'+k]-v['primary_11'+k]
    for k in ('wall','pmax','repeat','trace','write','score2','entropy','coverage'):
        tests['trained_minus_fresh_'+k]=v['d_base_1_'+k]-v['d_base_fresh_'+k]
    return seq,tests,values

def stats(phase):
    seq,tests,values=analyze(phase)
    m=len(tests);n=len(seq)
    print('seeds',n,'tests',m,'values',len(values),flush=True)
    rng=np.random.default_rng(212101)
    mat=np.column_stack(list(tests.values()))
    assert np.isfinite(mat).all()
    hits=np.zeros(m)
    for _ in range(10):
        signs=2.*rng.integers(2,size=(10000,n),dtype='i1')-1
        hits+=(np.abs(signs@mat)>=np.abs(mat.sum(0))-1.e-10).sum(0)
    p=(1+hits)/100001
    rank=p.argsort();adj=np.empty_like(p)
    adj[rank]=np.minimum(1,np.maximum.accumulate(p[rank]*np.arange(m,0,-1)))
    metrics={**tests,**values}
    boot=rng.multinomial(n,np.full(n,1/n),size=20000)
    out={}
    keys=list(metrics)
    for j in range(0,len(keys),80):
        chunk=keys[j:j+80]
        block=np.column_stack([metrics[k] for k in chunk])
        with np.errstate(invalid='ignore'):
            estimates=(boot@np.nan_to_num(block))/(boot@np.isfinite(block).astype(float))
        for i,k in enumerate(chunk):
            x=block[:,i];count=int(np.isfinite(x).sum())
            if count:
                lo,hi=np.nanquantile(estimates[:,i],[.025,.975])
                row=dict(n=count,mean=np.nanmean(x),lo=lo,hi=hi)
            else:row=dict(n=0,mean=None,lo=None,hi=None)
            if j+i<m:row.update(p=p[j+i],holm=adj[j+i])
            out[k]=row
    buf=io.StringIO()
    w=csv.writer(buf,lineterminator='\n');w.writerow(['seed',*metrics])
    for i,s in enumerate(seq):w.writerow([s,*[v[i] if np.isfinite(v[i]) else '' for v in metrics.values()]])
    for ext,txt in [('json',json.dumps(out,allow_nan=False,indent=1)),('csv',buf.getvalue())]:
        q=ROOT/f'{phase}-statistics.{ext}'
        if q.exists():assert q.read_text()==txt
        else:
            with q.open('x') as f:f.write(txt)
if __name__=='__main__':
    if sys.argv[1]=='final':check()
    stats(sys.argv[1])
