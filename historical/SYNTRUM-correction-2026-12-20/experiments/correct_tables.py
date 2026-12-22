"""Render tables exclusively from saved measurements."""
import json
from pathlib import Path
from experiments.diagnosis_trial import write
D=Path('experiments/correction')
def load(path):
    return json.loads((D/path).read_bytes())
def num(v):
    return f"{v['mean']:.5f} [{v['lo']:.5f}, {v['hi']:.5f}]"
def interval(mean,ci):
    return f'{mean:.4f} [{ci[0]:.4f}, {ci[1]:.4f}]' if ci else 'unavailable'
def main():
    r=load('test/prediction/report.json')
    gate=load('test/prediction/gate.json')
    v=load('validation/final-statistics.json')
    effects=load('effects.json')
    lines=['# Correction study numerical results','',
           'Intervals are pointwise 95% seed bootstrap estimates. Probability measures use fractions. Each table is generated from the named output files. Directional scores condition on nonzero effects.','','## Held-out prediction','']
    def row(*values):
        lines.append('| '+' | '.join(map(str,values))+' |')
    def heading(*s):
        row(*s);row(*(['---']*len(s)))
    heading('Steps','Target','Counts by class','Local accuracy','Local macro recall','Simple macro recall','Majority accuracy')
    for h,z in r.items():
        for k,m in z['overall'].items():
            a=m['local']
            row(h,k,m['counts'],interval(a['accuracy'],a['accuracy_ci']) if 'accuracy_ci' in a else round(a['accuracy'],4),
                interval(a['macro_recall'],z['inference'][k]['local']['ci']) if k in z['inference'] else round(a['macro_recall'],4),
                round(m['simple']['macro_recall'],4),round(m['majority']['accuracy'],4))
    lines.extend(['','## Prediction contrasts',''])
    heading('Steps, endpoint and reference','Macro recall difference','Raw p','Holm p','Passed')
    for k,t in gate['contrasts'].items():
        row(k,interval(t['effect'],t['ci']),round(t['p'],6),round(t['holm'],6),t['passed'])
    lines.extend(['','## Single-contact effects','',
                  'Each row compares full or half update against suppression. Effects use cumulative return through the named horizon.',''])
    heading('Steps and outcome','Difference','Paired d','Raw p','Holm p')
    for k,t in effects['tests'].items():
        row(k,num(t),round(t['dz'],4),round(t['p'],6),round(t['holm'],6))
    lines.extend(['','## Frequency of estimated effects','',
                  'Classes give the signs of current and previous return effects. Inconclusive means a tie on either endpoint. Replicated is the fraction of all writes with the same joint nonzero class in both tape halves.',''])
    heading('Horizon and sample','n','++','+−','−+','−−','Inconclusive','Replicated')
    for k,t in effects['summary'].items():
        row(k,t['n'],*[num(t['label'+str(i)]) for i in range(1,6)],num(t['split_repeat']))
    lines.extend(['','## Controller validation',''])
    for fields in [('return','historical','deterioration','reversal'),('normal','late_A','acquisition','acq_positive'),
                   ('B_positive','C_positive','delay_acquisition','delay'),('training_cpu','cpu','extra_bytes')]:
        heading('Arm',*fields)
        for name,t in v['arms'].items(): row(name,*(num(t[k]) for k in fields))
        lines.append('')
    lines.extend(['## Controller contrasts','',
                  'Positive favors the first condition. The loss tests measure the presence of deterioration. The halve contrast is half of reference loss minus candidate loss. Each noninferiority contrast includes the +.02 margin.',''])
    heading('Contrast','Estimate','Paired d','Raw p','Holm p','Passed')
    for k,t in v['tests'].items():
        row(k,num(t),round(t['dz'],4) if t['dz'] is not None else 'undefined',round(t['p'],6),round(t['holm'],6),t['passed'])
    write(D/'tables.md',('\n'.join(lines)+'\n').encode())
if __name__=='__main__': main()
