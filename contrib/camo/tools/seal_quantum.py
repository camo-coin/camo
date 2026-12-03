#!/usr/bin/env python3
# Copyright (c) 2026, The CAMO Project
# BSD-3-Clause, see LICENSE.
"""Seal Quantum: the quantum canary. Watches Bitcoin's earliest mined coins (daily, GitHub Actions in camo-status).

Bitcoin's first blocks (2009-2010) paid their rewards to bare public keys ("pay-to-public-key"), and most of those
coins have never moved. Anyone able to break elliptic-curve keys with a quantum computer could take them. Many of
them moving at once would be the strongest public sign that such a computer exists, long before it reaches CAMO.
A single one moving is probably its owner.

Watch list: the coinbase output of every 200th block from 1 to 39,801 (200 coins), read from public block explorers
(mempool.space, blockstream.info as fallback). Each run checks which have been spent since the last run.
Report only: it changes nothing. Writes a small JSON report (OK / WARN / CRIT) that Seal Command reads.

  python3 seal_quantum.py --out quantum.json --state quantum-state.json
"""
import argparse
import json
import os
import time
import urllib.request

OK, WARN, CRIT = 0, 1, 2
LEVEL = {OK: 'OK', WARN: 'WARN', CRIT: 'CRIT'}
APIS = ['https://mempool.space/api', 'https://blockstream.info/api']
HEIGHTS = list(range(1, 40000, 200))          # 200 early blocks, mined 2009-2010
UA = 'camo-seal-quantum/1'
WEEK = 7 * 86400


def fetch(path, apis=APIS, tries=3):
    """GET path from the first explorer that answers. Returns text, or None if none did."""
    for base in apis:
        for i in range(tries):
            try:
                req = urllib.request.Request(base + path, headers={'User-Agent': UA})
                with urllib.request.urlopen(req, timeout=20) as r:
                    return r.read(100000).decode()
            except Exception:  # noqa: BLE001 (any failure: retry, then try the next explorer)
                time.sleep(1 + i)
    return None


def build_watchlist(get):
    """[{height, txid}] for the coinbase of each watched block."""
    out = []
    for h in HEIGHTS:
        bhash = get('/block-height/%d' % h)
        txid = get('/block/%s/txid/0' % bhash.strip()) if bhash else None
        if txid and len(txid.strip()) == 64:
            out.append({'height': h, 'txid': txid.strip()})
        time.sleep(0.2)
    return out


def spent_status(get, watch):
    """{txid: True (spent) / False (unspent) / None (could not check)} for output 0 of each watched coinbase."""
    res = {}
    for w in watch:
        txt = get('/tx/%s/outspend/0' % w['txid'])
        try:
            res[w['txid']] = bool(json.loads(txt)['spent']) if txt else None
        except (ValueError, KeyError, TypeError):
            res[w['txid']] = None
        time.sleep(0.2)
    return res


def verdict(state, status, now):
    """Compare with the last run. Returns (level, message, newly_spent, state)."""
    known = set(state.get('unspent', []))
    checked = {t: s for t, s in status.items() if s is not None}
    unknown = len(status) - len(checked)
    first_run = 'unspent' not in state
    newly = sorted(t for t in known if checked.get(t) is True)
    events = [e for e in state.get('events', []) if now - e['time'] < WEEK]
    events += [{'time': int(now), 'txid': t} for t in newly]
    unspent_now = sorted((known - set(newly)) | {t for t, s in checked.items() if s is False} if not first_run
                         else {t for t, s in checked.items() if s is False})
    state = {'unspent': unspent_now, 'events': events, 'updated': int(now)}
    if status and unknown > len(status) // 5:
        return WARN, 'canary could not check %d of %d early coins (block explorers unreachable)' % (
            unknown, len(status)), newly, state
    if first_run:
        return OK, 'baseline: %d of %d watched early Bitcoin coins are unspent' % (len(unspent_now), len(status)), \
            newly, state
    if len(newly) >= 3 or len(events) >= 5:
        return CRIT, ('%d early Bitcoin coins moved today, %d this week: several long-dormant coins moving at once '
                      'can mean elliptic-curve keys are being broken. Check the news; see QUANTUM-PLAN.md (ACT)'
                      % (len(newly), len(events))), newly, state
    if newly:
        return WARN, ('%d early Bitcoin coin(s) moved (probably the owner; watch for more): %s'
                      % (len(newly), ', '.join(t[:16] for t in newly))), newly, state
    return OK, '%d of %d watched early Bitcoin coins still unspent; none moved' % (len(unspent_now), len(status)), \
        newly, state


def save(path, doc):
    tmp = path + '.tmp'
    with open(tmp, 'w') as f:
        json.dump(doc, f, indent=1)
        f.write('\n')
    os.replace(tmp, path)


def main():
    p = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    p.add_argument('--out', required=True, help='report file (JSON)')
    p.add_argument('--state', required=True, help='state file (watch list, unspent coins, recent moves)')
    a = p.parse_args()
    try:
        with open(a.state) as f:
            state = json.load(f)
    except (OSError, ValueError):
        state = {}
    watch = state.get('watch') or build_watchlist(fetch)
    now = time.time()
    level, msg, newly, new_state = verdict(state, spent_status(fetch, watch), now)
    new_state['watch'] = watch
    checks = [{'level': LEVEL[level], 'check': 'canary', 'message': msg}]
    doc = {'feed': 'camo-seal-quantum/1', 'status': LEVEL[level], 'updated': int(now),
           'updated_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(now)),
           'watched': len(watch), 'unspent': len(new_state['unspent']), 'moved_today': newly,
           'problems': [c for c in checks if c['level'] != 'OK'], 'checks': checks}
    save(a.out, doc)
    save(a.state, new_state)
    print('Seal Quantum: %s - %s' % (doc['status'], msg))


if __name__ == '__main__':
    main()
