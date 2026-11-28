#!/bin/bash
# Resumed rev3-vs-rev4C regression after the 2026-11-26 16:28 Docker/WSL interruption.
# New working directory: the partial outputs in ../regression/ are preserved untouched.
# Two streams; ~10-12 concurrent ngspice processes (15 GB RAM, ~1-1.4 GB per 1 ms wrapper transient).
cd "$(dirname "$0")"
PY="python3 -I -u"
fam() { # fam <family> <workers> <timeout_s>
  echo "== $1 start $(date '+%F %T')"
  for r in rev3 C; do timeout $3 $PY run_family.py $r $1 $2 > log_${r}_$1.txt 2>&1 & done; wait
  echo "== $1 done  $(date '+%F %T')"; tail -qn 2 log_rev3_$1.txt log_C_$1.txt
}
( while true; do echo "$(date '+%F %T') $(free -m | awk '/Mem:/{print "used_MB="$3" avail_MB="$7}') ngspice=$(pgrep -c ngspice)"; sleep 60; done ) > mem.log 2>&1 &
MEM=$!
( fam vslow_AB 2 20000; fam waves 3 20000 ) > stream1.log 2>&1 &
( fam pvt 4 30000; fam dcpoint 4 30000; fam load 5 30000; fam rccorners 5 30000; fam res 5 30000; fam mc 5 30000; fam envelope 5 40000 ) > stream2.log 2>&1 &
wait %2 %3
kill $MEM
echo "CAMPAIGN_RESUME DONE $(date '+%F %T')" >> stream2.log
