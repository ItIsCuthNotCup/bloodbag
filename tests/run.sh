#!/bin/bash
# Every test of BloodBag, in a Claude workspace. Run it after you change a script, and after `bloodbag.py install`.
cd "$(dirname "$0")" && export PYTHONPYCACHEPREFIX=/tmp/bloodbag-test-cache
python3 -m unittest -q test_bloodbag 2>&1 | tail -4; a=${PIPESTATUS[0]}
bash box_test.sh 2>/dev/null | grep -v '^  ok'; b=${PIPESTATUS[0]}
python3 bi_test.py bi 40; c=$?
bi=../scripts/bi; [ -d $bi ] || bi=../skills/bloodbag/scripts/bi   # the .skill package, or the repository
d=0; [ ! -x ~/.blood/toolchains/v0.0.25/blood ] || { bash $bi/build.sh; d=$?; }   # with the compiler: does the source still give the same program?
exit $((a + b + c + d))
