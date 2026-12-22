"""Descriptive bootstrap for single-event intervention, no confirmatory p values."""
import numpy as np
a=np.genfromtxt('evidence/locate51.csv',delimiter=',',names=True)
for k in ['full3omit','fullnone','full3only']:
 x=a[k]-a['fullintact']
 print(k,x.mean(),np.quantile(np.random.default_rng(51).choice(x,(10000,100)).mean(1),[.025,.975]))
