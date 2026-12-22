"""Descriptive trajectories at the first reversal. No smoothing or selection."""
from experiments.lockin import *
import csv
arms=['base_1','base_fresh','primary_1','nohistory_1']
series=[]
for seed in FINAL:
    with np.load(ROOT/f'final/{seed}.npz',allow_pickle=False) as archive:
        series.append(np.stack([np.stack([(unpack(archive[x+'_log'][:20])[1]==1).mean(1),
                            archive[x+'_z'][:20,:,:4].max(2).mean(1)]) for x in arms]))
data=np.mean(series,axis=0)
with (ROOT/'first20.csv').open('w') as f:
    w=csv.writer(f);w.writerow(['arm','episode','collision_fraction','mean_max_probability'])
    for x,arr in zip(arms,data):
        for i in range(20):w.writerow([x,i+1,*arr[:,i]])
s=['<svg xmlns="http://www.w3.org/2000/svg" width="1050" height="465" viewBox="0 0 1050 465"><title>First 20 reversed episodes</title><rect width="1050" height="465" fill="#fafbf9"/>']
def label(x,y,t,size=14,bold=400,anchor='start'):
    s.append(f'<text x="{x}" y="{y}" font-size="{size}" font-family="Helvetica, Arial, sans-serif" font-weight="{bold}" text-anchor="{anchor}" fill="#1a3342">{t}</text>')
def line(a,b,c,d,col,w):
    s.append(f'<line x1="{a}" x2="{c}" y1="{b}" y2="{d}" stroke="{col}" stroke-width="{w}"/>')
label(36,40,'First 20 episodes after reversal',27,700)
label(36,67,'Each point averages 24 decisions on each of 100 paired seeds. The first episode starts immediately after A training.',15)
colors=['#b74828','#2d68ab','#008376','#7551a3']
for j,title in enumerate(['Collisions per move','Largest motor probability']):
    left=78+j*507
    label(left,111,title,19,600)
    for i in range(6):
        y=355-i*44
        line(left,y,left+405,y,'#d2dcdf',1)
        label(left-9,y+4,f'{20*i}%',12,400,'end')
    for i in (1,5,10,15,20):label(left+(i-1)*405/19,378,str(i),12,400,'middle')
    for k,arr in enumerate(data):
        points=' '.join(f'{left+i*405/19:.2f},{355-220*v:.2f}' for i,v in enumerate(arr[j]))
        s.append(f'<polyline stroke="{colors[k]}" stroke-width="2.6" fill="none" points="{points}" />')
for i,(x,t) in enumerate(zip([56,303,520,738],['Original after A','Fresh B control','Primary after A','No routing history'])):
    line(x,424,x+26,424,colors[i],3)
    label(x+37,429,t,15)
s.append('</svg>')
(ROOT/'first20.svg').write_text('\n'.join(s))
