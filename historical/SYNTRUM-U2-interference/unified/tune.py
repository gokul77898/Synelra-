from unified.core import *
def dev(s):
    tr,te=setdata(s,2);t=mix(s,cat(tr),0)
    iid=mix(s,cat([tape(s,q,96,311,1) for q in ids]),95)
    result={}
    for coef,rate in [(0,.043),(.4,.043),(1,.043),(.4,.023),(1,.023)]:
        w,p=init(s)
        p[:,:15]*=coef
        arm='full' if coef else 'blind'
        run((w,p),t,True,arm,rate)
        for k,z in enumerate([te,iid]):
            l=run((w.copy(),p),z,False,arm)[0]
            result[f'{coef}-{rate}-{k}']=list(scores(z,l))
    return result
if __name__=='__main__':
    with ProcessPoolExecutor(3) as p:vs=list(p.map(dev,range(291010,291016)))
    Path('tune.json').write_text(json.dumps(vs))
    for k in vs[0]:print(k,np.mean([v[k] for v in vs],0).round(3))
