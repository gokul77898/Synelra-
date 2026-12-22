from temporal.lab import *
def data(p):return json.loads((Path('evidence')/(p+'-stats.json')).read_text())
def ci(p,k):
    r=data(p)[k]
    return f"{r['mean']:.4f} [{r['lo']:.4f}, {r['hi']:.4f}]"
def table(head,rows):
    return '\n'.join(['| '+' | '.join(map(str,r))+' |' for r in [head,['---']*len(head),*rows]])+'\n'
v=data('final')
out='# Detailed measured results\n\nValues are seed means. G is successes per available unit, A is return, other task scores are fractions. Empty cells indicate a condition outside the protocol. Full intervals, paired differences, standardized differences and adjusted tests are in the adjacent evidence folder.\n\n'
out+='## Frozen terminal choice by gap, trained with one distractor on half the episodes\n\n'
for j in '01':
    out+=['### Clean\n\n','### One distractor\n\n'][int(j)]
    ks=names+['disabled','shuffle','randomized','clean','erased']
    out+=table(['Condition']+[2**i for i in range(9)],[[k]+[f"{v[k+j+'d'+str(2**i)]['mean']:.3f}" for i in range(9)] for k in ks])+'\n'
out+='## Equal interactions per family\n\n'
def show(k):return f"{v[k]['mean']:.3f}" if k in v else ''
out+=table(['Condition',*dv.TASKS],[[k]+[show(t+k) for t in dv.TASKS] for k in ['dual','dualperm','dualerase','noelig','shuffled','first','recent','nojoin','plain','eligibility','pair','reuse','nogrow','expand','random','disabled','actorcritic','reinforce','gru4','attention5','RNN','GRU','LSTM','ATTN','RNNmem','GRUmem','LSTMmem','ATTNmem']])
out+='\n## Equal CPU, 5 ms per training run\n\n'
out+=table(['Method','B','C','D','B episodes','C episodes','D episodes','B ms','C ms','D ms'],[[k]+[show('time'+t+k+suffix) for suffix in ['','count'] for t in 'BCD']+[f"{1000*v['time'+t+k+'cpu']['mean']:.4f}" for t in 'BCD'] for k in ['dual','reuse','RNN','GRU','LSTM','ATTN']])
out+='\n## Temporal contrasts\n\n'
for p in ['credit','repeat']:
    d=data(p)
    out+=f'### {p}\n\n'
    out+=table(['Method',*'BCDFH'],[[k]+[f"{d[t+k]['mean']:.4f}" if t+k in d else '' for t in 'BCDFH'] for k in ['dual','command','context','reset','short','fixed','instant','dynamic','dynamic5','dynamic6','shuffled']])
out+='\n## Sensory interference\n\n'
for p in ['final','replication','reliability','reliabilityrep']:
    d=data(p);prefix='pred' if p in ['final','replication'] else '';suf='held' if prefix else ''
    out+=f'### {p}\n\n'
    out+=table(['Condition','A','F','B','H','E','G','Recoded A'],[[k]+[f"{d[prefix+k+str(i)+suf]['mean']:.3f}" for i in range(7)] for k in (['original','slower','past','present','contrast'] if prefix else ['contrast','slowcontrast','persistence','covariance','both'])])
out+='\n## Computation\n\n'
out+=table(['Study','Sum of worker CPU s','Largest recorded worker high water MiB'],[[ph,round(data(ph)['cpu']['mean']*100,2),round(max(json.loads(p.read_text()).get('v',json.loads(p.read_text()))['rss'] for p in (Path('evidence')/ph).glob('*.json'))/2**20,1)] for ph in ['history','final','replication','credit','repeat','reliability','reliabilityrep','series','seriesrep','ambiguity','ambiguityrep','context','contextrep']])
Path('MEASURED_TABLES.md').write_text(out)
for p,keys in [('final',['dual0d256','dual1d256','Bdual','Cdual','Fdual','Bdualearlyread0','Bduallateread1','predoriginal3repair']),('credit',['Bdynamic','Fdynamic','Fvsfixed','Fvsdynamic6']),('series',['basefirst','baseend','ewcend','replayend']),('context',['contextblocks','contextinterleaved','constantblocks'])]:
 for k in keys:print(p,k,ci(p,k))
