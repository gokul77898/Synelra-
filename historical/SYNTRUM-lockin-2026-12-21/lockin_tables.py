from experiments.lockin import *
def num(v):
    return '—' if v is None else f'{v:.5f}'
if __name__=='__main__':
    d=json.loads((ROOT/'final-statistics.json').read_bytes())
    lines=['# Registered comparisons and descriptive estimates','',
           'Pointwise 95% paired bootstrap intervals. Holm adjustment across the 139 rows with p values. A margin row adds the registered tolerance to a signed effect. For collisions the margin subtracts the observed rate from .40. For latency gain, positive values indicate fewer episodes. A dash marks a descriptive or undefined result.','',
           'Stage 0 = first A, 1 = first B, 2 = returning A, 3 = returning B. A or B after the number identifies the frozen test mapping. In py rows, the second digit is the tested mapping, 0 for A or 1 for B. wide uses 32 neurons. d denotes the first 20 training episodes of a block. clamp conditions have externally imposed diagnostic perturbations.','',
           '| Measurement | n | Mean | Lower | Upper | Raw p | Holm p |','|---|---:|---:|---:|---:|---:|---:|']
    for k,x in d.items():
        lines.append(f'| {k} | {x["n"]} | '+' | '.join(num(x.get(z)) for z in ['mean','lo','hi','p','holm'])+' |')
    (ROOT/'tables.md').write_text('\n'.join(lines)+'\n')
