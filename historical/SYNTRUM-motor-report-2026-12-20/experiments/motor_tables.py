"""Render the saved, fixed analyses without selecting arms or trials."""
import csv
import io
import json
import math
from pathlib import Path
from xml.sax.saxutils import escape
from experiments.motor_trial import ROOT, ARMS, FINAL, CELLS, OLD, write

LABELS = dict(baseline='Original',activity='Activity weighted',trace='Trace attenuation',
              inactive='Inactive block',importance='Sensitivity',functional='One-sided',
              permuted='One-sided shuffled',balanced='Symmetric',selective='Selective',
              scrambled='Selective shuffled',ewc='Online EWC',si='Synaptic Intelligence')


def forest(data):
    colors = ('#17334a','#006b62','#76470d')
    doc = ['<svg xmlns="http://www.w3.org/2000/svg" width="1250" height="695" viewBox="0 0 1250 695" role="img">',
           '<title>Motor memory across 100 paired seeds</title>',
           '<desc>Pointwise 95% paired bootstrap intervals for frozen return, motor deterioration and new skill acquisition relative to the original.</desc>',
           '<rect width="1250" height="695" fill="#fff"/>',
           '<g font-family="Helvetica Neue,Arial,sans-serif" fill="#183346">']
    def txt(x,y,value,size=14,weight=400,anchor='start',color=colors[0]):
        doc.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" fill="{color}">{escape(str(value))}</text>')
    def line(x,y,x2,y2,color,w=1):
        doc.append(f'<line x1="{x:.2f}" y1="{y:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{color}" stroke-width="{w}"/>')
    txt(22,37,'Motor memory after conflicting training',26,700)
    txt(22,64,'Means and pointwise 95% bootstrap intervals  /  100 paired seeds  /  return per 24 decisions',16)
    cells = [('Frozen return','summary','return','Higher is better'),
             ('Deterioration','summary','deterioration','Earlier weights minus current  ·  lower is better'),
             ('New skill acquisition','vs_baseline','acquisition','Change from original  ·  higher is better')]
    for i,a in enumerate(ARMS):
        y = 159+37*i
        if i%2==0:
            doc.append(f'<rect x="14" y="{y-17}" width="1222" height="35" fill="#f1f5f7"/>')
        txt(22,y+5,LABELS[a],15,700 if a in ('baseline','selective') else 400)
    for j,(title,group,k,subtitle) in enumerate(cells):
        x0 = 222+340*j
        txt(x0,106,title,18,700)
        txt(x0,128,subtitle,13)
        ms = [data[a][group][k] for a in ARMS]
        step = .25 if max(m['hi'] for m in ms)-min(m['lo'] for m in ms)<1.25 else .5
        low = min(-1,math.floor(min(m['lo'] for m in ms)/step))
        high = max(1,math.ceil(max(m['hi'] for m in ms)/step))
        project = lambda v: x0+240*(v/step-low)/(high-low)
        for t in range(low,high+1):
            x = project(t*step)
            line(x,142,x,584,'#9aabb2' if t==0 else '#d4dfe5',1.5 if t==0 else 1)
            txt(x,606,f'{t*step:g}',13,400,'middle')
        for i,(a,m) in enumerate(zip(ARMS,ms)):
            y=159+37*i
            color = colors[1] if a=='selective' else colors[2] if a=='baseline' else colors[0]
            line(project(m['lo']),y,project(m['hi']),y,color,2.5)
            doc.append(f'<circle cx="{project(m["mean"]):.2f}" cy="{y}" r="4.7" fill="{color}"/>')
            txt(x0+305,y+5,f"{m['mean']:+.2f}",14,500,'end',color)
    txt(22,645,'A smaller deterioration score can reflect weak initial learning. Read it alongside acquisition and frozen return.',16,600)
    txt(22,670,'The selective arm was specified in advance. Each panel uses its own labeled scale. Corrected tests appear in the tables.',14)
    doc.append('</g></svg>')
    write(ROOT/'motor.svg','\n'.join(doc).encode())


