"""Copy the new research to a new directory and append versioned research notes."""
from pathlib import Path
import os,hashlib,shutil,json
root=Path(os.environ['PROJ']);out=root/'research_unified'
updates={
 'RESEARCH_STATE.md':'U1 and the U2 gain follow-up are complete. Use [the new report](research_unified/UNIFIED_RESULTS.md), [verification record](research_unified/UNIFIED_VALIDATION.md) and [next diagnostic](research_unified/UNIFIED_NEXT.md). One interleaved network beat random and disabled controls on each of six tasks across seeds, but missed joint retention and positive transfer. The earlier S5 experiment is superseded as the immediate priority. No background run is scheduled.',
 'EXPERIMENT_REGISTRY.md':'[U1](research_unified/UNIFIED_PROTOCOL.md) used 292000–292099, with 291000–005, 291010–015 and 291020–022 for development. Isolated hybrid audit 293000–009. [U2](research_unified/GAIN_PROTOCOL.md) used 294000–099, development 291030–035. Both locks, raw evidence references, controls and negative findings are preserved.',
 'ARCHITECTURE.md':'The [U1 architecture and source audit](research_unified/UNIFIED_ARCHITECTURE.md) documents the shared spiking population, passive exposure, predictor, temporal traces and bounded active motor mask.',
 'MATHEMATICAL_FOUNDATIONS.md':'See [U1 learning dynamics](research_unified/UNIFIED_ARCHITECTURE.md) and [the U2 motor normalization formula](research_unified/GAIN_PROTOCOL.md). No novelty claim.',
 'FAILED_HYPOTHESES.md':'U1 missed the joint 90% target. Rewiring had no corrected advantage against fixed connectivity. Positive transfer and a specifically shared causal single synapse were not established. See [failure diagnostics](research_unified/UNIFIED_RESULTS.md).',
 'VERIFIED_DISCOVERIES.md':'Across 100 seeds, a persistent interleaved U1 network averaged above random and disabled controls on each of six tasks. Results depend on the specified sensory conditions. See [measured outcomes and caveats](research_unified/UNIFIED_RESULTS.md).',
 'BENCHMARK_RESULTS.md':'[Unified six-family results](research_unified/UNIFIED_RESULTS.md) and [all intervals](research_unified/UNIFIED_TABLES.md) extend the earlier temporal results with a separate controller and exposure protocol.',
 'COMPUTATIONAL_COST.md':'Measured U1 and U2 timings and memory are recorded in [the verification and resource report](research_unified/UNIFIED_VALIDATION.md).',
 'REPRODUCIBILITY.md':'[Build and rerun U1 and U2](research_unified/UNIFIED_REPRODUCTION.md). Use the standalone source archive in a new directory. Original evidence is retained separately.',
 'NEXT_EXPERIMENT.md':'The current next step is the [unified motor interference diagnostic](research_unified/UNIFIED_NEXT.md) on 295000–295005. The earlier S5 plan remains recorded for historical context.'}
idx=json.loads(Path('unified/prestudy.json').read_text())
assert not out.exists()
for f in updates:assert hashlib.sha256((root/f).read_bytes()).hexdigest()==idx[f]['sha']
out.mkdir();(out/'previous_docs').mkdir()
for p in Path('.').rglob('*'):
 if not p.is_file() or p.suffix in ['.dylib','.pyc','.so'] or p.name.startswith('.'):continue
 if p.parts[0]=='evidence':
    if len(p.parts)>2 and p.name not in ['dev.json','scores.json']:continue
 elif p.parts[0]!='unified' and p.name not in ['unified-source.zip','hybrid.lock','gain.lock','gain.time','run_unified.sh','unified.lock','HYBRID_AUDIT.md','GAIN_PROTOCOL.md','pilot.json','tune.json','tune2.json','audit.log','gain-dev.log','main.log','report.log','clean.log','reload.log','solo.log','gain.log','u1-resources.log','receipts.log','diagnose.log','previous.log','verify-gain.log','hybrid.log','gain.log','tune.log','tune2.log','UNIFIED_SHA256SUMS.txt'] and not p.name.startswith('UNIFIED_'):continue
 dst=out/p;dst.parent.mkdir(parents=True,exist_ok=True)
 shutil.copyfile(p,dst)
for f,note in updates.items():
    src=root/f
    shutil.copyfile(src,out/'previous_docs'/f)
    addition='\n\n## Unified research update • 21 December 2026\n\n'+note+'\n'
    if f in ['RESEARCH_STATE.md','NEXT_EXPERIMENT.md']:
        content=src.read_text()
        src.write_text(content.split('\n',1)[0]+addition+'\n## Earlier state\n'+content.split('\n',1)[1])
    else:
        with src.open('a') as dst:dst.write(addition)
with (out/'PROJECT_SHA256SUMS.txt').open('w') as dst:
    for p in sorted(out.rglob('*')):
        if p.is_file() and p.name!='PROJECT_SHA256SUMS.txt':print(hashlib.sha256(p.read_bytes()).hexdigest(),str(p.relative_to(out)),sep='  ',file=dst)
print(out)
