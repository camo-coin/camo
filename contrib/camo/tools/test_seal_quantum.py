#!/usr/bin/env python3
# Copyright (c) 2026, The CAMO Project
# BSD-3-Clause, see LICENSE.
"""Offline tests for seal_quantum.py (the quantum canary). Run: python3 contrib/camo/tools/test_seal_quantum.py"""
import importlib.util
import json
import os
import sys

spec = importlib.util.spec_from_file_location('seal_quantum', os.path.join(os.path.dirname(__file__), 'seal_quantum.py'))
q = importlib.util.module_from_spec(spec)
spec.loader.exec_module(q)
q.time.sleep = lambda s: None   # no waiting in tests
failed = 0


def check(name, ok, detail=''):
    global failed
    print('%s: %s%s' % ('PASS' if ok else 'FAIL', name, '' if ok else ' (%s)' % detail))
    failed += not ok


T = ['%064x' % i for i in range(10)]
NOW = 1800000000

# Watch list from a fake explorer
fake = {'/block-height/1': 'h1\n', '/block/h1/txid/0': T[0], '/block-height/201': 'h201', '/block/h201/txid/0': T[1]}
q.HEIGHTS = [1, 201, 401]
w = q.build_watchlist(lambda p: fake.get(p))
check('watch list built from explorer answers, unreachable block skipped',
      w == [{'height': 1, 'txid': T[0]}, {'height': 201, 'txid': T[1]}], w)

# Spent status parsing
answers = {'/tx/%s/outspend/0' % T[0]: '{"spent":false}', '/tx/%s/outspend/0' % T[1]: '{"spent":true,"txid":"x"}',
           '/tx/%s/outspend/0' % T[2]: 'garbage'}
st = q.spent_status(lambda p: answers.get(p), [{'txid': t} for t in T[:4]])
check('outspend parsed (False/True/None for garbage or no answer)', st == {T[0]: False, T[1]: True, T[2]: None,
                                                                          T[3]: None}, st)

# First run: baseline
lvl, msg, new, s = q.verdict({}, {t: (i % 2 == 1) for i, t in enumerate(T)}, NOW)
check('first run is a baseline (OK), records unspent coins', lvl == q.OK and s['unspent'] == sorted(T[0::2]) and
      new == [], (lvl, msg, s))

# Nothing moved
lvl, msg, new, s2 = q.verdict(s, {t: (i % 2 == 1) for i, t in enumerate(T)}, NOW + 86400)
check('nothing moved: OK', lvl == q.OK and new == [] and s2['unspent'] == s['unspent'], (lvl, msg))

# One old coin moved: WARN
st = {t: (i % 2 == 1) for i, t in enumerate(T)}; st[T[0]] = True
lvl, msg, new, s3 = q.verdict(s2, st, NOW + 2 * 86400)
check('one dormant coin moved: WARN, probably the owner', lvl == q.WARN and new == [T[0]] and T[0] not in s3['unspent'],
      (lvl, msg))

# Three at once: CRIT
st = {t: True for t in T}; st[T[8]] = False
lvl, msg, new, s4 = q.verdict(s3, st, NOW + 3 * 86400)
check('three or more at once: CRIT (quantum warning)', lvl == q.CRIT and len(new) == 3 and 'QUANTUM-PLAN' in msg,
      (lvl, msg, new))

# Slow trickle: 5 within a week is CRIT even if never 3 in one day
s = {'unspent': T[:6], 'events': [{'time': NOW - 3600 * i, 'txid': 'old%d' % i} for i in range(4)]}
st = {t: False for t in T[:6]}; st[T[0]] = True
lvl, msg, new, _ = q.verdict(s, st, NOW)
check('fifth move within a week: CRIT', lvl == q.CRIT, (lvl, msg))
s['events'] = [{'time': NOW - 8 * 86400, 'txid': 'stale'}] * 4
lvl, msg, new, s5 = q.verdict(s, st, NOW)
check('moves older than a week are forgotten', lvl == q.WARN and len(s5['events']) == 1, (lvl, msg, s5['events']))

# Explorers down
lvl, msg, new, s6 = q.verdict(s2, {t: None for t in T}, NOW)
check('explorers unreachable: WARN, and the unspent list is kept', lvl == q.WARN and 'could not check' in msg and
      s6['unspent'] == s2['unspent'], (lvl, msg))

# Report shape through main()
import tempfile
d = tempfile.mkdtemp()
q.fetch = lambda p, *a, **k: {'/tx/%s/outspend/0' % T[0]: '{"spent":false}'}.get(p)
json.dump({'watch': [{'height': 1, 'txid': T[0]}]}, open(os.path.join(d, 's.json'), 'w'))
sys.argv = ['x', '--out', os.path.join(d, 'q.json'), '--state', os.path.join(d, 's.json')]
q.main()
doc = json.load(open(os.path.join(d, 'q.json')))
check('report has feed/status/updated/problems', doc['feed'] == 'camo-seal-quantum/1' and doc['status'] == 'OK' and
      doc['watched'] == 1 and doc['problems'] == [], doc)

print('ALL PASS' if not failed else '%d FAILED' % failed)
sys.exit(1 if failed else 0)
