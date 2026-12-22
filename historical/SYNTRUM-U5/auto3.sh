set -eu
until [ "$(wc -l < final.log)" -ge 200 ] && [ -f evidence/u3_4-stats.csv ] && [ "$(ls checks/*.json|wc -l)" -eq 200 ] && [ "$(wc -l < switches.csv)" -eq 4801 ]; do sleep 2; done
python summarize3.py > summary.log
python close3.py > measured.log
python curve3.py
