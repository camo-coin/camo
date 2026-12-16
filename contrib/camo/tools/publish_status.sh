#!/usr/bin/env bash
# Copyright (c) 2026, The CAMO Project. BSD-3-Clause, see LICENSE.
# Publish this seed's Seal Watch status feed (OK / CAUTION / HOLD) to its own public repository
# camo-status-<seed name> (e.g. camo-coin/camo-status-seed1, file seed1.json), where exchanges, pools and swap makers
# poll it. Run every minute by the camo-status-publish timer (install-alarm.sh
# --status NAME). Pushes when the status or its reasons change, and every 30 minutes as a heartbeat (so a stale
# file means this seed's watch has stopped). Each seed has its own repository and its own deploy key (since Dec 16,
# 2026), so a compromised seed can only change its own feed: not the other seed's, not the Seals workflow in
# camo-status, and never code or download links.
#   publish_status.sh <status.json> <seed name> [repo dir]
set -euo pipefail
SRC=${1:?usage: publish_status.sh <status.json> <seed name> [repo dir]}
NAME=${2:?seed name}
[[ "$NAME" =~ ^[a-z0-9-]{1,32}$ ]] || { echo "seed name: 1-32 lowercase letters, digits or -" >&2; exit 1; }
DIR=${3:-$HOME/camo-status-$NAME}
REPO=${CAMO_STATUS_REPO:-git@github.com:camo-coin/camo-status-$NAME.git}
KEY=${CAMO_STATUS_KEY:-$HOME/.ssh/camo-status-$NAME}
HEARTBEAT=${CAMO_STATUS_HEARTBEAT:-1800}
[ -s "$SRC" ] || exit 0                               # the watch hasn't written its first status yet
export GIT_SSH_COMMAND="ssh -i $KEY -o IdentitiesOnly=yes -o StrictHostKeyChecking=accept-new -o BatchMode=yes"
[ -d "$DIR/.git" ] || git clone -q "$REPO" "$DIR"
cd "$DIR"
git config user.name "Seal Watch ($NAME)"; git config user.email camocoin@proton.me
git pull -q --rebase
# what matters for change detection: status + reasons + until (not the timestamp)
key(){ [ -f "$1" ] && python3 -c "import json,sys;d=json.load(open(sys.argv[1]));print(d['status'],d.get('until'),d['reasons'])" "$1" || echo none; }
OUT="$NAME.json"
changed=0; [ "$(key "$SRC")" != "$(key "$OUT")" ] && changed=1
last=$(git log -1 --format=%ct -- "$OUT" 2>/dev/null || true)
age=$(( $(date +%s) - ${last:-0} ))
[ $changed = 1 ] || [ $age -ge "$HEARTBEAT" ] || exit 0
cp "$SRC" "$OUT"
git add "$OUT"
git diff --cached --quiet && exit 0
STATUS=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['status'])" "$OUT")
git commit -q -m "$NAME: $STATUS"
for i in 1 2 3 4; do
  git push -q origin HEAD && exit 0
  sleep $((i * 3)); git pull -q --rebase
done
echo "push failed" >&2; exit 1
