set -eu
zip -q -r U3_SOURCE.zip *.py *.cpp *.md *.lock *.npy *.npz *.sh experiments syntrum unified temporal first second third fourth -x '*.dylib' '*.pyc' '*.DS_Store'
unzip -tq U3_SOURCE.zip
