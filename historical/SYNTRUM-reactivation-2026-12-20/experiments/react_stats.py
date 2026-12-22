"""Seed-paired memory reactivation inference. Reads measurements only."""
import argparse
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
import numpy as np

ROOT = Path("experiments/reactivation")
SEEDS = {"dev": range(181000,181003), "final": range(182000,182100)}
SELECTORS = ("uniform","reward","surprise","success","interference")
ARMS = ("baseline","importance","ewc","si","none",*SELECTORS,"reactivation")
REFERENCES = ("baseline","importance","ewc","si","uniform","interference")
OFFLINE = ("sham","uniform","reactivation","continued","stimulation")
OFF_KEYS = ("old","current","kl","cpu","l1")
RNG = 1828400
B = 20000
F = 50000
MARGIN = .02
NI = ("acq_positive", "delay_acquisition", "delay")
FRACTIONS = NI + ("B_positive","C_positive")
REQUIRED = set(FRACTIONS) | {"return","historical","deterioration","normal","late_A",
    "acquisition","reversal","0A.auto","1B.auto","4C.auto","5A.auto",
    "reversal_1","reversal_2","reversal_3","1A.auto","2B.auto","4A.auto","1A.old","2B.old","4A.old"}


def validate(row):
    def same(key,expected):
        if abs(row[key]-expected)>1.e-10:
            raise ValueError("Inconsistent endpoint "+key)
    for k in FRACTIONS:
        if not 0<=row[k]<=1:
            raise ValueError("Invalid probability "+k)
    for field,mode in (("return","auto"),("historical","old")):
        same(field,sum(row[cell+"."+mode] for cell in ("1A","2B","4A"))/3)
    same("deterioration",row["historical"]-row["return"])
    same("normal",row["0A.auto"])
    same("late_A",row["5A.auto"])
    same("acquisition",.5*(row["1B.auto"]+row["4C.auto"]))
    same("acq_positive",.5*(row["B_positive"]+row["C_positive"]))
    same("reversal",sum(row[f"reversal_{i}"] for i in (1,2,3))/3)


class Paired:
    """A single joint resample indexes each seed with all of its endpoints."""
    def __init__(self,n):
        rng=np.random.default_rng(RNG)
        self.boot=rng.multinomial(n,np.full(n,1./n),size=B)/n
        self.signs=2.*rng.integers(2,size=(F,n),dtype="i1")-1.

    def estimates(self,data,testing=False):
        m=len(data)
        results={}
        names=list(data)
        # Bounded working arrays even if the list of reported measurements grows.
        for start in range(0,m,32):
            keys=names[start:start+32]
            x=np.column_stack([data[key] for key in keys])
            mean=x.mean(0)
            sd=x.std(0,ddof=1)
            lo,hi=np.quantile(self.boot@x,[.025,.975],axis=0)
            if testing:
                p=(1+np.count_nonzero(np.abs(self.signs@x)>=np.abs(x.sum(0))-1.e-10,axis=0))/(F+1)
            for j,key in enumerate(keys):
                row=dict(mean=float(mean[j]),lo=float(lo[j]),hi=float(hi[j]),sd=float(sd[j]))
                if testing:
                    row.update(p=float(p[j]),dz=float(mean[j]/sd[j]) if sd[j]>1.e-12 else None)
                results[key]=row
        if testing:
            worst=0.
            for i,r in enumerate(sorted(results.values(),key=lambda t:t["p"])):
                worst=min(1.,max(worst,(m-i)*r["p"]))
                r.update(holm=worst,passed=bool(r["lo"]>0. and worst<.05))
        return results

    def reduction(self,current,ref):
        den=self.boot@ref
        if ref.mean()<=0 or den.min()<=0:
            return None
        lo,hi=np.quantile(1.-(self.boot@current)/den,[.025,.975])
        return dict(mean=float(1.-current.mean()/ref.mean()),lo=float(lo),hi=float(hi))


