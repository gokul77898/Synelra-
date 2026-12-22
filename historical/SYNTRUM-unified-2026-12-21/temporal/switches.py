from temporal.hazard import *
def unit(job):
    phase,s=job;r=root/phase
    if (r/f'{s}.json').exists():return
    tic=time.process_time()
    v,b=assay(s)
    v.update(cpu=time.process_time()-tic,rss=resource.getrusage(0).ru_maxrss)
    save(r,s,v,b);return s
if __name__=='__main__':
    lock()
    subprocess.run(['shasum','-a','256','-c','switches.lock'],check=True)
    for phase,n in [('switches',282000),('switchesrep',283000)]:
        v=batch(phase,n,unit)
        x={k+'gain':v[k]-v[k.replace('context','constant')] for k in v if k.startswith('context')}
        stats(v,x,phase)
        for k,a in x.items():print(k,round(a.mean(),5))
