from experiments.general import *
d=json.loads((ROOT/'final-statistics.json').read_bytes())
lines=['# Generalization estimates and registered contrasts','',
       'Pointwise paired seed-bootstrap 95% intervals across 100 seeds. Holm adjustment covers 99 two-sided tests. Blank p values indicate descriptive estimates. Positive margin contrasts favor preservation. The row k3_majority subtracts .5 from k3_joint. Rows kN_rJ refer to position J in each randomly sampled sequence.','',
       '| Metric | Mean | Lower | Upper | p | Holm p |','|---|---:|---:|---:|---:|---:|']
for k,v in d.items():
    lines.append('| '+k+' | '+' | '.join(f'{v[key]:.5f}' if key in v else '' for key in ('mean','lo','hi','p','holm'))+' |')
(ROOT/'tables.md').write_text('\n'.join(lines)+'\n')
s=['<svg xmlns="http://www.w3.org/2000/svg" width="1050" height="470" viewBox="0 0 1050 470"><title>Frozen retrieval across randomized motor rules</title><rect width="1050" height="470" fill="#fafaf7"/>']
def label(x,y,t,size=15,b=400,anchor='start'):
    s.append(f'<text x="{x}" y="{y}" font-family="Helvetica,Arial,sans-serif" font-size="{size}" font-weight="{b}" text-anchor="{anchor}" fill="#17344a">{t}</text>')
def line(x,y,X,Y,c='#ccd6dc',w=1):
    s.append(f'<line x1="{x}" y1="{y}" x2="{X}" y2="{Y}" stroke="{c}" stroke-width="{w}"/>')
label(32,42,'What happens when a third rule is added?',28,700)
label(32,72,'Frozen, two-pathway controller   /   100 independent seeds   /   randomly ordered motor mappings',16)
label(32,119,'Mean return per 24 moves',19,700)
label(562,119,'Seeds retaining every rule',19,700)
for a in (-1.5,-1,-.5,0,.5,1,1.5):
    y=266-78*a
    line(85,y,502,y,'#638098' if a==0 else '#d7dfe2')
    label(72,y+4,f'{a:g}',13,400,'end')
for n in range(0,101,25):
    line(601,383-2.34*n,1006,383-2.34*n)
    label(590,387-2.34*n,str(n),13,400,'end')
for j,k in enumerate(WIDTHS):
    x=122+85*j
    label(x,405,str(k),14,600,'middle')
    for i,(q,color) in enumerate([('alone','#4469a7'),('mean','#007b70')]):
        a=d[f'k{k}_{q}'];u=x+16*i-8;y=266-78*a['mean']
        line(u,266-78*a['lo'],u,266-78*a['hi'],color,2)
        s.append(f'<circle cx="{u}" cy="{y}" r="5" fill="{color}"/>')
    x=642+81*j;v=round(100*d[f'k{k}_joint']['mean'])
    line(x,383,x,383-v*2.34,'#007b70',42)
    label(x,373-v*2.34,str(v),14,700,'middle');label(x,405,str(k),14,600,'middle')
line(80,438,99,438,'#4469a7',6);label(109,443,'Trained alone')
line(249,438,268,438,'#007b70',6);label(278,443,'Sequential, 95% intervals')
label(804,443,'Number of distinct rules',15,400,'middle')
s.append('</svg>')
(ROOT/'capacity.svg').write_text('\n'.join(s))