def records(phase,arms):
    seeds=list(SEEDS[phase])
    data={}
    trials={mode:[] for mode in OFFLINE}
    extra=io.StringIO()
    out=csv.DictWriter(extra,["seed","mode",*OFF_KEYS])
    out.writeheader()
    sheet=io.StringIO()
    writer=None
    inputs=sha256()
    for arm in arms:
        root=ROOT/phase/arm
        if {p.stem for p in root.glob("*.json")}!={str(s) for s in seeds}:
            raise ValueError(f"Incomplete or unexpected cohort in {root}")
        rows=[]
        for seed in seeds:
            blob=(root/f"{seed}.json").read_bytes()
            inputs.update(sha256(blob).digest())
            r=json.loads(blob)
            if r["seed"]!=seed or r["arm"]!=arm:
                raise ValueError("Unexpected trial identity")
            if arm=="none":
                for mode in OFFLINE:
                    m={k:r.pop(f"offline_{mode}_{k}") for k in OFF_KEYS}
                    if not np.isfinite(list(m.values())).all():
                        raise ValueError("Nonfinite offline measurement")
                    if mode=="sham" and abs(m["old"]-r["return"])>1.e-10:
                        raise ValueError("Offline sham did not reproduce starting return")
                    trials[mode].append(m)
                    out.writerow(dict(seed=seed,mode=mode,**m))
            if writer is None:
                fields=["seed","arm",*sorted(set(r)-{"seed","arm"})]
                writer=csv.DictWriter(sheet,fields)
                writer.writeheader()
                metrics=[k for k in fields if k not in ("arm","seed") and isinstance(r[k],(float,int))]
                if REQUIRED-set(metrics):
                    raise ValueError("Missing outcomes "+str(REQUIRED-set(metrics)))
            if set(fields)!=set(r) or not np.isfinite([r[key] for key in metrics]).all():
                raise ValueError(f"Malformed trial {arm}/{seed}")
            validate(r)
            writer.writerow(r)
            rows.append(r)
        data[arm]={k:np.asarray([r[k] for r in rows],float) for k in metrics}
    for key in REQUIRED:
        if not np.array_equal(data["none"][key],data["importance"][key]):
            raise ValueError("No-write control diverged from importance at "+key)
    offline={mode:{k:np.asarray([r[k] for r in rows],float) for k in OFF_KEYS}
             for mode,rows in trials.items()}
    return data,offline,sheet.getvalue().encode(),extra.getvalue().encode(),inputs.hexdigest()


def fmt(x):
    if x is None:
        return "undefined"
    return f"{x['mean']:.5f} [{x['lo']:.5f}, {x['hi']:.5f}]"


