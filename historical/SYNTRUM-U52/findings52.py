from trial52 import *
r=json.loads(Path('evidence/u52'+sys.argv[1]+'-stats.json').read_text())
def fmt(k):
 a=r[k];return '%.4f [%.4f,%.4f]'%(a['mean'],a['lo'],a['hi'])+(' p%g'%a['holm'] if 'holm' in a else '')
def sample(k):return round(r[k]['mean'],4)
for k in [*arms,'lag']:
 print(k,*(sample(k+h) for h in ['hit','FA','switchD','Csolo','Cfalse','Dheld','Dquietevent','Dquietacc','Ddistractevent','Ddistractacc',*['mix'+q for q in TASKS]]))
for k in 'intact disabled omit only continuous reversible selective uncertain accumulate contrary times bothswitchD bothhit bothFA bothCsolo bothCfalse bothDquietevent bothDonlineID bothDdistractevent bothDdistractaction bothDquietacc bothDdistractacc bothmixevent bothmixaction oldmixevent oldmixaction bothsame bothDhit bothmixcpu oldmixcpu'.split():print(k,fmt(k))
for k in r:
 if k.startswith(('preserve','goal','acrossID','lowFA','omitMinus','disabledMinus','bothswitchDMinus','bothhitMinus','bothCsoloMinus','bothDheldMinus','bothDquietaccMinus','oldFAMinus','oldCfalseMinus','dualheldMinus','bankheldMinus','tagheldMinus')):print(k,fmt(k))
for h in ['clean','missing','noise','contradict']:print(h,*[sample(k+h+q) for q in ['','alarm'] for k in ['old','mem']])
for k in ['current','dual','fast','slow','tag','bank']:print(k,*(sample(k+h) for h in ['held','quietacc','quietevent']))
for d in DELAYS: print(d,*(sample(k+'D'+h+str(d)) for k in ['old','both'] for h in ['quietacc','quietevent','distractacc','distractevent']))
