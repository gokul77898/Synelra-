"""Post hoc paired counterfactual diagnostics. No selection of winners or additional confirmatory tests."""
from diversity_verify import *
def inspect(seed):
    raw,d=read('final',seed);out=dict(seed=seed);save={}
    nav=environment(seed,0,20,TEST,2)
    def probe(m,name,tag):
        log,_,trace=play(m.copy(),name,0,nav,TEST,trace=True)
        save[tag]=log
        out[tag+'score']=unit(0,log)
        out[tag+'gain']=trace[:,:,34].mean()
        out[tag+'align']=float((trace[:,:,16:32].mean((0,1)).reshape(4,4).argmax(1)==nav[0][0,80:84]).mean())
        out[tag+'contrast']=m[113]-.5*(m[112]+m[114])
    for arm in TARGETS:
        before=raw[arm+'_learn9_state']
        for i in [0,7,9,10,11,12]:
            m=raw[f'{arm}_learn{i}_state']
            tag=arm+str(i)
            probe(m,arm,tag)
            assert np.array_equal(save[tag],raw[arm+f'_s{i}_A_log'])
            if i>9:
                copy=m.copy();copy[112:115]=before[112:115]
                probe(copy,arm,tag+'transplant')
        # Counterfactual paired cues. Exactly one symbol differs. At readout the observations are identical.
        for ch in 'BCF':
            q=TASKS.index(ch);orig=environment(seed,q,20,TEST,2)
            alt=orig[0].copy();alt[:,1]=(alt[:,1]+1)%4
            m=raw[arm+'_'+ch+'_solo_state']
            tag=arm+ch
            j={'B':-2,'C':-1,'F':-1}[ch]
            def respond(x):
                obs=[];probs=[]
                for i in range(TEST):
                    tape=(x[i:i+1],orig[1][i:i+1],orig[2][i:i+1])
                    log,_,z=play(m.copy(),arm,q,tape,1,trace=True)
                    obs.append(z[0,j,:12]);probs.append(z[0,j,12:16])
                return np.array(obs),np.array(probs)
            x,p=respond(orig[0]);y,l=respond(alt)
            save[tag]=np.hstack((x,y,p,l))
            out[tag+'same']=np.mean(np.all(x==y,axis=1))
            out[tag+'tv']=np.abs(p-l).sum(1).mean()*.5
    p=OUT/'diagnostic'/f'{seed}.npz'
    with p.open('xb') as f:np.savez_compressed(f,**save)
    out['sha']=digest(p)
    return out
if __name__=='__main__':
    registration();(OUT/'diagnostic').mkdir()
    with ProcessPoolExecutor(4) as pool:rows=list(pool.map(inspect,FINAL))
    with (OUT/'diagnosis.csv').open('x') as f:
        wr=csv.DictWriter(f,fieldnames=list(rows[0]));wr.writeheader();wr.writerows(rows)
    for k in list(rows[0])[1:-1]:print(k,np.mean([d[k] for d in rows]))