def tables(result):
    summaries=result["arms"]
    n=len(result["seeds"])
    title="Final" if result["phase"]=="final" else "Development"
    text=[f"# {title} reactivation study | {n} paired seeds","",
        "Entries are means with pointwise 95% seed-bootstrap intervals. Fractions use a scale from 0 to 1. "
        "Return units are per 24 decisions. Each trial contributes one paired observation per condition. "
        "Preservation contrasts include the 0.02 margin. See [inference protocol](../../REACT_INFERENCE.md).",""]
    def line(*cols):
        text.append("| "+" | ".join(str(x) for x in cols)+" |")
    def heading(*cols):
        line(*cols)
        line(*(["---"]*len(cols)))
    def section(name):
        text.extend(["","## "+name,""])
    def summarize(keys):
        heading("Controller",*keys)
        for a,x in summaries.items():
            line(a,*(fmt(x[k]) for k in keys))
        text.append("")
    section("Frozen autonomous retrieval")
    summarize(["return","historical","deterioration"])
    for mode in ("auto","old"):
        summarize([cell+"."+mode for cell in ("1A","2B","4A")])
    section("Acquisition, adaptation and delay")
    for keys in [["normal","late_A","acquisition","acq_positive"],
                 ["1B.auto","4C.auto","B_positive","C_positive"],
                 ["reversal","reversal_1","reversal_2","reversal_3"],
                 ["delay_acquisition","delay"]]:
        summarize(keys)
    costs=("training_cpu","model_cpu","cpu","elapsed","rss","size","extra_bytes")
    fields=next(iter(summaries.values()))
    aux=[k for k in fields if k not in (*REQUIRED,*costs)]
    if aux:
        section("Additional measured quantities")
        for i in range(0,len(aux),3):
            summarize(aux[i:i+3])
    section("Resources")
    text.extend(["CPU and elapsed times are in seconds per trial. Size is the compressed archive in bytes. "
                 "The observed peak resident set size includes each worker's previous trials. "
                 "It does not isolate the incremental RAM requirement of an arm.",""])
    for keys in [costs[:4],costs[4:]]:
        present=[k for k in keys if k in fields]
        if present: summarize(present)
    if result["resources"]:
        heading("Controller","Total trial CPU seconds","Largest worker RSS MiB","Total archive bytes")
        for a,r in result["resources"].items():
            line(a,f"{r['total_cpu_s']:.3f}",f"{r['max_rss_mib']:.3f}",r["archive_bytes"])
    section("Paired differences")
    text.extend(["Raw changes are first minus second. The reduction fraction is 1 minus the ratio of mean signed "
                 "deteriorations. It is undefined if any bootstrap reference denominator is nonpositive.",""])
    heading("Comparison","Frozen return change","Historical-bank change","Deterioration change","Reduction fraction")
    for name,r in result["comparisons"].items():
        line(name,*(fmt(r["changes"][k]) for k in ("return","historical","deterioration")),fmt(r["reduction"]))
    text.append("")
    heading("Comparison","Acquisition fraction","Reversal","Delay acquisition","Delay retention")
    for name,r in result["comparisons"].items():
        line(name,*(fmt(r["changes"][k]) for k in ("acq_positive","reversal","delay_acquisition","delay")))
    section("Preregistered controller tests")
    text.extend(["The loss test asks whether deterioration exists. The reduce and halve tests use a favorable "
                 "sign for less deterioration. A negative estimate can be statistically significant in the "
                 "unfavorable direction. A failed comparison leaves its positive hypothesis unconfirmed.",""])
    heading("Hypothesis","Contrast","Paired d","Two-sided p","Holm p","Passed")
    for k,v in result["tests"].items():
        line(k,fmt(v),f"{v['dz']:.4f}" if v["dz"] is not None else "undefined",
             f"{v['p']:.6f}",f"{v['holm']:.6f}",v["passed"])
    off=result["offline"]
    section("Offline consolidation")
    text.extend(["Each branch starts from the same trained no-write parent. Old and current measure "
                 "held performance. KL measures signed change in discrepancy from stored responses. "
                 "A lower discrepancy alone cannot establish task improvement.",""])
    heading("Mode","Old return","Current return","KL change","L1 change","CPU seconds")
    for k,r in off["arms"].items():
        line(k,*(fmt(r[j]) for j in ("old","current","kl","l1","cpu")))
    text.append("")
    heading("Hypothesis","Contrast","Paired d","Two-sided p","Holm p","Passed")
    for k,v in off["tests"].items():
        line(k,fmt(v),f"{v['dz']:.4f}" if v["dz"] is not None else "undefined",
             f"{v['p']:.6f}",f"{v['holm']:.6f}",v["passed"])
    return ("\n".join(text)+"\n").encode()


def comparison(pair):
    return " vs ".join(pair)


def difference(data,a,b):
    return {k:v-data[b][k] for k,v in data[a].items()}


