from experiments.expansion import *
d=json.loads((ROOT/'final-statistics.json').read_bytes())
lines=['# Frozen performance, resource use and paired comparisons','',
       '100 paired seeds. Intervals are pointwise 95% bootstrap intervals. All 209 registered comparisons share one Holm correction. Blank p values indicate descriptive measures. See the reproduction guide for key names and units.','',
       '| Metric | Mean | Lower | Upper | Raw p | Holm p |','|---|---:|---:|---:|---:|---:|']
for key,r in d.items():
    lines.append('| '+key+' | '+' | '.join(f'{r[k]:.5f}' if k in r else '' for k in ('mean','lo','hi','p','holm'))+' |')
(ROOT/'tables.md').write_text('\n'.join(lines)+'\n')
s=['<svg xmlns="http://www.w3.org/2000/svg" width="1060" height="660" viewBox="0 0 1060 660"><title>Seeds retaining all motor mappings</title><rect width="1060" height="660" fill="#fafaf7"/>']
def text(x,y,title,size=15,w=400,anchor='start',color='#162f41'):
    s.append(f'<text x="{x}" y="{y}" font-family="Helvetica,Arial,sans-serif" font-size="{size}" font-weight="{w}" text-anchor="{anchor}" fill="{color}">{title}</text>')
text(36,48,'How often did every learned rule survive?',29,700)
text(36,80,'Seeds with positive frozen return on all mappings, out of 100. Each column adds conflicting rules.',17)
text(40,129,'Controller',16,600)
for j,k in enumerate(WIDTHS):text(342+151*j,129,f'{k} rules',16,600,'middle')
for i,(tag,name) in enumerate([(f'fixed{k}',f'Fixed, {k} pathways') for k in WIDTHS]+[('adaptive','Autonomous growth'),('protected8','Fixed 8, protected'),('scheduled','Scheduled growth'),('random','Random growth'),('error','Error only')]):
    top=146+45*i+(12 if i>=5 else 0)
    text(40,top+27,name,16,700 if i==5 else 400)
    for j,k in enumerate(WIDTHS):
        v=d[f'{tag}_k{k}_joint']['mean'];x=342+151*j
        s.append(f'<rect x="{x-73}" y="{top}" width="146" height="41" rx="3" fill="#00665f" fill-opacity="{.04+.95*v:.3f}"/>')
        text(x,top+28,str(round(v*100)),19,700,'middle','#fff' if v>.60 else '#10283e')
text(40,639,'Darker cells indicate more successes. These are observed counts. Corrected tests appear in the statistics table.',15)
s.append('</svg>')
(ROOT/'expansion.svg').write_text('\n'.join(s))
