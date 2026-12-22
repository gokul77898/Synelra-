"""Descriptive dot plots rendered from seed-bootstrap tables only."""
from xml.sax.saxutils import escape
from xml.etree import ElementTree
import argparse,json,math
from experiments.react_trial import ROOT,SEEDS,write

NAMES={'baseline':'Original','importance':'Importance / no writes','ewc':'Online EWC','si':'Synaptic Intelligence',
       'uniform':'Uniform replay','reward':'Reward priority','surprise':'Surprise priority','success':'Previously successful',
       'interference':'Interference priority','reactivation':'Proposed reactivation'}
COLOR='#142b3e'
def draw(phase):
    stat=json.loads((ROOT/(phase+'-statistics.json')).read_bytes())
    parts=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1260 730" width="1260" height="730" role="img">',
           '<title>Memory reactivation results</title>',
           '<desc>Mean score per 24 decisions on three returning rules before relearning. Deterioration is the change in return when restoring earlier motor weights. Lines show pointwise 95 percent intervals.</desc>',
           '<rect width="1260" height="730" fill="#fafbf9"/>',
           '<g font-family="Helvetica Neue, Helvetica, sans-serif">']
    def text(x,y,s,size=16,fill=COLOR,bold=400,anchor='start'):
        parts.append(f'<text x="{x}" y="{y}" fill="{fill}" font-size="{size}" font-weight="{bold}" text-anchor="{anchor}">{escape(str(s))}</text>')
    def line(x,y,u,v,stroke='#d5dddf',width=1):
        parts.append(f'<path d="M {x} {y} L {u} {v}" stroke="{stroke}" stroke-width="{width}" stroke-linecap="round"/>')
    text(42,44,'SYNTRUM   /   MOTOR MEMORY',14,'#236967',700)
    text(42,90,'What survived when earlier rules returned?',33,COLOR,700)
    text(42,124,f"{len(stat['seeds'])} paired {phase} seeds   •   A → B → A → B → C → A   •   Pointwise 95% bootstrap intervals",18,'#4d6474')
    for i,(arm,label) in enumerate(NAMES.items()):
        y=230+i*40
        if i==9:
            parts.append(f'<rect x="25" y="{y-19}" width="1200" height="40" rx="5" fill="#daf1eb"/>')
        text(43,y+6,label,17,'#126657' if i==9 else COLOR,700 if i==9 else 400)
    line(40,370,1210,370)
    for x,key,label,desc in [(290,'return','Frozen return','Higher favors retrieval'),(785,'deterioration','Motor deterioration','Lower indicates less loss')]:
        rows=[stat['arms'][arm][key] for arm in NAMES]
        lo=min([q['lo'] for q in rows]+[0])
        hi=max([q['hi'] for q in rows]+[0])
        tick=next(j for j in (.1,.15,.2,.25,.3,.4,.5,.6,.8,1,1.5,2) if (hi-lo)/j<=5.5)
        low,high=math.floor(lo/tick),math.ceil(hi/tick)
        pos=lambda z: x+322*(z/tick-low)/(high-low)
        text(x,171,label,21,COLOR,700)
        text(x,196,desc,15,'#4d6474')
        for q in range(low,high+1):
            u=pos(q*tick)
            line(u,210,u,611,'#889da3' if not q else '#d8e1e2',1.8 if not q else 1)
            text(u,637,f'{q*tick:.2f}',14,'#4d6474',400,'middle')
        for i,q in enumerate(rows):
            y=230+i*40
            hue='#087464' if i==9 else '#345c7b'
            line(pos(q['lo']),y,pos(q['hi']),y,hue,2.7)
            parts.append(f'<circle cx="{pos(q["mean"])}" cy="{y}" r="6" fill="{hue}" stroke="white" stroke-width="1.3"/>')
            text(x+415,y+6,f"{q['mean']:+.3f}",16,hue,600,'end')
    text(42,679,'Deterioration is the gain from restoring earlier motor weights at the later checkpoint. A small gain can reflect weak initial learning.',15)
    text(42,705,'Both measures use actual returns per 24 decisions. The matched no-write control reproduced independent importance exactly.',15)
    parts.extend(['</g>','</svg>'])
    svg='\n'.join(parts).encode()
    ElementTree.fromstring(svg)
    write(ROOT/(phase+'-memory.svg'),svg)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('phase',choices=SEEDS)
    draw(p.parse_args().phase)
