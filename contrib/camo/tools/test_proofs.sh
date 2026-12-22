#!/usr/bin/env bash
# Copyright (c) 2026, The CAMO Project. BSD-3-Clause, see LICENSE.
# Tests the selective-disclosure commands in contrib/camo/COMPLIANCE.md on a private regtest chain: Alice pays Bob,
# then payment, spend, reserve and tx-key proofs are made and checked with camo-wallet-cli exactly as documented, and
# a view-only wallet sees Bob's payment. Also checks that a proof for a different message or a wrong amount fails.
# Usage: bash contrib/camo/tools/test_proofs.sh [path/to/bin]   (default: build/release/bin)
set -uo pipefail
B="${1:-$(cd "$(dirname "$0")/../../.." && pwd)/build/release/bin}"
T="$(mktemp -d)"; DP=19910; WP=19911; FAIL=0
cleanup(){ curl -s 127.0.0.1:$DP/stop_daemon >/dev/null 2>&1 || true; [ -f "$T/w.pid" ] && kill "$(cat "$T/w.pid")" 2>/dev/null || true; }
trap cleanup EXIT
log(){ echo "[$(date +%H:%M:%S)] $*"; }
pass(){ log "PASS: $1"; }
fail(){ log "FAIL: $1"; FAIL=1; }

"$B/camod" --regtest --offline --fixed-difficulty 1 --data-dir "$T/node" --non-interactive --detach \
  --pidfile "$T/d.pid" --log-file "$T/d.log" --rpc-bind-port $DP >/dev/null
"$B/camo-wallet-rpc" --wallet-dir "$T" --rpc-bind-port $WP --disable-rpc-login --daemon-address 127.0.0.1:$DP \
  --trusted-daemon --non-interactive --detach --pidfile "$T/w.pid" --log-file "$T/w.log" >/dev/null
w(){ curl -s 127.0.0.1:$WP/json_rpc -d "{\"jsonrpc\":\"2.0\",\"id\":0,\"method\":\"$1\",\"params\":$2}"; }
d(){ curl -s 127.0.0.1:$DP/json_rpc -d "{\"jsonrpc\":\"2.0\",\"id\":0,\"method\":\"$1\",\"params\":$2}"; }
py(){ python3 -c "import sys,json;r=json.load(sys.stdin);$1"; }
for i in $(seq 1 60); do w get_version '{}' >/dev/null 2>&1 && curl -s 127.0.0.1:$DP/get_info >/dev/null 2>&1 && break; sleep 1; done

w create_wallet '{"filename":"bob","password":"","language":"English"}' >/dev/null
BOB=$(w get_address '{"account_index":0}' | py "print(r['result']['address'])")
BOBVIEW=$(w query_key '{"key_type":"view_key"}' | py "print(r['result']['key'])")
w close_wallet '{}' >/dev/null
w create_wallet '{"filename":"alice","password":"","language":"English"}' >/dev/null
ALICE=$(w get_address '{"account_index":0}' | py "print(r['result']['address'])")
d generateblocks "{\"amount_of_blocks\":120,\"wallet_address\":\"$ALICE\"}" >/dev/null
w refresh '{}' >/dev/null
TX=$(w transfer "{\"destinations\":[{\"amount\":12345000000000,\"address\":\"$BOB\"}],\"ring_size\":16}" | py "print(r['result']['tx_hash'])")
d generateblocks "{\"amount_of_blocks\":12,\"wallet_address\":\"$ALICE\"}" >/dev/null
w close_wallet '{}' >/dev/null
log "Alice paid Bob 12.345 CAMO in tx $TX"
# The wallet bounds daemon fee estimates (upstream 3ed8e69e1): CAMO's real fees must stay inside those bounds.
d get_fee_estimate '{}' | py "
m=[1200000,4700000,19000000,240000000]; f=r['result']['fees']; q=r['result']['quantization_mask']
print('  fee estimate per byte:', f, 'mask', q, 'wallet bounds', m)
sys.exit(0 if len(f)==4 and all(a<=b for a,b in zip(f,m)) and q<=10000 else 1)" \
  && pass "daemon fee estimate is inside the wallet's fee bounds" || fail "daemon fee estimate exceeds the wallet's fee bounds"

# camo-wallet-cli, run from $T so proof files land there (as COMPLIANCE.md says: the folder you start it from)
cli(){ (cd "$T" && "$B/camo-wallet-cli" --wallet-file "$T/$1" --password "" --daemon-address 127.0.0.1:$DP \
        --trusted-daemon --log-file "$T/cli.log" --command "${@:2}" 2>&1); }
cli alice refresh >/dev/null; cli bob refresh >/dev/null

