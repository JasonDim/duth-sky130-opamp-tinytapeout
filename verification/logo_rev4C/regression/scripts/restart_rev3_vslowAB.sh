#!/bin/bash
# 2026-11-28 14:07: rev3 vslow_AB attempt 1 imported the unpatched simlib.py (startup race with rev3 pvt: one process
# copied simlib before patching, the other imported it in between). The decks had no 'save' line and a 1800 s timeout.
# Attempt 1 was stopped after ~11 min; its run directories and log are kept with the suffix _attempt1_unpatched_simlib_race.
cd "$(dirname "$0")"
for d in vslowAB_A vslowAB_B; do mv rev3/runs/$d rev3/runs/${d}_attempt1_unpatched_simlib_race; done
mv log_rev3_vslow_AB.txt log_rev3_vslow_AB_attempt1_unpatched_simlib_race.txt
grep -q "timeout=7200" rev3/simlib.py && grep -q "save v(eout)" rev3/simlib.py || { echo "simlib not patched"; exit 1; }
exec timeout 20000 python3 -I -u run_family.py rev3 vslow_AB 2 > log_rev3_vslow_AB.txt 2>&1
