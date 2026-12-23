#!/bin/sh
# The whole suite; exits 1 if any test fails, so a release can stop on it:
#   sh tools/run_suite.sh || exit 1     (before committing a release)
# (Dec 23: a release was pushed with a test failing, because the loop only
# printed the failure.) release_zip_test runs after the zip is made.
cd "$(dirname "$0")" || exit 1
bad=0; n=0
for t in *_test.py; do
  [ "$t" = release_zip_test.py ] && [ "$1" != all ] && continue
  n=$((n + 1))
  if ! timeout 200 python3 "$t" > /tmp/suite_out 2>&1 || grep -q "^FAIL" /tmp/suite_out; then
    bad=$((bad + 1)); echo "FAIL $t"; grep -m3 "^FAIL\|Error" /tmp/suite_out
  fi
done
echo "$((n - bad)) of $n pass"
[ "$bad" = 0 ]
