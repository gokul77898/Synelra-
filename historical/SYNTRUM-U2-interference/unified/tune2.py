from unified.core import *
def dev(s):
    tr,te=setdata(s,2);t=mix(s,cat(tr),0)
    result={}
    for coef,rate in [(.4,.043),(.4,.023),(.4,.014)]:
        w,p=init(s);p[:,:15]*=coef
        run((w,p),t,True,'full',rate)
        result[str(rate)]=list(scores(te,run((w,p),te)[0]))
    return result
if __name__=='__main__':
    build()
    with ProcessPoolExecutor(3) as p:vs=list(p.map(dev,range(291010,291016)))
    Path('tune2.json').write_text(json.dumps(vs))
    for k in vs[0]:print(k,np.mean([v[k] for v in vs],0).round(3))
