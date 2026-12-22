"""Produce the complete inference table and a static plot from registered statistics."""
import json
from pathlib import Path
ROOT=Path('experiments/capacity_data')
s=json.loads((ROOT/'final-statistics.json').read_text())
def num(x):
    return f'{x:.5f}' if x is not None else '—'
lines=['# Seed-level comparisons and estimates','',
       'Means and pointwise 95% paired bootstrap intervals. Holm covers every row with a test. An em dash indicates a descriptive estimate or undefined quantity. All values use native units. Times are seconds.','',
       'Positive means test return against zero. Learned and permutation gains subtract the control. Gains between consecutive budgets subtract the earlier checkpoint. Width gains subtract 16 neurons. The label n16B_48 denotes reversed commands after 48 episodes. In AB, loss subtracts old skill after B from old skill before B. Second cost subtracts second-skill performance after A from matched fresh B. Restore gain uses the old motor banks.','',
       '| Metric | Seeds | Mean | Lower | Upper | Raw p | Holm p |','|---|---:|---:|---:|---:|---:|---:|']
for k,d in s.items():
    lines.append(f'| {k} | {d["n"]} | '+' | '.join(num(d.get(z)) for z in ['mean','low','high','p','holm'])+' |')
(ROOT/'tables.md').write_text('\n'.join(lines)+'\n')
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="520" viewBox="0 0 1080 520" role="img"><title>Learning fixed rules and the cost of switching after 240 episodes</title><rect width="1080" height="520" fill="#fafaf7"/>']
def label(x,y,t,size=14,weight=400,color='#15283c',anchor='start'):
    svg.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-family="Helvetica, Arial, sans-serif" font-weight="{weight}" text-anchor="{anchor}">{t}</text>')
def line(x,y,X,Y,c='#d3dcd9',w=1):
    svg.append(f'<line x1="{x}" y1="{y}" x2="{X}" y2="{Y}" stroke="{c}" stroke-width="{w}"/>')
def dot(x,y,c,r=4):
    svg.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>')
label(36,44,'What changes after prior training?',28,700)
label(36,73,'Mean frozen return per 24 decisions on unseen obstacle layouts   /   100 paired seeds   /   16 neurons',16)
label(36,124,'Each rule learned alone',20,700)
label(565,124,'Reversal after 240 episodes of A',20,700)
line(534,109,534,466)
def y(v):return 378-162*v
for k in [0,.25,.50,.75,1,1.25]:
    line(84,y(k),485,y(k),'#b5c2c8' if k else '#627784')
    label(73,y(k)+5,f'{k:.2f}',13,400,anchor='end')
for i,h in enumerate([1,2,5,10,20]):label(89+96*i,401,str(h)+'×',14,anchor='middle')
for i,(k,c,name) in enumerate([('A','#0b6e73','Normal'),('B','#b44420','Reversed'),('C','#7354ab','Partial'),('R','#296cb0','Random')]):
    pts=[(89+96*j,y(s[f'positive_n16{k}_{h}']['mean'])) for j,h in enumerate([24,48,120,240,480])]
    for a,b in zip(pts,pts[1:]):line(*a,*b,c,2.5)
    for p in pts:dot(*p,c)
    dot(59+114*i,438,c,5);label(71+114*i,443,name)
def x(v):return 921+40*v
for i in [-4,-3,-2,-1,0,1,2]:
    line(x(i),155,x(i),428,'#bec9cd' if i else '#456078',1 if i else 1.5)
    label(x(i),449,str(i),12,anchor='middle')
for j,(key,title) in enumerate([('scratch','B from scratch'),('new','B after A'),('before','A before B'),('after','A after B'),('restore','A banks restored')]):
    v=s[key+'_AB_240']
    val=v['mean'];c='#0b6e73' if val>0 else '#b44420'; yy=182+52*j+(14 if j>1 else 0)
    label(565,yy+5,title,15)
    line(x(v['low']),yy,x(v['high']),yy,c,3)
    dot(x(val),yy,c,6)
    label(1044,yy+5,f'{val:+.2f}',14,700,c,'end')
line(565,259,1044,259)
label(36,490,'1× = 24 episodes. Right panel shows pointwise 95% confidence intervals. Motor restoration is a diagnostic intervention.',14,400,'#41586a')
svg.append('</svg>')
(ROOT/'capacity.svg').write_text('\n'.join(svg))
