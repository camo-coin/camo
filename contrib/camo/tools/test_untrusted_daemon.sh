#!/usr/bin/env bash
# CAMO test: a remote daemon is untrusted, so it must not be able to lower the wallet's ring size.
# A small proxy sits between camo-wallet-rpc and a private regtest camod and answers hard_fork_info as if
# fork versions 2-15 never started (earliest_height = max). The wallet must still build ring-16 transactions:
# it decides the fork rules from its own built-in table, never from the daemon.
# Usage: bash contrib/camo/tools/test_untrusted_daemon.sh [path/to/bin]   (default: build/release/bin)
set -euo pipefail
B="${1:-$(cd "$(dirname "$0")/../../.." && pwd)/build/release/bin}"
T="$(mktemp -d)"; DP=19910; PP=19911; WP=19912
cleanup(){
  curl -s 127.0.0.1:$DP/stop_daemon >/dev/null 2>&1 || true
  [ -f "$T/w.pid" ] && kill "$(cat "$T/w.pid")" 2>/dev/null || true
  [ -f "$T/p.pid" ] && kill "$(cat "$T/p.pid")" 2>/dev/null || true
  sleep 1; rm -rf "$T"
}
trap cleanup EXIT

cat > "$T/proxy.py" <<'EOF'
import http.client, http.server, json, sys
UP = int(sys.argv[2]); LIES = {'n': 0}
class H(http.server.BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'
    def log_message(self, *a): pass
    def handle_one(self, method):
        n = int(self.headers.get('Content-Length') or 0); body = self.rfile.read(n) if n else None
        c = http.client.HTTPConnection('127.0.0.1', UP, timeout=60)
        c.request(method, self.path, body, {k: v for k, v in self.headers.items() if k.lower() not in ('host', 'connection')})
        r = c.getresponse(); data = r.read()
        if self.path == '/json_rpc' and body:
            try:
                req = json.loads(body)
                if req.get('method') == 'hard_fork_info' and 2 <= int((req.get('params') or {}).get('version', 0)) <= 15:
                    j = json.loads(data); j['result']['earliest_height'] = 2**64 - 1; data = json.dumps(j).encode()
                    LIES['n'] += 1; open(sys.argv[3], 'w').write(str(LIES['n']))
            except Exception:
                pass
        self.send_response(r.status)
        for k, v in r.getheaders():
            if k.lower() not in ('content-length', 'connection', 'transfer-encoding'):
                self.send_header(k, v)
        self.send_header('Content-Length', str(len(data))); self.end_headers(); self.wfile.write(data)
    def do_POST(self): self.handle_one('POST')
    def do_GET(self): self.handle_one('GET')
http.server.ThreadingHTTPServer(('127.0.0.1', int(sys.argv[1])), H).serve_forever()
EOF

"$B/camod" --regtest --offline --fixed-difficulty 1 --data-dir "$T/node" --non-interactive --detach \
  --pidfile "$T/d.pid" --log-file "$T/d.log" --rpc-bind-port $DP >/dev/null
python3 "$T/proxy.py" $PP $DP "$T/lies" & echo $! > "$T/p.pid"
# untrusted daemon: no --trusted-daemon, and the wallet talks only to the lying proxy
"$B/camo-wallet-rpc" --wallet-dir "$T" --rpc-bind-port $WP --disable-rpc-login --daemon-address 127.0.0.1:$PP \
  --untrusted-daemon --non-interactive --detach --pidfile "$T/w.pid" --log-file "$T/w.log" >/dev/null

w(){ curl -s 127.0.0.1:$WP/json_rpc -d "{\"jsonrpc\":\"2.0\",\"id\":0,\"method\":\"$1\",\"params\":$2}"; }
d(){ curl -s 127.0.0.1:$DP/json_rpc -d "{\"jsonrpc\":\"2.0\",\"id\":0,\"method\":\"$1\",\"params\":$2}"; }
py(){ python3 -c "import sys,json;r=json.load(sys.stdin);$1"; }
for i in $(seq 1 60); do w get_version '{}' >/dev/null 2>&1 && curl -s 127.0.0.1:$PP/get_info >/dev/null 2>&1 && break; sleep 1; done

w create_wallet '{"filename":"bob","password":"","language":"English"}' >/dev/null
BOB=$(w get_address '{"account_index":0}' | py "print(r['result']['address'])")
w close_wallet '{}' >/dev/null
w create_wallet '{"filename":"alice","password":"","language":"English"}' >/dev/null
ALICE=$(w get_address '{"account_index":0}' | py "print(r['result']['address'])")
d generateblocks "{\"amount_of_blocks\":200,\"wallet_address\":\"$ALICE\"}" >/dev/null
w refresh '{}' >/dev/null

FAIL=0
check(){ # $1 label, $2 transfer params (ring_size part)
  local out tx ring
  out=$(w transfer "{\"destinations\":[{\"amount\":1000000000000,\"address\":\"$BOB\"}]$2}")
  tx=$(echo "$out" | py "print(r.get('result',{}).get('tx_hash',''))")
  if [ -z "$tx" ]; then echo "FAIL $1: transfer refused: $(echo "$out" | head -c 300)"; FAIL=1; return; fi
  ring=$(curl -s 127.0.0.1:$DP/get_transactions -d "{\"txs_hashes\":[\"$tx\"],\"decode_as_json\":true}" | py "
t=json.loads(r['txs'][0]['as_json']); print(sorted({len(i['key']['key_offsets']) for i in t['vin']}))")
  if [ "$ring" = "[16]" ]; then echo "OK   $1: ring size $ring"; else echo "FAIL $1: ring size $ring (want [16])"; FAIL=1; fi
  d generateblocks "{\"amount_of_blocks\":2,\"wallet_address\":\"$ALICE\"}" >/dev/null; w refresh '{}' >/dev/null
}
check "default ring size" ""
check "ring_size 1 requested" ",\"ring_size\":1"
check "ring_size 16 requested" ",\"ring_size\":16"
echo "daemon lies sent by the proxy: $(cat "$T/lies" 2>/dev/null || echo 0) (0 is fine: the wallet no longer asks)"
[ $FAIL = 0 ] && echo "ALL PASSED" || { echo "SOME FAILED"; exit 1; }
