from temporal.lab import *
def dev(seed):
    result={}
    tr=cues(seed,640)
    for a in names:
        w=init(seed,a);pulse(w,a,tr,True)
        for d in [0,1]:
            z=pulse(w,a,cues(seed,576,True,d))[0]
            result[a+str(d)]=z[:,1].reshape(9,-1).mean(1).tolist()
    for q in (1,2,3,5,7):
        tr=dv.environment(seed,q,0,2400,0);te=dv.environment(seed,q,20,256,2)
        for a in names[15:]+['plain','eligibility','silent','product','reuse','gru4']:
            w=init(seed,a)
            run(w,a,q,tr,True)
            l=run(w,a,q,te)[0]
            result[a+dv.TASKS[q]]=dv.unit(q,l)
            if q==1:result[a+'Bparts']=list(l[:,-2:,2].mean(0)/100)
    return result
if __name__=='__main__':
    build()
    with ProcessPoolExecutor(3) as p:results=list(p.map(dev,range(261000,261006)))
    Path('development.json').write_text(json.dumps(results))
    for k in results[0]:print(k,np.round(np.mean([r[k] for r in results],axis=0),3))
