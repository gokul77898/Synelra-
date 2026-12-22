"""Isolated historical hybrid smoke comparison. No hybrid import in the U1 controller."""
from unified.study import *
from syntrum.agent import Agent
import itertools,pickle
def setup():
    subprocess.run('clang++ -std=c++17 -O3 -ffp-contract=off -dynamiclib unified/hybrid_world.cpp -o unified/hybrid.dylib'.split(),check=True)
    l=ct.CDLL(str(Path('unified/hybrid.dylib').resolve()));p,i=ct.c_void_p,ct.c_int
    l.start_h.argtypes=[p,i];l.start_h.restype=p;l.end_h.argtypes=[p];l.observe_h.argtypes=[p,i,p]
    l.move_h.argtypes=[p,i,i];l.move_h.restype=ct.c_double
    return l
def hybrid(l,agent,t,train):
    log=np.zeros((len(t[0]),24,3),'h');o=np.zeros(4,'i')
    for e,(q,row) in enumerate(zip(*t[:2])):
        w=l.start_h(row.ctypes.data,int(q))
        try:
            for j in range(row[0]):
                l.observe_h(w,j,o.ctypes.data);obs=tuple(map(int,o));seq,f=agent.encode(obs,train)
                a=int(agent.act(seq,f,train))
                r=l.move_h(w,j,a);log[e,j]=[np.dot(o,[1,3,9,27]),a,round(r*100)]
                agent.prev=a
                if train:
                    nxt=None
                    if j+1<row[0]:
                        l.observe_h(w,j+1,o.ctypes.data);nxt=(tuple(map(int,o)),a)
                    agent.learn(seq,f,a,r,nxt)
        finally:l.end_h(w)
    return log
def test(l,s):
    a=Agent(s)
    for o in itertools.product(range(3),repeat=4):
        for j in [-1,0,1,2,3]:a.q[o,j]
    x=mix(s,cat([tape(s,q,6,680,0) for q in ids]),16)
    y=mix(s,cat([tape(s,q,6,681,2) for q in ids]),17)
    raw={};v={}
    raw['hybridtrain']=hybrid(l,a,x,True)
    def snapshot():
        return hashlib.sha256(pickle.dumps((a.q,a.head,a.model,a.brain.weight,a.brain.dst,a.pred_errors,a.mem))).hexdigest()
    h=snapshot();raw['hybrid']=hybrid(l,a,y,False);assert snapshot()==h
    v['hybrid']=scores(y,raw['hybrid']).tolist()
    for k,mode in [('trained','blind'),('disabled','disabled'),('random','random'),('randomized','blind')]:
        net=network(s)
        raw[k+'train']=run(net,x,True,mode)[0]
        if k=='randomized':
            w=net[0];W=lib().state(2);ix=np.where(w[W:2*W])[0]
            w[ix]=np.random.default_rng(s).permutation(w[ix])
        raw[k]=run(net,y,False,mode)[0];v[k]=scores(y,raw[k]).tolist()
    np.savez_compressed(ROOT/'hybrid'/str(s),**raw)
    return v
if __name__=='__main__':
    l=setup();(ROOT/'hybrid').mkdir(exist_ok=True)
    rows=[test(l,i) for i in range(293000,293010)]
    (ROOT/'hybrid'/'scores.json').write_text(json.dumps(rows))
    for k in rows[0]:print(k,np.mean([r[k] for r in rows],0))
