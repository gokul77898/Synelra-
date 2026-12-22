from unified.study import *
def receipt():
    checklock()
    for phase in ['solo','main','gain']:
        for p in sorted((ROOT/phase).glob('*.json')):
            assert json.loads(p.read_text())['raw_sha']==digest(p.with_suffix('.zst').read_bytes())
    d=np.loadtxt('resources.log');d=d[d[:,0]>1797867000]
    np.savetxt('u1-resources.log',d,fmt=['%.6f','%d','%d','%d'])
    print('Per-tree MiB high water',[(int(pid),round(d[d[:,1]==pid,2].max()/1024,1)) for pid in sorted(set(d[:,1]))])
    print('sum of maxima MiB',sum(d[d[:,1]==pid,2].max()/1024 for pid in sorted(set(d[:,1]))))
    print('network',lib().state(0)*8+12*16*8,'learned prefix',lib().state(1)*8)
    print('All archive seed hashes passed')
if __name__=='__main__':receipt()
