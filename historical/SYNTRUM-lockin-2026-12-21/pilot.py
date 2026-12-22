from experiments.lockin import *
if __name__=='__main__':
    build()
    with ProcessPoolExecutor(5) as pool:res=list(pool.map(evaluate,DEV))
    for k in res[0]:print(k,np.mean([d[k] for d in res],0).reshape(4,5).round(2).tolist())
