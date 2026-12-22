"""Prospective development diagnostic. Track proactive interference at the synapse level."""
from unified.study import *
def drift(s):
    net=network(s);tr,te=data(s)
    t=mix(s,cat(tr),0);w,p=net;W=lib().state(2)
    rows=[]
    for step in range(0,len(t[0]),240):
        before=w.copy();base=run((w.copy(),p),te)[0]
        piece=pick(t,slice(step,step+240));run(net,piece,True)
        after=run((w.copy(),p),te)[0]
        # Diagnostic old/new readout swap leaves all other weights and transients matched.
        temp=w.copy();temp[:2*W]=before[:2*W]
        old=run((temp,p),te)[0]
        rows.append([step+len(piece[0]),np.linalg.norm(w[:W]-before[:W]),*scores(te,base),*scores(te,after),*scores(te,old)])
    r=ROOT/'driftdev';r.mkdir(exist_ok=True,parents=True)
    np.savez_compressed(r/f'{s}.npz',drift=rows,w=w,p=p)
if __name__=='__main__':
    checklock()
    for s in range(295000,295006):
        if not (ROOT/'driftdev'/f'{s}.npz').exists():drift(s)
