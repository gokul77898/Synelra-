# Next executable diagnostic

> Public documentation excerpt from the local experiment record, 26 December 2026. Numerical findings are preserved; personal filesystem paths and links to withheld artifacts were sanitized. Raw data, checkpoints, source archives and private logs are not included. This release does not independently replay the experiments.


Keep U5.4 and U5.5 as references. The immediate question is how much information is available **at the moment of the first motor decision**, before attaching another protective or timing mechanism.

In the documented Python environment run this read-only diagnostic from the evidence directory. It reports the share of delayed rewards going to older encounters when the source was present and when it was absent, then the observed cost of conflicting first-motor requirements.

```zsh
python - <<'PY'
import csv
for stage in ['final','rep']:
    for name,keys in [('leakage',['n','stored','won','stale_absent','stale_present']),('mapping',['trials','wins'])]:
        with open('evidence/'+name+'55'+stage+'.csv') as f:
            rows=[x for x in csv.DictReader(f) if x['arm']=='u55']
        for match in (['0','1'] if name=='mapping' else ['all']):
            g=[x for x in rows if x.get('match','all')==match]
            print(stage,name,match,{k:sum(float(r[k]) for r in g) for k in keys})
PY
```

Before another model change, preregister a paired information test. Replay the same pre-choice neural state with two identical observed histories and identical clocks. Change only the unseen rule governing payment. Verify identical first actions. For incompatible goals, a single motor cannot earn both rewards. Estimate the attainable first-decision ceiling for a specified randomized distribution using only observable histories and report the effect of a legitimate preceding observation in a separate experimental environment. Keep the six historical tasks intact. Then test whether a learned prediction of outcome completion reduces stale competition within four slots, under genuine and shuffled feedback. No resets, known encounter lengths or true source times may enter learning. Require replicated improvement in behavior as well as timing and preserve navigation. Use separate development and fresh locked seeds.
