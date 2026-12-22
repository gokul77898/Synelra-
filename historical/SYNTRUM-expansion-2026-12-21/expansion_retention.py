"""Exploratory decomposition into immediate failure and loss of positive returns."""
from expansion_verify import read,ret
from experiments.expansion import ROOT,FINAL,SEQUENCE,WIDTHS,lock
import csv
from collections import defaultdict

def rows():
    for seed in FINAL:
        a,_=read(ROOT/'final'/str(seed))
        for arm in ['adaptive','fixed2','protected8','error','noswap']:
            for k in [*WIDTHS,9]:
                if k==9 and arm=='noswap':continue
                prefix=('seq_' if k==9 else '')+arm
                order=SEQUENCE if k==9 else range(k)
                for i in sorted(set(order)):
                    first=order.index(i)+1
                    earlier=f'{prefix}_k{first}r{i}' if k==9 or first in WIDTHS else f'{prefix}_t{first}_initial'
                    initial=ret(a[earlier+'_log'])
                    final=ret(a[f'{prefix}_k{k}r{i}_log'])
                    yield [seed,arm,k,i,initial,final,int(initial>0),int(final>0),int(initial>0 and final<=0),int(initial<=0 and final<=0)]
if __name__=='__main__':
    lock()
    groups=defaultdict(list)
    with open(ROOT/'retention.csv','w') as f:
        w=csv.writer(f)
        w.writerow('seed arm block rule initial final initially_positive positive lost failed_both'.split())
        for row in rows():
            w.writerow(row)
            groups[row[1],row[2],row[3] if row[2]==9 else 'all'].append(row[4:])
    print('arm, block, rule, count, initial, final, initial positive, final positive, lost, failed both')
    for key,g in groups.items():
        a,b,*counts=map(sum,zip(*g))
        print(*key,len(g),round(a/len(g),5),round(b/len(g),5),*counts)
