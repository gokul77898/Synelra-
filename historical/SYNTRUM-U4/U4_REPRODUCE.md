# Reproduce U4

The working directory is $HOME/Downloads/SYNTRUM-U4. Preserve it. Run the following in a **clean extraction** of U4_SOURCE.zip on the tested Apple M2 ARM64 environment. Python 3.15.3 includes compression.zstd, NumPy 2.5.5 and Apple clang 21. Keep assertions enabled. A plain source-only checksum check excludes native libraries that may differ by compiler.

```zsh
export PATH=/tmp/syntrum-diagnosis/env/bin:$PATH
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
mkdir -p evidence
tail -n +2 u4.lock | grep -v '\.dylib$' | shasum -a 256 -c -
python -m unified.study build
python make3.py
python build4.py
python study4.py > smoke4.log
python watch4.py python study4.py final > final4.log
python stats4.py
python auditwatch4.py python verify4.py > audit4.log
python extrawatch4.py python diagnosis4.py > diag4.log
python reference4.py
python report4.py
```

The original monitors ran concurrently, with auxiliary workers waiting for completed seed files. Serial replay is equivalent except for timing. Each uses a sampled RSS guard. A seed can resume at an atomically published JSON boundary. A partial seed restarts from its deterministic initial state. For the original directory verify `shasum -a 256 -c U4_SHA256SUMS.txt`. The preregistration is local. The original lock covers compiler output, study code, test contrasts, protocol and inherited sources. The examiner and supplementary diagnostic were separately hashed while primary jobs ran. Monitor time, CPU and compressed archives are environment-sensitive.

Archived diagnosis before4.py needs the original ../SYNTRUM-U3 archive and verifies its selected checkpoint hashes. Development commands in separate scratch copies are initial4/build4.py with lab4.py, v4b/build4.py with pilot4b.py, and the final build4.py with valid4.py. All use the working directory for generated native source. Never run pilot generators over the sealed build. The final source reproduces the same selected mode as validation, adding a condition only for the joined challenge.

## Reading data

* data4/SEED.json stores scalar outcomes and CPU measurements. The companion zst is compressed NPZ. verify4.read4(seed) checks the SHA-256 entry before loading. Seeds 314000–314099 are final and 313050 is smoke. Keys mtx, mtq, mtz and mtc contain training world rows, examiner identities, previews and clocks in mixed order. te prefixes are held inputs. Remaining tapes reconstruct via study4.py. Only the examiner can use the private rows.
* Suffix w stores complete checkpoints, train and log store ternary observation code, sampled action and reward in hundredths. z or probe is the first eight trial traces per segment. Main mixed and IID retrieval have complete traces under traces and iidtraces. Trace columns 0–35 are the modulated sensory and memory channels, 36–39 motor probabilities, 40–51 rates, 52–63 predictions, 64–75 gates, 76–79 delivered reward, reward density, swap count and running error. Padding is excluded by actual trial length.
* verified4/ stores hashes, confusion counts and diagnostic measurements. extra4/ stores G-first and untrained-control results. evidence/ contains the primary, context and supplementary paired statistics with seed bootstrap intervals, paired standardized effects and Holm correction. The original Python world independently checks navigation in reference4.py. Replaying the neural equations in NumPy checks frozen inference only.

After primary execution run `python morewatch4.py python more4.py` for the post hoc 18-contrast study and `python plot4.py` for the six-panel diagram. The 100 follow-up archives in more4/ preserve the matched starting states and both training tails. These scripts use no trial labels inside the controller. More4 has diagnostic boundary interventions implemented in a separate kernel. See U4_POSTHOC.md for the explicit examiner-supplied manipulation. The manifest refers to the complete local workspace. The project mirror retains reports and the source package, not duplicate multi-gigabyte checkpoints.
