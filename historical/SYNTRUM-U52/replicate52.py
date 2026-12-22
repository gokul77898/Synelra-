from trial52 import *
if __name__=='__main__':
 subprocess.run('tail -n +2 u52.lock | shasum -a 256 -c - >locked52rep.log',shell=True,check=True)
 subprocess.run('tail -n +2 correction52.lock | shasum -a 256 -c - >repaired52.log',shell=True,check=True)
 with ProcessPoolExecutor(4) as pool:
  for s in pool.map(submit,ranges['rep']):print(s,flush=True)
