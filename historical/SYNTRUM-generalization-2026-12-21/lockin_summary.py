"""Descriptive counts from the Python rerun and first-reversal curves."""
from experiments.lockin import *
import pickle,zlib,csv
def main():
    for name in ['base','primary']:
        rows=[]
        for seed in FINAL:
            p=ROOT/'original'/f'{seed}-{name}'
            scores=json.loads(p.with_suffix('.json').read_bytes())
            assert digest(p.with_suffix('.pklz'))==scores['sha']
            d=pickle.loads(zlib.decompress(p.with_suffix('.pklz').read_bytes()))
            rows.append([min(scores['r10'],scores['r11'])>0,*[latency(d[i][1]) for i in range(4)]])
        print(name,'joint count',sum(x[0] for x in rows),'latencies',np.mean(rows,0)[1:],
              'no positive window',(np.array(rows)[:,1:]==241).sum(0))
if __name__=='__main__':main()
