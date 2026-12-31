#!/bin/bash
# All offline tests, side by side. No model calls. Usage: run_all.sh [python]
cd "$(dirname "$0")"; P=${1:-python3}; O=$(mktemp -d); export PYTHONDONTWRITEBYTECODE=1
go() { local n=$1; shift; timeout 110 "$P" -W ignore "$@" >"$O/$n" 2>&1; echo $? >"$O/$n.rc"; }
go filecheck test_filecheck.py & go keep test_phase1.py Names Budget Keep & go loop test_phase1.py Loop &
go vision test_phase3.py &
go index test_phase4.py &
go verify test_verify.py &
go review test_phase5.py &
go checks test_checks.py &
go shapes test_shapes.py &
go clashes test_clashes.py &
wait; bad=0
for f in "$O"/*.rc; do n=${f%.rc}; echo "$(basename "$n"): $(grep -E '^Ran' "$n") $(tail -n1 "$n")"
  [ "$(cat "$f")" = 0 ] || { bad=1; tail -n 60 "$n"; }; done
rm -rf "$O"; exit $bad
