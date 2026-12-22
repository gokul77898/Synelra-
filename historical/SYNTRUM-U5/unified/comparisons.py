from unified.study import *
def read(phase):
    start=PHASES[phase];n=3 if phase.startswith('dev') else 100
    rows=[]
    for s in range(start,start+n):
        r=ROOT/phase/str(s);d=json.loads(r.with_suffix('.json').read_text())
        assert s==d['seed'] and d['raw_sha']==digest(r.with_suffix('.zst').read_bytes())
        row=d['v']
        if phase.endswith('main'):
            for j in range(6):
                hit=[k for k in row if k.startswith(f'block{j}_') and k.split('_')[-1] in list(TASKS)]
                assert len(hit)==1
                row[f'block{j}_score']=row.pop(hit[0])
        rows.append(row)
    return {k:np.array([r[k] for r in rows]) for k in rows[0]}
def compare(ph):
    if not ph.startswith('dev'):checklock()
    v=read(ph);x={}
    if ph.endswith('solo'):
        for k,base in zip(TASKS,[0,.25,.25,.25,.25,(.12+.48+.86)/3]):
            y=v['solo_'+k]
            x['floor_'+k]=y-base
            for a in ('random','disabled'):x['ind_vs_'+a+'_'+k]=y-v[a+'_'+k]
        results=stats(v,x,ph)
        good={t:all(results[k]['holm']<.05 and results[k]['lo']>0 for k in x if k.endswith('_'+t)) for t in TASKS}
        print(good)
        (ROOT/(ph+'-gate.json')).write_text(json.dumps({'passed':good,'acquired':all(good.values())}))
        return
    base=read(ph.replace('main','solo'))
    for k in TASKS:
        def col(a):return v[a+'_'+k]
        y=col('full');solo=base['solo_'+k];rnd=base['random_'+k]
        for a in ('full','blocked'):
            adj=0 if k=='A' else rnd
            x[a+'_margin_'+k]=col(a)-adj-.9*(solo-adj)
            x[a+'_chance_'+k]=col(a)-rnd
            x[a+'_disabled_'+k]=col(a)-base['disabled_'+k]
            x[a+'_vsind_'+k]=col(a)-solo
        x['forgetting_'+k]=col('arrival')-col('blocked')
        for a in ('blocked','fixed','no_time','no_prediction','no_recurrence','blind','lagged','cutno_time','cutno_prediction','cutno_recurrence','cutblind','mismatched','within','top','top32','births','permuted'):
            x['gain_vs_'+a+'_'+k]=y-col(a)
        for a,b in [('top','match'),('top32','match32'),('births','sizecontrol')]:
            x['specific_'+a+'_'+k]=col(b)-col(a)
    for q in 'EH':
        for a in ['fresh','other']:
            x['transfer_vs_'+a+'_'+q]=v['priorauc_'+q]-v[a+'auc_'+q]
            x['endpoint_vs_'+a+'_'+q]=v['prior1200'+q+'_'+q]-v[a+'1200'+q+'_'+q]
    x['prediction_gain']=v['no_prediction_sensory_mse']-v['full_sensory_mse']
    out=stats(v,x,ph)
    for k in TASKS:print(k,*(round(col(a).mean(),4) for a in ['full','blocked','blind','fixed']),out['full_margin_'+k])
if __name__=='__main__':compare(sys.argv[1])
