from verify52 import *
def read(h,phase):
 with open(h) as f:rows=[a for a in csv.DictReader(f) if int(a['seed']) in ranges[phase]]
 assert len(rows)==len(ranges[phase])
 return {k:np.array([float(a[k]) for a in rows]) for k in rows[0]}
for phase in ['final','rep'][:len(sys.argv)]:
 p=read(('' if len(sys.argv)==1 else 'evidence/')+'payment52.csv',phase)
 v=read(('' if len(sys.argv)==1 else 'evidence/')+'verify52.csv',phase)
 print(phase)
 for k in p:
  print(k,p[k].sum() if 'D' in k else p[k].mean())
 for k in v:print(k,v[k].max() if 'Error' in k else v[k].mean())
 r=json.loads(Path('evidence/u52'+phase+'-stats.json').read_bytes())
 print('cpu',sum((r[k]['mean']*len(ranges[phase])) for k in ['cpu','lagExtraCPU']))
a=np.loadtxt('res52.log')
for j in np.unique(a[:,1]):
 x=a[a[:,1]==j];print(int(j),x[-1,0]-x[0,0],max(x[:,2])/1024)
