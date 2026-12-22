"""Readable registered comparisons, intervals, score tables and the A trajectory."""
from experiments.diversity_stats import *
from html import escape
def render():
    d=json.loads((OUT/'final-statistics.json').read_bytes())
    def m(key):return d[key]['mean']
    def ci(key):
        v=d[key]
        return f"{v['mean']:.3f} [{v['lo']:.3f}, {v['hi']:.3f}]"
    def passes(key):return d[key]['mean']>0 and d[key]['holm']<.05
    def gate(a,c,phase):
        return all(passes(a+'_'+c+'_'+phase+'_'+s) for s in ['vs_random','vs_disabled','threshold'])
    tables=['# Paired effect estimates','',
      'One row per registered contrast. Intervals are pointwise 95% percentiles over seeds. Holm p is adjusted jointly. Loss is intact minus intervention. Threshold is observed minus the specified reference. Negative backward transfer is deterioration.','',
      '| Contrast | Mean | Lower | Upper | Raw p | Holm p |','|---|---:|---:|---:|---:|---:|']
    for k,r in d.items():
        if 'p' in r:tables.append('| '+k+' | '+' | '.join(f'{r[z]:.6f}' for z in ['mean','lo','hi','p','holm'])+' |')
    (OUT/'contrasts.md').write_text('\n'.join(tables)+'\n')
    rows=['# Eight-family results by condition','',
     'A is navigation episode return. B through F and H are fractions correct. G is successes per available unit. Each number averages 100 independent seeds. Higher is better except for forgetting, CPU and storage. All tables refer to shifted probes unless marked otherwise.','',
     '| Controller | Independent gate | Final gate | Transfer on early and endpoint tests |','|---|---|---|---|']
    for a in TARGETS:
        result=[' '.join(c for c in TASKS if gate(a,c,st)) or 'none' for st in ['ind','end']]
        result.append(' '.join(c for c in TASKS[1:] if all(passes(f'{a}_{c}_effect_{t}') for t in ['early_gain','eff'])) or 'none')
        rows.append('| '+a+' | '+' | '.join(result)+' |')
    for key,label in [('ind','Independent acquisition'),('iid','Independent, unshifted probes'),('first','After first sequential training'),('end','Final frozen retrieval'),('budget','Equal CPU, final retrieval'),('long','Independent after 1,200 episodes'),('long_iid','Independent after 1,200 episodes, unshifted probes'),('pre','Before first exposure'),('fwd','Forward transfer'),('early_gain','Early gain vs independent training'),('eff','First post-training gain vs independent training'),('prior_loss','First score minus end of first eight blocks'),('back','Backward transfer including revisits'),('forget','Peak-to-final forgetting'),('adapted','After 48 adaptation episodes'),('adapt_gain','Adaptation gain'),('shuffled','After shuffled training credit')]:
        rows.extend(['','## '+label,'','| Controller | '+' | '.join(TASKS)+' |','|---|'+'---:|'*8])
        for a in NAMES:
            if a+'_A_'+key in d:
                rows.append('| '+a+' | '+' | '.join(f'{m(a+"_"+c+"_"+key):.4f}' for c in TASKS)+' |')
    rows.extend(['','## Computational cost per seed','',
        'CPU is in ms. Training includes all 13 blocks and 24,720 decisions. Test is the final eight held probes. Total includes all performed probes, extra trials and Python checks for the arm. Arms have different numbers of diagnostics. State includes optimizer arrays and reserve space. The common runner also uses temporary scratch and clocks. Disabled has 52 coefficients but zero trainable during the run.','',
        '| Arm | End coefficients | State bytes | Training | Test | Matched CPU | Matched decisions | Total |','|---|---:|---:|---:|---:|---:|---:|---:|'])
    for a in NAMES:
        cells=[]
        for k,scale in [('end_pars',1),('bytes',1),('train_cpu',1000),('test_cpu',1000),('budget_time',1000),('budget_steps',1),('total',1000)]:
            name=a+'_'+k;cells.append(f'{m(name)*scale:.3f}' if name in d else '—')
        rows.append('| '+a+' | '+' | '.join(cells)+' |')
    for a in TARGETS:
        rows.extend(['','## '+a+' under frozen interventions','',
             'Intact minus intervened score, with 95% pointwise intervals. Positive means the intervention impaired the network. Significance depends on the separate Holm table.','',
             '| Silenced or changed | '+' | '.join(TASKS)+' |','|---|'+'---:|'*8])
        for cut in (*CUTS,'shuffled'):
            if a=='nogrow' and cut=='local':continue
            rows.append('| '+cut+' | '+' | '.join(ci(f'{a}_{c}_loss_{cut}') for c in TASKS)+' |')
    (OUT/'tables.md').write_text('\n'.join(rows)+'\n')
    svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1060" height="560" viewBox="0 0 1060 560"><title>Frozen navigation after each training block</title><rect width="1060" height="560" fill="#fafbf8"/>']
    def label(x,y,t,size=15,weight=400,anchor='start',color='#153447'):
        svg.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" fill="{color}" font-family="Helvetica,Arial,sans-serif" font-size="{size}" font-weight="{weight}">{escape(str(t))}</text>')
    label(32,45,'What survived after navigation training?',29,700)
    label(32,74,'Frozen navigation return after each block, averaged across 100 seeds. Bands show pointwise 95% intervals.',17)
    x=lambda i:88+i*76
    y=lambda score:375-score*52
    for i in (0,9):
        svg.append(f'<rect x="{x(i)-24}" y="131" width="48" height="343" fill="#f3ead5"/>')
    for n in [-1,0,1,2,3,4]:
        label(45,y(n)+5,n,14,500,'end')
        svg.append(f'<path d="M60 {y(n)} H1032" stroke="{("#7891a0" if n==0 else "#dee4e6")}"/>')
    for i,ch in enumerate(ORDER):label(x(i),495,ch,16,700,'middle')
    label(530,533,'Training order     •     shaded columns mark navigation blocks',16,400,'middle')
    for j,(a,tag,col) in enumerate([('reuse','Circuit reuse','#007268'),('nogrow','No growth','#bc4b23'),('expand','Expansion','#4656a6')]):
        label(85+j*190,112,tag,17,700,'start',col)
        vals=[d[f'{a}_s{i}_A'] for i in range(13)]
        pts=' '.join(f'{x(i)},{y(vals[i][k]):.2f}' for k,ix in [('lo',range(13)),('hi',range(12,-1,-1))] for i in ix)
        svg.append(f'<polygon points="{pts}" fill="{col}" opacity=".13"/>')
        line=' '.join(f'{x(i)},{y(v["mean"]):.2f}' for i,v in enumerate(vals))
        svg.append(f'<polyline points="{line}" stroke="{col}" fill="none" stroke-width="2.8"/>')
        for i,v in enumerate(vals):svg.append(f'<circle cx="{x(i)}" cy="{y(v["mean"])}" r="4" fill="{col}"/>')
    (OUT/'navigation.svg').write_text('\n'.join(svg+['</svg>']))
if __name__=='__main__':render()
