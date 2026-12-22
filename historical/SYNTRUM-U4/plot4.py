"""Render only measured frozen probes. Bands represent pointwise paired-seed bootstrap limits."""
from stats4 import *
d=json.loads(Path('evidence/u4-stats.json').read_text())
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1170" height="790" viewBox="0 0 1170 790" role="img" aria-label="Frozen retrieval after each training block for six SYNTRUM tasks"><rect width="100%" height="100%" fill="#fafaf8"/><g font-family="Helvetica Neue, Arial, sans-serif" fill="#132f38">']
def text(x,y,t,size=14,weight=400,color='#132f38',anchor='start'):
 svg.append(f'<text x="{x}" y="{y}" fill="{color}" font-weight="{weight}" font-size="{size}" text-anchor="{anchor}">{t}</text>')
def line(x,y,X,Y,c,w=1,dash='none'):
 svg.append(f'<line x1="{x}" x2="{X}" y1="{y}" y2="{Y}" stroke="{c}" stroke-width="{w}" stroke-dasharray="{dash}"/>')
text(42,42,'SYNTRUM    /    U4    •    SEQUENTIAL LEARNING',14,600,'#276663')
text(42,84,'What survives the next skill?',35,650)
text(42,114,'Frozen scores on unfamiliar variations after each training block. Shading shows 95% bootstrap intervals across 100 seeds.',16)
colors={'u3':'#ac5624','u4':'#006b83'}
for j,(arm,label) in enumerate([('u3','U3 with preview'),('u4','U4 active history')]):
 x=780+j*178;line(x,67,x+23,67,colors[arm],3);text(x+30,72,label,15,550)
for i,(q,title) in enumerate(zip(TASKS,['Navigation','Delayed recall','Temporal relations','Delayed reward','Alternation','Allocation'])):
 x=40+370*(i%3);y=142+285*(i//3)
 svg.append(f'<rect x="{x}" y="{y}" width="348" height="266" rx="9" fill="white" stroke="#d7e0df"/>')
 text(x+17,y+28,q+'   '+title,18,620)
 left=x+52;top=y+54
 def X(j):return left+52*j
 def Y(v):return top+156*(hi-v)/(hi-lo)
 values=[d[k+'seq'+str(j)+q] for k in colors for j in range(6)]
 if i==0:
  lo=np.floor(min(0,min(e['lo'] for e in values)));hi=np.ceil(max(e['hi'] for e in values))
 else:lo=0;hi=1
 for tick in np.linspace(lo,hi,5):
  line(left,Y(tick),X(5),Y(tick),'#dce4e5')
  text(left-8,Y(tick)+4,f'{tick:g}',12,400,'#597079','end')
 line(X(i),top-5,X(i),top+161,'#859c9a',1,'3 3')
 for j,label in enumerate(TASKS):text(X(j),top+181,label,14,700 if i==j else 400,'#172f41','middle')
 for k,color in colors.items():
  m=[d[k+'seq'+str(j)+q] for j in range(6)]
  band=[(X(j),Y(e['lo'])) for j,e in enumerate(m)]+[(X(j),Y(m[j]['hi'])) for j in reversed(range(6))]
  points=' '.join(f'{a},{b}' for a,b in band)
  svg.append(f'<polygon points="{points}" fill="{color}" opacity=".16"/>')
  for j in range(1,6):line(X(j-1),Y(m[j-1]['mean']),X(j),Y(m[j]['mean']),color,2.25)
  for j,e in enumerate(m):
   svg.append(f'<circle cx="{X(j)}" cy="{Y(e["mean"])}" r="3.8" stroke="white" fill="{color}"/>')
text(42,738,'A dashed line marks the block in which that skill was trained. Earlier points show performance before exposure.',15)
text(42,764,'Navigation uses return per episode. Allocation uses successes per resource unit. Other scores are response fractions.',14,400,'#4b686a')
Path('U4_TRAJECTORIES.svg').write_text('\n'.join(svg+['</g></svg>']))
