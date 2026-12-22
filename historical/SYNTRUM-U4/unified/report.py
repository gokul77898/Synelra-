from unified.comparisons import *
from unified.reload import load
def table(h,rows):
    return '\n'.join('| '+' | '.join(map(str,r))+' |' for r in [h,['---']*len(h),*rows])+'\n\n'
def load_stats(a):return json.loads((ROOT/(a+'-stats.json')).read_bytes())
def generate():
    solo=read('solo');main=read('main')
    v=solo|main;d=load_stats('solo')|load_stats('main')
    def ci(k):
        r=d[k]
        return f"{r['mean']:.3f} [{r['lo']:.3f}, {r['hi']:.3f}]"
    def mean(k):return f"{d[k]['mean']:.3f}"
    def test(k):return ci(k)+' / '+format(d[k]['holm'],'.4g')
    out='# Unified measurements\n\nMeans across 100 paired seeds. Intervals are pointwise 95% bootstrap. Test cells show the signed difference, interval and Holm-adjusted p. A is return, G is successes per available unit, B C D F are response fractions.\n\n'
    out+='## Acquisition and retention\n\n'
    out+=table(['Task','Independent','Upon arrival','Blocked final','Interleaved final','Random'],[[k]+[ci(a+'_'+k) for a in ('solo','arrival','blocked','full','random')] for k in TASKS])
    for a in ['full','blocked']:
        out+='### '+a+'\n\n'
        rows=[];met=[]
        for k in TASKS:
            b=v['random_'+k] if k!='A' else 0
            y=v[a+'_'+k];i=v['solo_'+k]
            r=(y-b).mean()/(i-b).mean()
            margin=d[a+'_margin_'+k]
            passed=margin['lo']>0 and margin['holm']<.05
            rows.append([k,f'{100*r:.1f}%',test(a+'_margin_'+k),test(a+'_chance_'+k),test(a+'_disabled_'+k),'yes' if passed else 'no'])
            met.append(y-b>=.9*(i-b))
        out+=table(['Task','Retention ratio','90% margin','vs random','vs disabled','Supported'],rows)
        out+=f"Observed joint per-seed margin hits {np.all(met,axis=0).sum()}/100. This descriptive count includes noisy independent scores.\n\n"
    for group,names in [('Training conditions',['disabled','random','solo','arrival','blocked','full','fixed','no_time','no_prediction','no_recurrence','blind','lagged','iid']),('Frozen lesions',['full','cutno_time','cutno_prediction','cutno_recurrence','cutblind','mismatched','within','permuted','top','match','top32','match32','births','sizecontrol'])]:
        out+='## '+group+'\n\n'+table(['Condition',*TASKS],[[a]+[mean(a+'_'+k) for k in TASKS] for a in names])
    out+='## Causal differences\n\nA positive gain favors intact interleaving. Specificity subtracts the score after the targeted lesion from that after its matched lesion.\n\n'
    for k in TASKS:
        out+='### '+k+'\n\n'+table(['Contrast','Difference [95% CI] / adjusted p'],[[a,test(a+'_'+k)] for a in ['gain_vs_'+j for j in ['blocked','blind','fixed','no_time','no_prediction','no_recurrence','lagged','mismatched','within','top','top32','births']]+['specific_top','specific_top32','specific_births','forgetting']])
    out+='## Transfer\n\n'
    for k in 'EH':
        out+='### '+k+'\n\n'
        out+=table(['Prior','Before','48','240','1200'],[[a]+[ci(a+str(n)+k+'_'+k) for n in (0,48,240,1200)] for a in ['fresh','other','prior']])
        out+=table(['Control','Early advantage','Endpoint advantage'],[[a,test('transfer_vs_'+a+'_'+k),test('endpoint_vs_'+a+'_'+k)] for a in ['fresh','other']])
    out+='## Resource measurements\n\n'
    recs=np.loadtxt('resources.log');recs=recs[recs[:,0]>1797867000];print('Peak per tree MiB',recs[:,2].max()/1024)
    print('cpu',solo['cpu'].sum(),main['cpu'].sum(),'peak',max(solo['rss'].max(),main['rss'].max())/2**20)
    out+=table(['Measure','Mean [95% CI]'],[[k,ci(k)] for k in ['trainfull_cpu','trainfixed_cpu','full_cpu','trainfull_exchanges','born_n','full_sensory_mse','no_prediction_sensory_mse','prediction_gain']])
    out+='\n## Exploratory diagnostics\n\n'
    dg=load_stats('diagnose')
    out+=table(['Transplant or preview',*TASKS],[[a]+[f"{dg[a+'_'+k]['mean']:.3f}" for k in TASKS] for a in ['base','trainlike','phase','sensory','traces','product','feedback','history','additional','allmotor','predictor']])
    out+=f"Examiner-only nearest-centroid identification from 24 passive frames was {dg['trainlikedecodable']['mean']:.3f} for training-like streams and {dg['helddecodable']['mean']:.3f} on shifted streams. This estimates what an offline reader can distinguish. No label is supplied to the agent.\n"
    Path('UNIFIED_TABLES.md').write_text(out)
    for k in ['prediction_gain','transfer_vs_fresh_E','transfer_vs_fresh_H','transfer_vs_other_E','transfer_vs_other_H']:print(k,test(k))
    for a in ['gain_vs_top','gain_vs_top32','specific_top','specific_top32','specific_births','gain_vs_no_prediction','gain_vs_no_recurrence','gain_vs_fixed','gain_vs_no_time','gain_vs_blind','gain_vs_blocked']:
        print(a,[(k,round(d[a+'_'+k]['mean'],4)) for k in TASKS if d[a+'_'+k]['holm']<.05])
    for key in ['solo','main']:
        keys=[json.load(open(f))['audit'] for f in (ROOT/key).glob('*.json')]
        assert len(keys)==100
        print(key,'unchanged probes',sum(sum(u[0]==u[1] for u in row.values()) for row in keys))
if __name__=='__main__':generate()
