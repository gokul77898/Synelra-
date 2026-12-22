"""Descriptive address-level summaries, conditional on the randomly sampled mask."""
import csv
from collections import defaultdict
from statistics import mean
from pathlib import Path
from experiments.motor_trial import ROOT


def run():
    data = defaultdict(list)
    with (ROOT/'audit'/'contacts.csv').open() as source:
        for r in csv.DictReader(source):
            data[r['cell'],int(r['bank']),int(r['sensor']),int(r['motor'])].append(r)
    fields = ['support','damage_score','shared_score','prior','later','lesion','restore_damage','restore_shared']
    with (ROOT/'audit'/'addresses.csv').open('x', newline='') as target:
        w = csv.writer(target)
        w.writerow(['cell','bank','sensory','motor','seeds_with_contact']+['mean_'+k for k in fields])
        for k,rows in sorted(data.items()):
            w.writerow([*k,len(rows)]+[mean(float(r[f]) for r in rows) for f in fields])


if __name__=='__main__':
    run()
