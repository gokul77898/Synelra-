"""Recreate the human-readable tables and joint-success heatmap."""
from experiments.reuse_stats import *
def wilson(x,n):
    z=1.95996398454
    center=(x+z*z/(2*n))/(1+z*z/n)
    spread=z*np.sqrt((x*(1-x)+z*z/(4*n))/n)/(1+z*z/n)
    return center-spread,center+spread
arms=dict(fixed2='Original two pathways',adaptive='Autonomous expansion',protected8='Protected fixed eight',
          noswap='Expansion, no pruning',error='Error-only recruitment',fixed4='Fixed four',
          reuse='Circuit reuse',equal='Fixed, active count matched',open='Fixed, all contacts open',
          nogrow='No residual contacts',untied='No shared motor contribution')
def fmt(x):return f'{x:.3f}' if np.isfinite(x) else 'undefined'
def generate():
    registration()
    d=json.loads((OUT/'final-statistics.json').read_bytes())
    seeds,v=load_values('final')
    lines=['# Estimates and tests','',
       'Paired sample of 100 seeds. Pointwise percentile bootstrap intervals. Blank p values are descriptive. All 181 tests share the Holm correction. Majority rows subtract 0.5 and preservation rows include the registered margins. See the scaling table for Wilson intervals.','',
       '| Metric | Mean | Lower | Upper | Raw p | Holm p |','|---|---:|---:|---:|---:|---:|']
    for key,r in d.items():
        lines.append('| '+key+' | '+' | '.join(f'{r[k]:.6f}' if k in r else '' for k in ('mean','lo','hi','p','holm'))+' |')
    (OUT/'tables.md').write_text('\n'.join(lines)+'\n')
    rows=['# Scaling and utilization','',
          '100 seeds per row. Joint success counts with 95% Wilson bounds in percent. Ratios use pooled totals. CPU is the training kernel alone. Transfer is measured in episode return. Links count direct and gated motor connections with tied copies. Storage is reserved controller state in bytes.','']
    with (OUT/'scaling.csv').open('w') as f:
        w=csv.writer(f)
        w.writerow('arm rules joint_pct lower upper fraction retained acquired mean params links bytes train_ms ms_per_acquired bytes_per_retained links_per_retained params_per_retained forward backward onset growth swaps'.split())
        for name,title in arms.items():
            rows.extend(['## '+title,'','| Rules | Joint % [95%] | Retained % | Count | Acquired | Frozen | Bytes/retained | Links/retained | Params/retained | ms/acquired | Forward | Backward | Onset |','|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|'])
            for k in STAGES:
                def m(key):return d[f'{name}_{k}_'+key]['mean']
                x=m('joint');lo,hi=wilson(x,100)
                assert abs(lo)<=1.00001
                ratio=lambda a,b:m(a)/m(b) if m(b) else np.nan
                cost=ratio('seconds','acquired')*1000
                B,L,P=[ratio(z,'retained') for z in ('storage','links','params')]
                w.writerow([name,k,100*x,100*max(0,lo),100*hi,m('fraction'),m('retained'),m('acquired'),m('mean'),m('params'),m('links'),m('storage'),1000*m('seconds'),cost,B,L,P,m('forward'),m('backward'),m('latency'),m('growth'),m('swaps')])
                rows.append(f'| {k} | {x*100:.0f} [{max(lo,0)*100:.1f}, {hi*100:.1f}] | '+' | '.join(map(fmt,[m('fraction')*100,m('retained'),m('acquired'),m('mean'),B,L,P,cost,m('forward'),m('backward'),m('latency')]))+' |')
            rows.append('')
    (OUT/'scaling.md').write_text('\n'.join(rows))
    svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1160" height="740" viewBox="0 0 1160 740"><title>Frozen behavior across motor remappings</title><rect width="1160" height="740" fill="#fafbf8"/>']
    def label(x,y,text,size=16,weight=400,anchor='start',tint='#132b3b'):
        svg.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" fill="{tint}" font-size="{size}" font-family="Helvetica,Arial,sans-serif" font-weight="{weight}">{text}</text>')
    label(32,46,'How often did the network succeed on every rule?',29,700)
    label(32,79,'Seeds with positive frozen return on all tested mappings, out of 100. Routing activity can change during the probe.',17)
    label(32,126,'Controller',16,600)
    for j,k in enumerate(STAGES):label(360+j*100,126,f'{k} rules',16,600,'middle')
    for i,(arm,title) in enumerate(arms.items()):
        y=140+i*46+(14 if i>=6 else 0)
        label(32,y+27,title,16,700 if arm=='reuse' else 400)
        for j,k in enumerate(STAGES):
            x=360+j*100
            n=d[f'{arm}_{k}_joint']['mean']
            svg.append(f'<rect x="{x-48}" y="{y}" width="96" height="42" rx="3" fill="#00645d" fill-opacity="{.04+.96*n:.3f}"/>')
            label(x,y+28,round(100*n),18,600,'middle','#ffffff' if n>.57 else '#132b3b')
    label(32,697,'Each stage adds distinct permutations. The final column exhausts all permutations of the same four motor commands.',16)
    label(32,723,'The experiment cannot identify 24 separately stored memories from successful frozen performance alone.',15)
    svg.append('</svg>')
    (OUT/'scaling.svg').write_text('\n'.join(svg))
if __name__=='__main__':generate()
