set -eu
zip -qr U4_SOURCE.zip *.py *.cpp *.md *.lock *.npy *.sh *.svg initial4 v4b syntrum experiments temporal unified -x '*.dylib' '*.pyc' '*.DS_Store'
unzip -tq U4_SOURCE.zip
