import sys,time,subprocess,shutil
p=subprocess.Popen(sys.argv[1:])
while p.poll() is None:
    processes=[list(map(int,r.split())) for r in subprocess.check_output(['ps','-axo','pid,ppid,rss'],text=True).splitlines()[1:]]
    tree={p.pid}
    for _ in range(5):tree|={pid for pid,parent,rss in processes if parent in tree}
    total=sum(r for pid,_,r in processes if pid in tree)
    with open('switch-resources.log','a') as f:print(time.time(),p.pid,total,shutil.disk_usage('.').free,file=f)
    if total>3500000:p.terminate();raise RuntimeError('process tree memory')
    time.sleep(.75)
sys.exit(p.returncode)