def analyze(phase):
    data,offline,csv_data,offline_csv,input_hash=records(phase,ARMS)
    seeds=list(SEEDS[phase])
    stats=Paired(len(seeds))
    tests={}
    # The matched no-write condition reproduces importance. Test that hypothesis only once.
    for a,x in data.items():
        if a!="none":
            tests[a+" positive"]=x["return"]
            tests[a+" loss"]=x["deterioration"]
    primary=[("reactivation",b) for b in REFERENCES]
    pairs=primary+[(a,"none") for a in SELECTORS]
    comparisons={}
    for a,b in pairs:
        name=comparison((a,b))
        delta=difference(data,a,b)
        tests[name+" gain"]=delta["return"]
        tests[name+" reduce"]=-delta["deterioration"]
        ref=data[b]["deterioration"]
        loss=data[a]["deterioration"]
        if (a,b) in primary:
            tests[name+" halve"]=.5*ref-loss
            tests[name+" reversal"]=delta["reversal"]
            for k in NI:
                tests[name+" "+k+"_ni"]=delta[k]+MARGIN
        comparisons[name]=dict(changes=stats.estimates(delta),reduction=stats.reduction(loss,ref))
    tests=stats.estimates(tests,testing=True)
    for a,b in primary:
        name=comparison((a,b))
        required=[a+" positive",b+" loss"]+[k for k in tests if k.startswith(name+" ")]
        comparisons[name]["passed"]=all(tests[k]["passed"] for k in required)
    # Only cost and replay measurements differ between none and importance.
    # Retain the paired difference directly, without adding redundant tests.
    delta=difference(data,"reactivation","none")
    comparisons["reactivation vs none"]=dict(
        changes=stats.estimates(delta),
        reduction=comparisons["reactivation vs importance"]["reduction"],
        passed=comparisons["reactivation vs importance"]["passed"],
        tests_as="reactivation vs importance")
    off_tests={}
    off_changes={}
    for a,b in [("reactivation",b) for b in OFFLINE if b!="reactivation"]+[("uniform","sham")]:
        name=comparison((a,b))
        delta=difference(offline,a,b)
        for key in ("old","current"):
            off_tests[name+" "+key]=delta[key]
        off_changes[name]=stats.estimates(delta)
    off=dict(arms={k:stats.estimates(v) for k,v in offline.items()},
             comparisons=off_changes,tests=stats.estimates(off_tests,testing=True))
    resources={a:dict(total_cpu_s=float(x["cpu"].sum()),max_rss_mib=float(x["rss"].max()),
                      archive_bytes=int(x["size"].sum())) for a,x in data.items()}
    result=dict(phase=phase,seeds=seeds,bootstrap=B,flips=F,rng=RNG,inputs_sha256=input_hash,
                arms={a:stats.estimates(x) for a,x in data.items()},
                tests=tests,comparisons=comparisons,resources=resources,offline=off)
    return result,{"seeds.csv":csv_data,"offline.csv":offline_csv,
        "statistics.json":json.dumps(result,indent=1,allow_nan=False).encode(),
        "tables.md":tables(result)}


def main():
    p=argparse.ArgumentParser()
    p.add_argument("phase",choices=SEEDS)
    p.add_argument("--check",action="store_true",help="Recompute and verify existing reports without writing")
    args=p.parse_args()
    result,artifacts=analyze(args.phase)
    targets={ROOT/(args.phase+"-"+k):blob for k,blob in artifacts.items()}
    if args.check:
        for path,blob in targets.items():
            if path.read_bytes()!=blob:
                raise ValueError("Recomputation mismatch at "+str(path))
    else:
        if any(path.exists() for path in targets):
            raise FileExistsError("Output already present. Use --check to verify it.")
        for path,blob in targets.items():
            with path.open("xb") as f:
                f.write(blob)
    print(args.phase,len(result["seeds"]),"seeds,",len(result["tests"]),"controller tests,",
          len(result["offline"]["tests"]),"offline tests,",result["inputs_sha256"])


if __name__=="__main__":
    main()
