"""Independent checks of archived sensory, motor, memory and frozen probe records.

Run only on trusted local pickle archives. The historical freeze guard is checked at
both archived endpoints. Runtime assertions between them are recorded as counts.
"""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
import pickle
import time
import zlib

import numpy as np
from experiments import motor_trial as trial, motor_verify as check
from experiments.diagnosis_trial import layouts, fingerprint, write
from experiments.diagnosis_verify import require, exact, close, verify_guard, verify_race
from experiments.diagnosis_world import world, SEQUENCE
from experiments.discovery_tasks import design
from experiments.react_trial import ROOT, ARMS, SEEDS, GROUP, HELD, PROBES, collect, measure
from syntrum.diagnosis import frozen, guard
from syntrum.motor import Motor
from syntrum.retrieval import Retrieval


HISTORICAL = ('baseline', 'importance', 'ewc', 'si')
KINDS = ('sham', 'uniform', 'reactivation', 'continued', 'stimulation')
FIELDS = {'id','obs','pre','action','prediction','reward','prob','route','cue','gap'}


def memories(b, tape, steps, delay, counts, cue_tape, expected):
    """Recover every populated record from independently recorded training decisions."""
    require(b.steps == steps and b.filled == min(192, steps), 'buffer clock')
    require(b.memory.shape == (192,2) and b.recent.shape == (24,2),
            'episodic capacity changed')
    require(b.memory.dtype == b.recent.dtype and set(b.memory.dtype.names) == FIELDS
            and not b.memory.dtype.hasobject, 'unexpected experience data')
    require(not np.shares_memory(b.memory,b.recent), 'aliased buffers')
    m = b.memory[:b.filled]
    exact(b.memory[:,1]['id'],expected[steps],'mismatch with seeded reservoir schedule')
    require(not b.memory[b.filled:].view('u1').any(), 'unused reservoir payload')
    last = np.arange(steps-23,steps+1)
    exact(b.recent[(last-1)%24,1]['id'],last,'circular chronology')
    packets = np.concatenate((m,b.recent))
    ids = packets[:,1]['id'].astype(int)
    require((ids>0).all() and (ids<=steps).all(), 'future or missing event')
    lag = np.zeros_like(ids) if delay else np.where((ids-1)%24==0,0,ids-1)
    exact(packets[:,0]['id'],lag,'temporal edge crossed an episode boundary')
    missing = packets[packets['id']==0]
    require(not missing.view('u1').any(), 'nonzero missing predecessor')
    samples = packets[packets['id']>0]
    observed = tape[samples['id'].astype(int)-1]
    exact(samples['action'],observed['action'],'remembered motor command')
    exact(samples['reward'],observed['success' if delay else 'reward'],'remembered reward')
    close(samples['prediction'],observed['prediction'],'remembered prediction')
    close(samples['route'],observed['routing' if delay else 'route'],'remembered route')
    exact(samples['pre'],np.rint(3*observed['pre'].astype(float))/3,'remembered firing')
    if delay:
        rates = np.exp(observed['potential'])
        probabilities = rates/rates.sum(-1,keepdims=True)
        require((samples['obs']==-1).all(),'nonblank delay decision')
        exact(samples['gap'],observed['gap'],'remembered delay length')
        exact(samples['cue'],cue_tape[samples['id'].astype(int)-1],'remembered sensory cue')
    else:
        require((samples['cue']==-1).all() and not samples['gap'].any(),'extra cue in navigation')
        exact(samples['obs'],observed['obs'],'remembered observation')
        probabilities = observed['motor_p']
    exact(samples['prob'].astype('f4'),probabilities.astype('f4'),'remembered response')
    counts['delay_memory_records' if delay else 'navigation_memory_records'] += len(samples)
    counts['buffer_checkpoints'] += 1


def schedule(seed, n):
    """Predict reservoir membership and available replay candidates from RNG state alone."""
    reservoir=np.zeros(192,dtype='i4')
    memory=np.random.default_rng([seed,18101])
    selection=np.random.default_rng([seed,18102])
    snapshots={}
    pools=[]
    for t in range(1,n+1):
        if t%6==0:
            indices=selection.integers(min(192,t-1),size=8)
            keys=selection.standard_exponential(8)
            draw=selection.random()
            selection.permutation(12)
            pools.append((reservoir.copy(),indices,keys,draw))
        j=t-1 if t<=192 else memory.integers(t)
        if j<192:
            reservoir[j]=t
        if t in (160,320,576,960,1344,1728,2112,2496):
            snapshots[t]=reservoir.copy()
    return snapshots,tuple(np.array(s) for s in zip(*pools,strict=True))


