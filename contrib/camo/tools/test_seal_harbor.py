#!/usr/bin/env python3
# Copyright (c) 2026, The CAMO Project
# BSD-3-Clause, see LICENSE.
"""Offline tests for seal_harbor.py's verdicts. Run: python3 contrib/camo/tools/test_seal_harbor.py"""
import importlib.util
import os
import sys

spec = importlib.util.spec_from_file_location('seal_harbor', os.path.join(os.path.dirname(__file__), 'seal_harbor.py'))
h = importlib.util.module_from_spec(spec)
spec.loader.exec_module(h)
failed = 0


def expect(name, got, level, text=None):
    global failed
    ok = got[0] == level and (text is None or text in got[1])
    print('%s: %s%s' % ('PASS' if ok else 'FAIL', name, '' if ok else ' (got %r)' % (got,)))
    failed += not ok


expect('GitHub Pages addresses are OK', h.dns_verdict(['185.199.108.153', '185.199.111.153']), h.OK)
expect('a foreign address is CRIT (hijack)', h.dns_verdict(['185.199.108.153', '6.6.6.6']), h.CRIT, '6.6.6.6')
expect('no address is CRIT', h.dns_verdict([]), h.CRIT, 'no address')
expect('first name-server reading is OK', h.ns_verdict(None, ['a.ns.', 'b.ns.']), h.OK)
expect('same name servers (any order) are OK', h.ns_verdict(['b.ns.', 'a.ns.'], ['a.ns.', 'b.ns.']), h.OK)
expect('changed name servers are WARN', h.ns_verdict(['a.ns.', 'b.ns.'], ['evil.ns.']), h.WARN, 'evil.ns.')
expect('unreadable name servers are WARN', h.ns_verdict(['a.ns.'], []), h.WARN)
expect('certificate with 60 days is OK', h.cert_verdict(60), h.OK)
expect('certificate with 10 days is WARN', h.cert_verdict(10), h.WARN)
expect('certificate with 1 day is CRIT', h.cert_verdict(1), h.CRIT)
expect('invalid certificate is CRIT', h.cert_verdict(None), h.CRIT, 'did not validate')
expect('both seeds up is OK', h.seeds_verdict({'a:1': True, 'b:1': True}), h.OK)
expect('one seed down is WARN', h.seeds_verdict({'a:1': True, 'b:1': False}), h.WARN, 'b:1')
expect('all seeds down is CRIT', h.seeds_verdict({'a:1': False, 'b:1': False}), h.CRIT)
rep = h.report([{'level': 'OK', 'check': 'dns', 'message': ''}, {'level': 'WARN', 'check': 'seeds', 'message': 'x'}],
               1797400000, 'camo-seal-harbor/1')
expect('report takes the worst level and lists problems',
       (h.OK, '') if rep['status'] == 'WARN' and len(rep['problems']) == 1 else (h.CRIT, str(rep)), h.OK)

print('ALL PASS' if not failed else '%d FAILED' % failed)
sys.exit(1 if failed else 0)
