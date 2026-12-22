set -eu
while ! grep -q 'KeyError.*lagCsolo' final52.log; do
 if grep -q 'Traceback' final52.log; then sleep 2; grep -q 'KeyError.*lagCsolo' final52.log || exit 1; fi
 sleep 3
done
test "$(grep -c '^3200' final52.log)" -eq 100
test "$(wc -l <supplement52.log)" -ge 120
python aggregate52.py final >stats52final.log
python watch52.py python replicate52.py >rep52.log 2>&1
python aggregate52.py rep >stats52rep.log