def audit_writes(records, arm, tape, checkpoints, delay, pool, counts):
    """Validate candidate availability and replayed scalar signals on every write."""
    t=np.arange(6,tape.size+1,6)
    exact(records['step'],t,'replay opportunity schedule')
    ids=records['id']
    slots=records['slot']
    require(((ids>0)&(ids<t)).all(),'replay of future or present event')
    require(((slots>=0)&(slots<192)).all(),'invalid reservoir slot')
    ix=np.arange(t.size)
    available,candidates,keys,draw=pool
    exact(available[ix,slots],ids,'recalled event unavailable')
    rewards=tape['success' if delay else 'reward']
    exact(records['reward'],rewards[ids-1],'replayed rewards')
    exact(records['delta'],rewards[ids-1]-tape['prediction'][ids-1],'replayed errors')
    if arm in ('none','uniform'):
        exact(slots,candidates[:,0],'uniform selection')
    elif arm in ('surprise','reward'):
        coords=available[ix[:,None],candidates]-1
        value=rewards[coords].astype(float)
        if arm=='surprise':
            value-=tape['prediction'][coords]
        choice=np.argmin(keys/(.01+np.abs(value)),axis=1)
        exact(slots,candidates[ix,choice],'priority selection')
    elif arm=='success':
        eligible=(available>0)&(rewards[available-1]>0)
        rank=(draw*eligible.sum(1)).astype(int)
        choice=np.argmax(eligible.cumsum(1)>rank[:,None],axis=1)
        exact(slots,np.where(eligible.any(1),choice,candidates[:,0]),'success selection')
    else:
        require((slots[:,None]==candidates).any(1).all(),'outside candidate pool')
    for name in ('p','l1','oldkl','newkl','change'):
        require(np.isfinite(records[name]).all(),'nonfinite '+name)
    require((records['p']>0).all(),'nonpositive probabilities')
    close(records['p'].sum(1),1.,'motor normalization')
    require((records['l1']>=0).all() and ((records['change']>=0)&(records['change']<=1)).all(),
            'weight or probability displacement')
    if arm=='none':
        require(not records['l1'].any() and not records['change'].any(),'suppression failed')
    for b in checkpoints:
        total=b.steps//6
        require(b.slots==total and b.writes==np.count_nonzero(records['l1'][:total]),'write count')
        exact(b.last_report,records[total-1:total],'last write record')
        if b.steps%6==0:
            item=tape[ids[total-1]-1]
            x=np.rint(item['pre'].astype(float)*3)/3
            pi=np.exp(x@np.einsum('k,kij->ij',item['routing' if delay else 'route'],b.bank))
            close(b.last_report['p'][0],pi/pi.sum(),'recalled final motor probability')
    counts['delay_replay_slots' if delay else 'navigation_replay_slots'] += len(records)
    counts['nonzero_replay_writes'] += int(np.count_nonzero(records['l1']))


def verify_probe(q, parent, rule, seed, held, clocks, traces, counts, replay, prefix):
    brain = frozen(parent,'auto',[seed,GROUP,25])
    verify_guard(q,brain,25*HELD)
    log = q['log']
    check.check_world(log,held,rule,replay)
    verify_race(log,brain,clocks)
    check.check_gate(log,brain)
    exact(q['end_route'],log['route'][-1,-1],'terminal route')
    traces.append(log)
    counts[prefix+'_decisions'] += log.size
    counts[prefix+'_probes'] += 1
    counts[prefix+'_reported_checks'] += q['checks']


def replay_match(b,c):
    require(guard(b)==guard(c),'deterministic checkpoint')
    exact(b.routing,c.routing,'deterministic route')
    exact(b.weight,c.weight,'deterministic motor mixture')


def compare_replay(d, counts):
    rerun = collect(d['seed'],d['arm'])
    for x,y in zip(d['training'],rerun['training'],strict=True):
        exact(x,y,'training replay')
    for b,c in zip(d['parents']+d['delay']['checkpoints'],
                   rerun['parents']+rerun['delay']['checkpoints'],strict=True):
        replay_match(b,c)
    for key in PROBES:
        exact(d['probes'][key]['log'],rerun['probes'][key]['log'],'frozen replay')
    for key in ('training','probes'):
        exact(d['delay'][key],rerun['delay'][key],'delayed replay')
    if d['arm'] not in HISTORICAL:
        exact(d['records'],rerun['records'],'replayed write records')
        exact(d['delay']['records'],rerun['delay']['records'],'replayed delayed writes')
    if d['arm']=='none':
        for key,q in d['offline'].items():
            other = rerun['offline'][key]
            replay_match(q['parent'],other['parent'])
            exact(q['records'],other['records'],'offline writes replay')
            for which in ('current','old'):
                exact(q[which]['log'],other[which]['log'],'offline branch replay')
            counts['full_offline_replays'] += 1
    counts['full_trial_replays'] += 1


