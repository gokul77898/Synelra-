# U5 reproduction

Use a clean extraction of U5_SOURCE.zip on macOS ARM64 with clang++ 21, Python 3.15.3 and NumPy 2.5.5. Assertions are required. The original folder is $HOME/Downloads/SYNTRUM-U5. Do not overwrite its locked native binaries.

```zsh
export PATH=/tmp/syntrum-diagnosis/env/bin:$PATH
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
mkdir -p evidence
tail -n +2 u5.lock | grep -v '\.dylib$' | shasum -a 256 -c -
python -m unified.study build
python build4.py
python kernel5.py
python watch5.py python trial5.py final > final5.log
python verify5.py > verify5.log
```

Each seed is independently resumable after atomic publication of its JSON file. The compressed NumPy archives store checkpoints, mixed and branch training logs, pair inputs, noise clocks and frozen probe logs. Recreate tapes via setdata(seed,2,920) and pair5(seed). Signals columns are feedback, reward density, detector score and intensity. Verification compares three complete probe logs and their sampled fields per seed. At seeds 316000, 316049 and 316099 it also runs the original U4 kernel and compares all previous state fields, decisions and rewards. Use the statistical CSV for raw and corrected probabilities, paired standardized effects and bootstrap intervals. Original runs are preserved alongside a separate manifest. Binaries may vary by compiler.

For development in isolated scratch copies, run first5.py then common5.py (needs the adjacent U4 directory), centers5.py then devnew.py, and kernel5.py then devb.py. These overwrite the current kernel in that scratch copy.

Run `python alarms5.py` for the exploratory alarm table. Terminal outputs dev5.log, devnew.log and devb.log list the six second-member scores, six first-member scores, onset and within-task alarm rate for each arm in script order. The original workspace manifest covers raw data as well as source. Run `shasum -a 256 -c U5_SHA256SUMS.txt` in that directory.
