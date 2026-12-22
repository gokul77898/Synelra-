from experiments.reuse import *
def pilot(seed):
    ss=layouts(seed);rules=order(seed)
    for arm in ['reuse','open','nogrow','untied']:
        s=fresh(seed,arm)
        for i,r in enumerate(rules):
            l=play(s,arm,ss,r,i*240,240,True)[0]
            if i+1 in STAGES:
                vals=[score(play(s.copy(),arm,ss,p,0,24)[0]).mean() for p in rules[:i+1]]
                print(seed,arm,i+1,np.round([np.mean(vals),min(vals),sum(x>0 for x in vals),s[166:214].sum(),*s[112:118]],2),flush=True)
if __name__=='__main__':
    build_all()
    for seed in list(DEV)[:3]:pilot(seed)