def matched_control(importance,none,counts):
    """A zero-write control must be behaviorally identical to historical importance."""
    for x,y in zip(importance['training'],none['training'],strict=True):
        exact(x,y,'zero-write training different')
        counts['identical_navigation_training'] += x.size
    for b,c in zip(importance['parents']+importance['delay']['checkpoints'],
                   none['parents']+none['delay']['checkpoints'],strict=True):
        for name in ('contacts','weight','routing','bank','bank_tag','protect_evidence',
                     'models','model_offset','model_loss','predictor','drive','steps'):
            exact(getattr(b,name),getattr(c,name),'zero-write state '+name)
    for key in PROBES:
        x = importance['probes'][key]['log']
        exact(x,none['probes'][key]['log'],'zero-write held behavior')
        counts['identical_navigation_held'] += x.size
    for key in ('training','probes'):
        exact(importance['delay'][key],none['delay'][key],'zero-write delayed behavior')
        counts['identical_delay_'+key] += importance['delay'][key].size


def replay_divergence(mem,bank):
    # Independent reconstruction of KL for occupied reservoir endpoints.
    logits=np.einsum('ni,nki->nk',mem['pre'],np.einsum('nj,jik->nki',mem['route'],bank))
    response=np.exp(logits)
    response/=response.sum(1,keepdims=True)
    return (mem['prob']*(np.log(mem['prob'])-np.log(response))).sum(1).mean()


def offline(d, mask, held, clocks, traces, counts, replay):
    require(set(d['offline'])=={(i,k) for i,_ in trial.RETURNS for k in KINDS},
            'missing offline intervention')
    for i,old_rule in trial.RETURNS:
        for mode in KINDS:
            q=d['offline'][i,mode]
            b=q['parent']
            p=d['parents'][i]
            check.topology(b,mask)
            for field in ('steps','filled','memory','recent','routing','predictor','models',
                          'model_offset','model_loss','drive','contacts'):
                exact(getattr(p,field),getattr(b,field),'offline change in '+field)
            require(np.isfinite(q['cpu']) and q['cpu']>0,'offline timing')
            rec=q['records']
            require(len(rec)==24 and b.slots==p.slots+24 and
                    (rec['step']==p.steps).all(),'offline learning budget')
            require(b.noise.bit_generator.state==p.noise.bit_generator.state,'motor RNG advanced offline')
            exact(b.last_report,rec[-1:],'offline terminal report')
            if mode=='continued':
                source=p.recent[(p.steps+np.arange(24))%24,1]
            else:
                require(((rec['slot']>=0)&(rec['slot']<p.filled)).all(),'offline memory index')
                source=p.memory[rec['slot'],1]
            exact(rec['id'],source['id'],'offline replay membership')
            exact(rec['reward'],source['reward'],'offline replay reward')
            exact(rec['delta'],source['reward']-source['prediction'],'offline replay delta')
            mem=p.memory[:p.filled,1]
            close(q['kl'],replay_divergence(mem,b.bank)-replay_divergence(mem,p.bank),'offline KL')
            close(q['l1'],np.abs(b.bank-p.bank).sum(),'offline displacement')
            counts['offline_replay_slots'] += len(rec)
            for which,k in (('old',old_rule),('current',SEQUENCE[i])):
                verify_probe(q[which],trial.convert(b),k,d['seed'],held,clocks,
                             traces,counts,replay,'offline')
            if mode=='sham':
                exact(p.bank,b.bank,'sham motor change')
                exact(q['old']['log'],d['probes'][i,old_rule,'auto']['log'],
                      'unmatched sham branch')
            counts['offline_forks'] += 1


