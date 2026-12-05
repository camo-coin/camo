#!/bin/bash
# Copyright (c) 2026, The CAMO Project. BSD-3-Clause, see LICENSE.
# Launch-day clock rule (v1.0.1): simulates the mainnet launch on two local nodes with faked clocks (libfaketime).
# A miner node mines a few blocks offline with its clock set to M, then a fresh receiver node with its clock set to R
# syncs from it. Needs: faketime, curl, python3. Usage: bash test_launch_clock.sh [path/to/camod]
CAMOD=${1:-build/release/bin/camod}
W=$(mktemp -d); trap 'pkill -f "data-dir $W" 2>/dev/null; rm -rf "${W:?}"' EXIT
ADDR=CdffG2fKbjRKAPaePe7DJU5eja5CvpLtqByQtzegwKawKYifqATBXkFAivzmGyM4meVzGRkF7d6UpRorehPmMqrXHkgGx9D
C="--non-interactive --no-igd --no-zmq --log-level 1 --disable-dns-checkpoints --check-updates disabled --db-sync-mode fastest"
up(){ for i in $(seq 90); do curl -s -m 3 127.0.0.1:$1/get_info | grep -q height && return 0; sleep 1; done; return 1; }
height(){ curl -s -m 3 127.0.0.1:$1/get_info | python3 -c 'import sys,json;print(json.load(sys.stdin).get("height",0))' 2>/dev/null || echo 0; }
stop(){ curl -s -m 5 127.0.0.1:$1/stop_daemon >/dev/null; for i in $(seq 20); do pgrep -f "data-dir $W/$2" >/dev/null || return; sleep 1; done
  pkill -9 -f "data-dir $W/$2"; sleep 2; }
fail=0
case_(){ # name miner_clock receiver_clock expect(accept|refuse)
  rm -rf "${W:?}"/m "${W:?}"/r
  faketime -m -f "@2026-12-15 $2" "$CAMOD" --data-dir $W/m --offline --rpc-bind-port 29811 $C --log-file $W/m.log >/dev/null 2>&1 &
  up 29811 || { echo "FAIL: $1 (miner did not start)"; fail=1; return; }
  curl -s 127.0.0.1:29811/start_mining -d "{\"miner_address\":\"$ADDR\",\"threads_count\":2,\"do_background_mining\":false,\"ignore_battery\":true}" >/dev/null
  for i in $(seq 240); do h=$(height 29811); [ "$h" -gt 2 ] && break; sleep 1; done
  curl -s 127.0.0.1:29811/stop_mining >/dev/null; stop 29811 m
  faketime -m -f "@2026-12-15 $2" "$CAMOD" --data-dir $W/m --p2p-bind-ip 127.0.0.1 --p2p-bind-port 29801 --rpc-bind-port 29811 \
    --add-exclusive-node 127.0.0.1:29899 $C --log-file $W/m2.log >/dev/null 2>&1 &
  up 29811
  faketime -m -f "@2026-12-15 $3" "$CAMOD" --data-dir $W/r --p2p-bind-ip 127.0.0.1 --p2p-bind-port 29899 --rpc-bind-port 29812 \
    --add-exclusive-node 127.0.0.1:29801 $C --log-file $W/r.log >/dev/null 2>&1 &
  up 29812
  for i in $(seq 40); do rh=$(height 29812); [ "$rh" -ge "$h" ] && break; sleep 1; done
  stop 29811 m; stop 29812 r
  got=refuse; [ "$rh" -ge "$h" ] && [ "$h" -gt 1 ] && got=accept
  if [ "$got" = "$4" ]; then echo "PASS: $1 ($got, $h blocks)"; else echo "FAIL: $1 (expected $4, got $got: receiver $rh of $h)"; fail=1; fi
}
case_ "honest launch: blocks from a clock at 18:00:10, receiver at 18:00:00" 18:00:10 18:00:00 accept
case_ "early miner (clock 18:29) at 16:30 is refused (was accepted by v1.0.0)" 18:29:00 16:30:00 refuse
case_ "pre-mined blocks dated 19:55 released at 18:00:30 are refused" 19:55:00 18:00:30 refuse
case_ "a miner clock 3.5 min fast during the launch window is refused" 18:04:00 18:00:30 refuse
case_ "after 20:00 the normal 2-hour limit applies (blocks 1.5 h ahead)" 22:00:00 20:30:00 accept
[ $fail = 0 ] && echo "ALL PASS" || { echo "SOME FAILED"; exit 1; }
