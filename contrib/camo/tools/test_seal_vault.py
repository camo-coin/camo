#!/usr/bin/env python3
# Copyright (c) 2026, The CAMO Project
# BSD-3-Clause, see LICENSE.
"""Offline tests for seal_vault.py: link rules, hash lists, release checks, and real gpg signature checks with
throwaway test keys (never the release key). Run: python3 contrib/camo/tools/test_seal_vault.py"""
import importlib.util
import os
import shutil
import subprocess
import sys
import tempfile

spec = importlib.util.spec_from_file_location('seal_vault', os.path.join(os.path.dirname(__file__), 'seal_vault.py'))
v = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v)
failed = 0


def check(name, ok, detail=''):
    global failed
    print('%s: %s%s' % ('PASS' if ok else 'FAIL', name, '' if ok else ' (%s)' % detail))
    failed += not ok


# Fingerprint shown on the site
check('fingerprint found with spaces', v.fpr_on_page('<code>5F1A 8350 C748 BC43 AD19  2472 AF13 7B28 E11A 0857</code>'))
check('fingerprint found without spaces', v.fpr_on_page('fpr 5f1a8350c748bc43ad192472af137b28e11a0857'))
check('a different fingerprint is not', not v.fpr_on_page('<code>5F1A 8350 C748 BC43 AD19 2472 AF13 7B28 E11A 0858</code>'))

# Download links
good = ('<a href="https://github.com/camo-coin/camo/releases/download/v1.0.0/camo-x86_64-linux-gnu.tar.bz2">'
        '<a href="https://github.com/xmrig/xmrig/releases">xmrig</a><a href="verify.html">')
check('official release links are fine', v.link_findings('/', good) == [], v.link_findings('/', good))
old = '<a href="https://github.com/thedifference7717-sys/ghillie/releases/download/v0.9.2/ghillie.dmg">'
check('pre-move owner links (redirect) are still official', v.link_findings('/', old) == [], v.link_findings('/', old))
bad = v.link_findings('/', '<a href="https://evil.example/camo-setup.exe"><a href="https://github.com/'
                           'evil/camo/releases/download/v1/camo.zip">')
check('foreign download links are CRIT', len(bad) == 2 and all(f[0] == v.CRIT for f in bad), bad)

# Hash lists and release contents
H1, H2 = 'a' * 64, 'b' * 64
sums = v.parse_sums('%s  camo-linux.tar.bz2\n%s *camo-win.zip\n# comment\n' % (H1, H2.upper()))
check('hash list parses (text and binary mode)', sums == {'camo-linux.tar.bz2': H1, 'camo-win.zip': H2}, sums)
assets = ['camo-linux.tar.bz2', 'camo-win.zip', 'SHA256SUMS', 'SHA256SUMS.asc']
check('matching release is clean', v.release_findings('v1', assets, sums, dict(sums), dict(sums)) == [])
check('the quantum-safe signature file is not a release file', v.release_findings('v1', assets + ['SHA256SUMS.slhdsa'], sums, dict(sums), dict(sums)) == [])
f = v.release_findings('v1', assets, sums, {'camo-linux.tar.bz2': 'c' * 64})
check('a replaced file is CRIT', [x[0] for x in f] == [v.CRIT] and 'replaced' in f[0][2], f)
f = v.release_findings('v1', assets + ['extra.exe'], sums, {})
check('an unsigned extra file is WARN', [x[0] for x in f] == [v.WARN] and 'extra.exe' in f[0][2], f)
f = v.release_findings('v1', assets, sums, {}, {'camo-linux.tar.bz2': H1})
check('unsigned SHA256SUMS differing from the signed one is CRIT', [x[0] for x in f] == [v.CRIT], f)

# Real signatures with throwaway keys
if shutil.which('gpg'):
    work = tempfile.mkdtemp(prefix='vault-test-')
    try:
        def keyhome(name):
            home = os.path.join(work, name)
            os.mkdir(home, 0o700)
            subprocess.run(['gpg', '--homedir', home, '--batch', '--passphrase', '', '--quick-gen-key',
                            '%s <test@invalid>' % name, 'ed25519', 'sign', '1d'], check=True, capture_output=True)
            out = subprocess.run(['gpg', '--homedir', home, '--with-colons', '--fingerprint', '--list-keys'],
                                 capture_output=True, text=True).stdout
            fpr = [l.split(':')[9] for l in out.splitlines() if l.startswith('fpr')][0]
            pub = subprocess.run(['gpg', '--homedir', home, '--armor', '--export', fpr], capture_output=True).stdout
            return home, fpr, pub

        rel_home, rel_fpr, rel_pub = keyhome('release')
        evil_home, evil_fpr, _ = keyhome('evil')
        text = '%s  camo-linux.tar.bz2\n' % H1

        def clearsign(home, fpr):
            return subprocess.run(['gpg', '--homedir', home, '--batch', '--local-user', fpr, '--clearsign'],
                                  input=text.encode(), capture_output=True, check=True).stdout

        check_home = os.path.join(work, 'check')
        os.mkdir(check_home, 0o700)
        check('importing the published key gives its fingerprint', v.import_key(check_home, rel_pub) == [rel_fpr])
        ok, signed = v.verify_clearsigned(check_home, clearsign(rel_home, rel_fpr), rel_fpr)
        check('good signature verifies and yields the list', ok and v.parse_sums(signed) == {'camo-linux.tar.bz2': H1},
              signed)
        ok, _ = v.verify_clearsigned(check_home, clearsign(evil_home, evil_fpr), rel_fpr)
        check('a signature by another key is rejected', not ok)
        tampered = clearsign(rel_home, rel_fpr).replace(H1.encode(), b'd' * 64)
        ok, _ = v.verify_clearsigned(check_home, tampered, rel_fpr)
        check('a tampered hash list is rejected', not ok)
    finally:
        subprocess.run(['gpgconf', '--homedir', work, '--kill', 'all'], capture_output=True)
        shutil.rmtree(work, ignore_errors=True)
else:
    print('SKIP: gpg not installed (signature tests)')

print('ALL PASS' if not failed else '%d FAILED' % failed)
sys.exit(1 if failed else 0)