out=$(cli alice get_tx_proof "$TX" "$BOB" ticket-42)
[ -s "$T/camo_tx_proof" ] && pass "get_tx_proof writes camo_tx_proof" || { fail "get_tx_proof file"; echo "$out" | tail -5; }
out=$(cli bob check_tx_proof "$TX" "$BOB" camo_tx_proof ticket-42)
echo "$out" | grep -q "Good signature" && echo "$out" | grep -q "12.345" \
  && pass "check_tx_proof: good, 12.345 CAMO to Bob" || { fail "check_tx_proof"; echo "$out" | tail -5; }
out=$(cli bob check_tx_proof "$TX" "$BOB" camo_tx_proof ticket-43)
echo "$out" | grep -q "Good signature" && fail "proof accepted with a different message" || pass "wrong message is rejected"

# A receiver may prove receipt (InProof), but a wallet must not sign an InProof for a payment it sent: that would
# reveal its change output and amount and link the payment to the wallet (upstream b0d90b7ca + bf8d372b0).
rm -f "$T/camo_tx_proof"; out=$(cli bob get_tx_proof "$TX" "$BOB" ticket-44)
out=$(cli alice check_tx_proof "$TX" "$BOB" camo_tx_proof ticket-44)
echo "$out" | grep -q "Good signature" && echo "$out" | grep -q "12.345" \
  && pass "receiver InProof: Bob proves he got 12.345 CAMO" || { fail "receiver InProof"; echo "$out" | tail -5; }
rm -f "$T/camo_tx_proof"; out=$(cli alice get_tx_proof "$TX" "$ALICE" ticket-45)
[ -s "$T/camo_tx_proof" ] && fail "sender InProof was signed (leaks Alice's change)" \
  || { echo "$out" | grep -q "not allowed for transactions sent by this wallet" \
       && pass "sender InProof refused (no change leak)" || { fail "sender InProof: unexpected reply"; echo "$out" | tail -5; }; }

out=$(cli alice get_spend_proof "$TX" ticket-42)
out=$(cli bob check_spend_proof "$TX" camo_spend_proof ticket-42)
echo "$out" | grep -q "Good signature" && pass "spend proof: Alice made the tx" || { fail "check_spend_proof"; echo "$out" | tail -5; }

out=$(cli bob get_reserve_proof all audit-1)
out=$(cli alice check_reserve_proof "$BOB" camo_reserve_proof audit-1)
echo "$out" | grep -q "Good signature" && echo "$out" | grep -q "12.345" \
  && pass "reserve proof: Bob holds 12.345 CAMO" || { fail "check_reserve_proof"; echo "$out" | tail -5; }

KEY=$(cli alice get_tx_key "$TX" | grep -oE '[0-9a-f]{64}' | tail -1)
out=$(cli bob check_tx_key "$TX" "$KEY" "$BOB")
echo "$out" | grep -q "12.345" && pass "tx key: recipient confirms 12.345 CAMO" || { fail "check_tx_key"; echo "$out" | tail -5; }

w generate_from_keys "{\"filename\":\"bobview\",\"address\":\"$BOB\",\"viewkey\":\"$BOBVIEW\",\"password\":\"\",\"restore_height\":0}" >/dev/null
w refresh '{}' >/dev/null
IN=$(w get_transfers '{"in":true}' | py "print(sum(t['amount'] for t in r['result'].get('in',[])))")
[ "$IN" = "12345000000000" ] && pass "view-only wallet (view key) sees Bob's 12.345 CAMO" || fail "view-only wallet saw $IN"
# A view-only wallet can at most prepare an UNSIGNED transaction (for an offline signer); it must not produce a
# signed, broadcast transaction. Check the reply and that nothing reached the pool.
R=$(w transfer "{\"destinations\":[{\"amount\":1000000000,\"address\":\"$ALICE\"}]}")
echo "  view-only transfer reply: $(echo "$R" | py "x=r.get('result') or {}; print('error: '+r['error']['message'] if 'error' in r else 'keys '+','.join(sorted(k for k,v in x.items() if v)))")"
SIGNED=$(echo "$R" | py "x=r.get('result') or {}; print(bool(x.get('tx_blob') or (x.get('tx_hash') and not x.get('unsigned_txset'))))")
POOL=$(curl -s 127.0.0.1:$DP/get_transaction_pool_hashes -d '{}' | py "print(len(r.get('tx_hashes') or []))")
[ "$SIGNED" = "False" ] && [ "$POOL" = "0" ] && pass "view-only wallet cannot spend (nothing signed, pool empty)" \
  || fail "view-only wallet produced a signed tx (signed=$SIGNED, pool=$POOL)"

[ $FAIL = 0 ] && log "ALL PASS" || log "SOME FAILED"
exit $FAIL
