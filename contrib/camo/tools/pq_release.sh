#!/usr/bin/env bash
# Copyright (c) 2026, The CAMO Project. BSD-3-Clause, see LICENSE.
# Quantum-safe second signature for CAMO releases: SLH-DSA (NIST FIPS 205, hash-based) on SHA256SUMS, next to the
# usual GPG signature. Hash-based signatures stay secure against quantum computers; they rely only on hash functions.
# Needs OpenSSL 3.5 or newer (Mac: brew install openssl@3, then use $(brew --prefix openssl@3)/bin/openssl).
#
#   bash pq_release.sh keygen <dir>                  once: writes <dir>/camo-release-pq.key (SECRET, passphrase) and
#                                                    <dir>/camo-release-pq.pub; prints the public key fingerprint
#   bash pq_release.sh sign <key> SHA256SUMS         writes SHA256SUMS.slhdsa (asks for the key passphrase)
#   bash pq_release.sh verify <pub> SHA256SUMS SHA256SUMS.slhdsa
#   bash pq_release.sh fingerprint <pub>             SHA-256 of the public key (published on camocoin.org/verify.html)
set -euo pipefail
ALG=SLH-DSA-SHA2-256s     # FIPS 205, highest security category, small "s" variant: slow to sign, quick to verify
OPENSSL=${OPENSSL:-openssl}
need(){
  local v; v=$("$OPENSSL" version | awk '{print $2}')
  case "$v" in 3.[5-9]*|3.[1-9][0-9]*|[4-9].*) ;; *) echo "Need OpenSSL 3.5+ (have $v). Mac: OPENSSL=\$(brew --prefix openssl@3)/bin/openssl" >&2; exit 2;; esac
}
fpr(){ "$OPENSSL" pkey -pubin -in "$1" -outform DER | "$OPENSSL" dgst -sha256 -r | cut -c1-64 | sed 's/.\{8\}/& /g;s/ $//' | tr a-f A-F; }
cmd=${1:-}; shift || true
case "$cmd" in
  keygen)
    need; d=${1:?dir}; mkdir -p "$d"; umask 077
    [ -e "$d/camo-release-pq.key" ] && { echo "$d/camo-release-pq.key exists; not overwriting" >&2; exit 1; }
    "$OPENSSL" genpkey -algorithm "$ALG" -aes-256-cbc -out "$d/camo-release-pq.key"
    "$OPENSSL" pkey -in "$d/camo-release-pq.key" -pubout -out "$d/camo-release-pq.pub"
    echo "public key: $d/camo-release-pq.pub"; echo "fingerprint: $(fpr "$d/camo-release-pq.pub")"
    echo "Back up camo-release-pq.key on both encrypted USB sticks, with the GPG release key." ;;
  sign)
    need; key=${1:?key}; sums=${2:?SHA256SUMS}
    "$OPENSSL" pkeyutl -sign -inkey "$key" -rawin -in "$sums" -out "$sums.slhdsa"
    echo "wrote $sums.slhdsa ($(wc -c < "$sums.slhdsa") bytes)" ;;
  verify)
    need; pub=${1:?pub}; sums=${2:?SHA256SUMS}; sig=${3:?SHA256SUMS.slhdsa}
    if "$OPENSSL" pkeyutl -verify -pubin -inkey "$pub" -rawin -in "$sums" -sigfile "$sig" >/dev/null 2>&1; then
      echo "GOOD quantum-safe signature (SLH-DSA) by CAMO release key $(fpr "$pub")"
    else
      echo "BAD signature: do not use these files" >&2; exit 1
    fi ;;
  fingerprint) need; fpr "${1:?pub}" ;;
  *) sed -n '2,13p' "$0"; exit 2 ;;
esac