def verify_one(job):
    phase,seed=job
    counts,files=Counter(),{}
    starts=[[world(seed,i,ep,False) for ep in range(24 if i==0 else 16)] for i in range(6)]
    held=layouts(seed,GROUP,HELD)
    clocks=np.stack([np.random.default_rng([seed,GROUP,j,26]).standard_exponential((24,4))
                     for j in range(HELD)])
    rng=np.random.default_rng([seed,900])
    symbols,gaps=np.array([(rng.integers(4),rng.choice([3,5,6])) for _ in range(320)]).T.reshape(2,2,160)
    cues,_=design(seed)
    cue_tape=np.column_stack((np.repeat(cues[:2],160,axis=0),symbols.ravel()//2,symbols.ravel()%2))
    nav_snapshots,nav_pool=schedule(seed,2496)
    delay_snapshots,delay_pool=schedule(seed,320)
    mask=Retrieval(seed,2).contacts
    require(mask.sum()==30 and mask.shape==(12,4),'initial motor budget')
    replay=seed%25==0
    pair={}
    for arm in ARMS:
        path=ROOT/phase/arm/str(seed)
        payload=path.with_suffix('.pklz').read_bytes()
        meta=path.with_suffix('.json').read_bytes()
        row=json.loads(meta)
        require(row['sha256']==sha256(payload).hexdigest() and row['size']==len(payload),'checksum')
        d=pickle.loads(zlib.decompress(payload))
        require(row['seed']==d['seed']==seed and row['arm']==d['arm']==arm,'identity')
        require(d['signatures']==list(map(fingerprint,held)),'held fingerprints')
        require(set(d['probes'])==set(PROBES),'probe set')
        require(row['training_cpu']==d['training_cpu']
                and 0<row['training_cpu']<=row['model_cpu']<=row['cpu']
                and row['elapsed']>0 and row['rss']>0,'timing or memory')
        if arm in HISTORICAL:
            require(len(d['records'])==0 and row['replay_seconds']==0,'unexpected baseline replay')
        else:
            require(0<row['replay_seconds']<=row['training_cpu'],'replay timing')
        for name,v in measure(d).items():
            require(np.isfinite(v) and row[name]==v, 'reconstructed metric '+name)
            counts['metrics'] += 1
        for b in d['parents']+d['delay']['checkpoints']:
            if arm in HISTORICAL:
                require(type(b) is (Retrieval if arm=='baseline' else Motor)
                        and getattr(b,'protect_arm','baseline')==arm,'reference identity')
            else:
                require(b.protect_arm=='importance' and b.mode==arm,'reactivation condition')
        check.training(d,starts,mask,counts,False)
        check.delayed(d,mask,counts,symbols,gaps)
        if arm not in HISTORICAL:
            nav=np.concatenate(d['training']).reshape(-1)
            for i,b in enumerate(d['parents']):
                memories(b,nav,576+384*i,False,counts,None,nav_snapshots)
            audit_writes(d['records'],arm,nav,d['parents'],False,nav_pool,counts)
            delay=d['delay']['training'].reshape(-1)
            for i,b in enumerate(d['delay']['checkpoints']):
                memories(b,delay,160*(i+1),True,counts,cue_tape,delay_snapshots)
            audit_writes(d['delay']['records'],arm,delay,d['delay']['checkpoints'],True,delay_pool,counts)
        traces=list(d['training'])
        for (i,k,m),q in d['probes'].items():
            b=trial.source(d['parents'],i,k,m)
            idx=i if m=='auto' else max(j for j in range(i) if SEQUENCE[j]==k)
            exact(b.bank,d['parents'][idx].bank,'motor source')
            for key in ('models','model_offset','model_loss','drive','routing','predictor'):
                exact(getattr(b,key),getattr(d['parents'][i],key),'frozen source '+key)
            verify_probe(q,b,k,seed,held,clocks,traces,counts,replay,'frozen_nav')
        if arm=='none':
            offline(d,mask,held,clocks,traces,counts,replay)
        if arm in ('none','importance'):
            pair[arm]=d
        check.check_sensory(np.concatenate(traces))
        if replay:
            compare_replay(d,counts)
        files[arm]=dict(pklz=row['sha256'],json=sha256(meta).hexdigest())
        counts['archives'] += 1
    matched_control(pair['importance'],pair['none'],counts)
    return counts,files,[fingerprint(w) for stage in starts for w in stage],list(map(fingerprint,held))


def verify(phase,workers=3):
    tic=time.monotonic()
    seeds=list(SEEDS[phase])
    counts,files,training,held=Counter(),{},[],[]
    for a in ARMS:
        for ext in ('json','pklz'):
            require({p.stem for p in (ROOT/phase/a).glob('*.'+ext)}==set(map(str,seeds)),
                    'incomplete or unexpected seed list')
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for s,(c,h,t,w) in zip(seeds,pool.map(verify_one,[(phase,s) for s in seeds]),strict=True):
            counts.update(c)
            files[str(s)]=h
            training.extend(t)
            held.extend(w)
    overlap=len(set(training)&set(held))
    require(overlap==0,'held layout seen in training')
    return dict(phase=phase,passed=True,seeds=seeds,arms=list(ARMS),counts=dict(counts),
                sha256=files,workers=workers,wall_seconds=time.monotonic()-tic,
                training_unique=len(set(training)),held_unique=len(set(held)),overlap=overlap,
                replay_seeds=[s for s in seeds if s%25==0])


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('phase',choices=SEEDS)
    parser.add_argument('--workers',type=int,default=3)
    parser.add_argument('--check',action='store_true',help='Recheck without writing')
    args=parser.parse_args()
    result=verify(args.phase,args.workers)
    out=ROOT/(args.phase+'-verified.json')
    if args.check:
        saved=json.loads(out.read_bytes())
        for key in result.keys()-{'workers','wall_seconds'}:
            require(result[key]==saved[key],'verification record changed '+key)
    else:
        write(out,json.dumps(result,indent=1,allow_nan=False).encode())
    print('Verified',result['counts'],result['wall_seconds'],flush=True)
