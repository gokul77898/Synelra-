from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
import re,hashlib,json,ast,os
root=Path(os.environ['PROJ'])
def scan(p):
 try:
  x=p.read_bytes()
  s=x.decode(errors='replace')
  data={'bytes':len(x),'sha':hashlib.sha256(x).hexdigest(),'lines':len(s.splitlines())}
  if p.suffix=='.py':data['functions']=[n.name for n in ast.walk(ast.parse(s)) if isinstance(n,(ast.ClassDef,ast.FunctionDef))]
  if p.suffix=='.md':
   data['headers']=re.findall(r'^#+ .*',s,re.M)
   data['findings']=[line[:520] for line in s.splitlines() if re.search(r'fail|reject|retention|verdict|causal|temporal|delay|conclu|unsupported|confirmed|advantage',line,re.I)][:12]
  return data
 except Exception as e:return {'error':str(e)}
paths=[p for p in root.rglob('*') if p.suffix in ('.md','.py','.hpp','.h','.cpp','.c','.sh','.js','.html','.css','.txt','.inc','.zsh') and not p.name.startswith('.')]
out={}
def work(p):
 data=scan(p)
 out[str(p.relative_to(root))]=data
 if len(out)%10==0:print(len(out),len(paths),flush=True)
with ThreadPoolExecutor(6) as pool:list(pool.map(work,sorted(paths,key=lambda p:p.stat().st_flags & 0x40000000)))
Path('unified/prestudy.json').write_text(json.dumps(out,indent=1))
print(len(out),sum('error'in v for v in out.values()),sum(v.get('bytes',0) for v in out.values()))