def render():
    locked=json.loads((ROOT/'final-statistics.json').read_text())
    data=locked['arms']
    forest(data)
    suppl=json.loads((ROOT/'supplement.json').read_text())['arms']
    audit=json.loads((ROOT/'audit'/'summary.json').read_text())
    lines=['# Motor memory | full numerical results','',
           'All 100 paired seed histories. Pointwise 95% bootstrap intervals in brackets. Return units are per 24 decisions. '
           'A checkpoint number is the zero-based stage just completed, and the following letter gives the tested rule.','']
    def section(name):
        lines.extend(['## '+name,''])
    def table(header,rows):
        lines.append('| '+' | '.join(header)+' |')
        lines.append('|'+'|'.join(['---']+['---:']*(len(header)-1))+'|')
        lines.extend('| '+' | '.join(row)+' |' for row in rows)
        lines.append('')
    def ci(v):
        return f"{v['mean']:+.4f} [{v['lo']:+.4f}, {v['hi']:+.4f}]"
    def panel(name,cols,keys,field='summary'):
        section(name)
        table(['Arm',*cols],([LABELS[a]]+[ci(data[a][field][k]) for k in keys] for a in ARMS))
    panel('Primary motor-memory probes',['Frozen return','Earlier banks','Deterioration','Forced loss'],
          ['return','historical','deterioration','forced_drop'])
    section('Deterioration and its reference')
    lines.extend(['Deterioration is signed. A reduction greater than one means the sign reversed. An undefined ratio has an unreliable reference denominator. Forced loss keeps the previously dominant bank fixed.',''])
    table(['Arm','Deterioration reduction fraction','Change in frozen return','Change with earlier banks','Change in forced loss'],
          ([LABELS[a],ci(data[a]['reduction']) if data[a]['reduction'] else 'undefined']+
           [ci(data[a]['vs_baseline'][k]) for k in ('return','historical','forced_drop')] for a in ARMS))
    panel('Acquisition and adaptation',['First A','First B','First C','B and C mean','Early switching'],
          ['normal','1B.auto','4C.auto','acquisition','adaptation'])
    panel('Changes from baseline',['First A','First B','First C','B and C mean','Early switching'],
          ['normal','1B.auto','4C.auto','acquisition','adaptation'],'vs_baseline')
    panel('Final performance and delay',['Last A','Final B','Final C','Final mean','Delay acquisition','Delay retention'],
          ['late_A','5B.auto','5C.auto','final','delay_acquisition','delay'])
    for i,k in CELLS:
        name=f'{i}{"ABC"[k]}'
        modes = ['auto','path0','path1']+(['old','gap','forced_drop'] if (i,k) in OLD else [])
        panel('Checkpoint '+name,modes,[name+'.'+m for m in modes])
    section('Exploratory behavioral summaries')
    lines.extend(['Positive fraction counts seed averages above zero. Clipped loss floors each historical difference at zero before averaging. Weight columns refer to final occupied motor contacts.',''])
    metrics=['positive','clipped_loss','mean_abs_weight','saturation','max_probability','paid','walls']
    table(['Arm',*metrics],([LABELS[a]]+[f"{suppl[a][k]:.5f}" for k in metrics] for a in ARMS))
    section('Runtime and memory')
    table(['Arm','Training CPU s','Study CPU s before compression','Total CPU s','Peak RSS MiB','Extra array bytes'],
          ([LABELS[a]]+[ci(data[a]['summary'][k]) for k in ('training_cpu','model_cpu','cpu')]+
           [f"{data[a]['peak_rss']:.2f}",str(int(data[a]['summary']['extra_bytes']['mean']))] for a in ARMS))
    section('Baseline synapse audit')
    table(['Measurement','Mean [95% CI]'],([k,ci(v)] for k,v in audit['summary'].items() if '.' not in k))
    def tests(d):
        table(['Contrast','Mean [95% CI]','Paired d','Raw p','Holm p'],
              ([k,ci(m),'—' if m['dz'] is None else f"{m['dz']:.4f}",f"{m['p']:.6f}",f"{m['holm']:.6f}"] for k,m in d.items()))
    section('Audit contrasts')
    tests(audit['contrasts'])
    section('Controller contrasts')
    lines.extend(['NI contrasts have the margin added. For halve, a positive score favors reducing the signed loss by more than half. For reduce and between-arm deterioration contrasts, a positive score means less loss. See the protocol for all definitions.',''])
    tests(locked['tests'])
    write(ROOT/'tables.md',('\n'.join(lines)+'\n').encode())
    stream=io.StringIO()
    writer=None
    for s in FINAL:
        for a in ARMS:
            row=json.loads((ROOT/'final'/a/f'{s}.json').read_text())
            if writer is None:
                writer=csv.DictWriter(stream,fieldnames=['seed','arm']+[k for k in row if k not in ('seed','arm')])
                writer.writeheader()
            writer.writerow(row)
    write(ROOT/'seed-results.csv',stream.getvalue().encode())


if __name__=='__main__':
    render()
