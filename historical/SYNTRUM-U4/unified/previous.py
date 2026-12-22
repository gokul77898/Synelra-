"""Post hoc decomposition on old S3 cohorts. Match each probe to its original episode."""
from unified.core import *
def previous(root):
    summary={}
    for phase,s in [('context',279000),('contextrep',280000)]:
        stats=[]
        for seed in range(s,s+100):
            prefix=root/phase/str(seed)
            b=prefix.with_suffix('.zst').read_bytes()
            assert hashlib.sha256(b).hexdigest()==json.loads(prefix.with_suffix('.json').read_bytes())['raw_sha']
            with np.load(io.BytesIO(zstd.decompress(b))) as d:
                ix=d['shuffle'];changed=np.diff(ix//128)!=0
                a=d['contextblockslog'][:,:,2].sum(1)[ix][1:]*.01
                y=d['contextinterleavedlog'][:,:,2].sum(1)[1:]*.01
                ctrl=d['constantinterleavedlog'][:,:,2].sum(1)[1:]*.01
                assert np.array_equal(ctrl,d['constantblockslog'][:,:,2].sum(1)[ix][1:]*.01)
                same=(~changed)&(ix[1:]%128!=0)
                stats.append([seed,changed.mean(),a[changed].mean(),y[changed].mean(),y[~changed].mean(),ctrl[changed].mean(),(a[same]!=y[same]).mean(),(y-a).mean()])
        np.savetxt('evidence/'+phase+'-reanalysis.csv',stats,delimiter=',',header='seed,switch_frequency,blocked_matched,switch,stay,constant_switch,repeated_difference_fraction,interleaved_minus_blocked')
        m=np.array(stats)[:,1:];boot=np.random.default_rng(710).multinomial(100,[.01]*100,size=10000)@m/100
        summary[phase]=np.vstack([m.mean(0),np.quantile(boot,[.025,.975],axis=0)]).tolist()
        print(phase,np.round(summary[phase],4))
    Path('evidence/history.json').write_text(json.dumps(summary,indent=2))
if __name__=='__main__':previous(Path(sys.argv[1]))
