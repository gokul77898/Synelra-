from experiments.expansion import *
if __name__=='__main__':
    build()
    with ProcessPoolExecutor(4) as pool:rows=list(pool.map(pilot,DEV))
    for name in rows[0]:print(name,np.mean([x[name] for x in rows],0).round(2).tolist())
