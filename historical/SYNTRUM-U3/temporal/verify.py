from temporal.sequence import *
import temporal.reliability as reliability
from experiments import reuse as rr
def load_data(phase,s):
    r=root/phase
    record=json.loads((r/f'{s}.json').read_text());assert record['seed']==s
    b=(r/f'{s}.zst').read_bytes()
    if 'raw_sha' in record:assert digest(b)==record['raw_sha']
    d=np.load(io.BytesIO(zstd.decompress(b)),allow_pickle=False)
    return d,record.get('v',record)
def verify(phase,start):
    checks=0;bounds=[]
    for s in range(start,start+100):
        d,v=load_data(phase,s)
        if phase in ['final','replication']:
            for t in ('BCDFH' if phase=='replication' else 'ABCDEFGH'):
                q=dv.TASKS.index(t);te=dv.environment(s,q,41,128,2)
                z=run(d[t+'dualw'],'dual',q,te)[0]
                assert np.array_equal(z,d[t+'dualtest']) and dv.unit(q,z)==v[t+'dual']
                checks+=1
            if s==start:
                raw={};new={};pulse_study(s,new,raw,phase=='replication')
                predict.study(s,raw)
                independent(s,new,raw,phase=='replication',v)
                for k,b in raw.items():assert np.array_equal(d[k],b),k
                print(phase,'full raw replay',len(raw))
        if phase in ['credit','repeat']:
            for t in 'BCDFH':
                q=dv.TASKS.index(t)
                z=play(d[t+'dynamicw'],q,dv.environment(s,q,46,128,2))[0]
                assert np.array_equal(z,d[t+'dynamictest']) and dv.unit(q,z)==v[t+'dynamic']
                checks+=1
        if phase in ['reliability','reliabilityrep']:
            for a in reliability.methods:
                w=d[a+'5w'];h,m,_=reliability.sim(w,a,0,dv.environment(s,0,99,96,2))
                assert np.array_equal(h[:,:,1],d[a+'5held']) and v[a+'5']==m[1]
                checks+=1
        if phase in ['series','seriesrep']:
            for a in ['base','replay','ewc']:
                w=d[a+'state'][:1300]
                results=[];first={}
                for q in [1,2,3,7]:
                    te=dv.environment(s,q,69,128,2)
                    key=a+dv.TASKS[d['order'][-1]]+'on'+dv.TASKS[q]
                    log,_,z=run(w,'dual',q,te,trace=True)
                    assert np.array_equal(log,d[key+'probe']);checks+=1
                    results.append(dv.unit(q,log))
                    if q in (3,7):
                        first[q]=np.stack([z[te[0][:,1]==i,0,36:][0] for i in range(4)])
                        if q==3:pay=te[0][0,80:84].copy()
                        else:nav=te[0][0,80:84].copy()
                assert np.array_equal(first[3],first[7])
                p=first[3];ok=(np.arange(4)[:,None]+nav[None,:])%4<2
                i=np.arange(4);conflict=(~ok[i,pay]).mean()
                best=1-.5*conflict
                reached=.5*(p[i,pay].mean()+(p*ok).sum(1).mean())
                assert reached<=best+1e-6 and np.isclose(np.mean(results),v[a+'end'])
                bounds.append((s,a,conflict,best,reached,*results))
        if phase=='history' and s==start:
            ss=rr.layouts(s)
            for a,k in [('reuse',24),('nogrow',24),('adaptive',3),('fixed2',2)]:
                w=d[a+str(k-1)];assert rr.sha(w)==v[a+'hash']
                for i,r in enumerate(d[a+'rules']):
                    assert np.array_equal(rr.play(w.copy(),a,ss,r,0,24)[0],d[f'{a}test{i}']);checks+=1
        d.close()
    if bounds:
        import csv
        with open(root/(phase+'-ambiguity.csv'),'w') as g:
            wr=csv.writer(g);wr.writerow('seed arm conflicting bound feasible B C D H'.split());wr.writerows(bounds)
        print(phase,'ambiguity base',np.array([k[2:] for k in bounds if k[1]=='base']).mean(0))
    print(phase,checks,'verified frozen probes')
if __name__=='__main__':
    lock()
    for p,s in [('history',260),('final',262),('replication',263),('credit',267),('repeat',268),('series',270),('seriesrep',271),('reliability',273),('reliabilityrep',274)]:
        verify(p,1000*s)
