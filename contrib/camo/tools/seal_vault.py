#!/usr/bin/env python3
# Copyright (c) 2026, The CAMO Project
# BSD-3-Clause, see LICENSE.
"""Seal Vault: checks that what people download is genuine (daily, GitHub Actions in camo-status).

  1. The public key on camocoin.org is CAMO's release key (fingerprint below), and the site's verify and FAQ pages
     show that fingerprint.
  2. Every download link on the site points to CAMO's own GitHub releases.
  3. For the latest release of each repository: SHA256SUMS.asc carries a good signature from the release key, every
     file in the release is in that signed list, and every file's SHA-256 matches it.
Report only: it changes nothing. Writes a JSON report (OK / WARN / CRIT) that Seal Command reads.

  python3 seal_vault.py --out vault.json [--site https://camocoin.org] [--skip-downloads]
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
import time
import urllib.error
import urllib.request

OK, WARN, CRIT = 0, 1, 2
LEVEL = {OK: 'OK', WARN: 'WARN', CRIT: 'CRIT'}
KEY_FPR = '5F1A8350C748BC43AD192472AF137B28E11A0857'
OWNER = 'camo-coin'
# Repos moved from thedifference7717-sys to camo-coin on Dec 9; old release URLs redirect, so both count as official.
OWNERS = (OWNER, 'thedifference7717-sys')
REPOS = ['camo', 'ghillie']
PAGES = ['/', '/home.html', '/verify.html', '/faq.html', '/mine.html', '/stagenet.html', '/pay.html']
FPR_PAGES = ['/verify.html', '/faq.html']
BINARY = re.compile(r'\.(exe|msi|dmg|pkg|zip|tar\.gz|tar\.bz2|tar\.xz|tgz|apk|aab|ipa|appimage|deb|rpm)$', re.I)
OFFICIAL = re.compile(r'^https://github\.com/(%s)/(%s|ghillie-mobile)/releases/download/' % (
    '|'.join(OWNERS), '|'.join(REPOS)))
UA = 'camo-seal-vault/1'


def spaced(fpr):
    return ' '.join(fpr[i:i + 4] for i in range(0, 40, 4))


def fpr_on_page(html, fpr=KEY_FPR):
    """The page shows the fingerprint (any spacing)."""
    return fpr in re.sub(r'\s+', '', html).upper() or spaced(fpr) in html


def link_findings(page, html):
    """Download links on a page: release downloads must be CAMO's; binaries must not come from elsewhere."""
    out = []
    for href in sorted(set(re.findall(r'href="([^"]+)"', html))):
        if '/releases/download/' in href and not OFFICIAL.match(href):
            out.append((CRIT, 'links', '%s links a download outside CAMO\'s releases: %s' % (page, href)))
        elif BINARY.search(href.split('?')[0]) and not OFFICIAL.match(href):
            out.append((CRIT, 'links', '%s links a program file outside CAMO\'s releases: %s' % (page, href)))
    return out


def parse_sums(text):
    """'<sha256>  <name>' lines (sha256sum / shasum -a 256; '*name' = binary mode) -> {name: sha256}."""
    sums = {}
    for line in text.splitlines():
        m = re.match(r'^([0-9a-fA-F]{64}) [ *](.+)$', line.strip())
        if m:
            sums[os.path.basename(m.group(2).strip())] = m.group(1).lower()
    return sums


def release_findings(tag, assets, signed_sums, actual, plain_sums=None):
    """assets: release file names; signed_sums: {name: sha} from the verified SHA256SUMS.asc; actual: {name: sha} of
    downloaded files (may be partial); plain_sums: the unsigned SHA256SUMS, if published."""
    out = []
    for name in sorted(assets):
        if name in ('SHA256SUMS', 'SHA256SUMS.asc', 'SHA256SUMS.slhdsa'):   # the hash list and its two signatures
            continue
        if name not in signed_sums:
            out.append((WARN, 'release', '%s: %s is not in the signed hash list' % (tag, name)))
        elif name in actual and actual[name] != signed_sums[name]:
            out.append((CRIT, 'release', '%s: %s does NOT match its signed hash (replaced file?)' % (tag, name)))
    if plain_sums is not None and plain_sums != signed_sums:
        out.append((CRIT, 'release', '%s: SHA256SUMS differs from the signed SHA256SUMS.asc' % tag))
    return out


def gpg(home, *args, data=None):
    return subprocess.run(['gpg', '--homedir', home, '--batch', '--no-tty', '--status-fd', '2'] + list(args),
                          input=data, capture_output=True, timeout=60)


def import_key(home, key_bytes):
    """Import a key into an empty keyring; returns the primary fingerprints it contained."""
    gpg(home, '--import', data=key_bytes)
    out = gpg(home, '--with-colons', '--fingerprint', '--list-keys').stdout.decode()
    fprs, primary = [], False
    for line in out.splitlines():
        f = line.split(':')
        if f[0] == 'pub':
            primary = True
        elif f[0] == 'fpr' and primary:
            fprs.append(f[9])
            primary = False
    return fprs


def verify_clearsigned(home, asc_bytes, fpr=KEY_FPR):
    """(good, signed_text). good only for a valid signature by `fpr` (primary key or its subkey)."""
    r = gpg(home, '--decrypt', data=asc_bytes)
    status = r.stderr.decode('utf-8', 'replace')
    good = r.returncode == 0 and '[GNUPG:] GOODSIG ' in status and any(
        l.startswith('[GNUPG:] VALIDSIG ') and fpr in l.split()[2:] for l in status.splitlines())
    return good, r.stdout.decode('utf-8', 'replace')


def fetch(url, token=None, limit=None):
    headers = {'User-Agent': UA}
    if token and url.startswith('https://api.github.com/'):
        headers['Authorization'] = 'Bearer ' + token
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=60) as r:
        return r.read(limit) if limit else r.read()


def sha256_url(url):
    h = hashlib.sha256()
    with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA}), timeout=120) as r:
        for chunk in iter(lambda: r.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def run(site, token, downloads):
    checks = []

    def add(level, name, msg):
        checks.append({'level': LEVEL[level], 'check': name, 'message': msg})

    home = tempfile.mkdtemp(prefix='seal-vault-gpg-')
    os.chmod(home, 0o700)
    try:
        try:
            fprs = import_key(home, fetch(site + '/assets/camo-release.asc'))
            if fprs != [KEY_FPR]:
                add(CRIT, 'key', 'the key on %s/assets/camo-release.asc is %s, not CAMO\'s release key %s' % (
                    site, ', '.join(fprs) or 'unreadable', spaced(KEY_FPR)))
            else:
                add(OK, 'key', 'published release key is %s' % spaced(KEY_FPR))
        except Exception as e:  # noqa: BLE001
            add(WARN, 'key', 'could not read the release key from the site (%s)' % str(e)[:120])
        for page in PAGES:
            try:
                html = fetch(site + page).decode('utf-8', 'replace')
            except Exception as e:  # noqa: BLE001
                add(WARN, 'page', 'could not read %s%s (%s)' % (site, page, str(e)[:100]))
                continue
            if page in FPR_PAGES and not fpr_on_page(html):
                add(CRIT, 'fingerprint', '%s%s no longer shows the release key fingerprint' % (site, page))
            for lvl, name, msg in link_findings(page, html):
                add(lvl, name, msg)
        for repo in REPOS:
            try:
                rel = json.loads(fetch('https://api.github.com/repos/%s/%s/releases/latest' % (OWNER, repo), token))
            except urllib.error.HTTPError as e:
                if e.code == 404:
                    add(OK, 'release', '%s: no release published yet' % repo)
                else:
                    add(WARN, 'release', '%s: could not read releases (HTTP %d)' % (repo, e.code))
                continue
            except Exception as e:  # noqa: BLE001
                add(WARN, 'release', '%s: could not read releases (%s)' % (repo, str(e)[:100]))
                continue
            tag = '%s %s' % (repo, rel.get('tag_name'))
            assets = {a['name']: a['browser_download_url'] for a in rel.get('assets', [])}
            if 'SHA256SUMS.asc' not in assets:
                add(WARN, 'release', '%s has no signed hash list (SHA256SUMS.asc)' % tag)
                continue
            good, signed = verify_clearsigned(home, fetch(assets['SHA256SUMS.asc']))
            if not good:
                add(CRIT, 'release', '%s: SHA256SUMS.asc is NOT signed by CAMO\'s release key' % tag)
                continue
            signed_sums = parse_sums(signed)
            plain = parse_sums(fetch(assets['SHA256SUMS']).decode()) if 'SHA256SUMS' in assets else None
            actual = {}
            if downloads:
                for name, url in assets.items():
                    if name in signed_sums:
                        actual[name] = sha256_url(url)
            found = release_findings(tag, assets, signed_sums, actual, plain)
            for lvl, name, msg in found:
                add(lvl, name, msg)
            if not found:
                add(OK, 'release', '%s: signature good, %d file(s) match' % (tag, len(actual) or len(signed_sums)))
    finally:
        shutil.rmtree(home, ignore_errors=True)
    return checks


def report(checks, now):
    worst = max((k for k, v in LEVEL.items() for c in checks if c['level'] == v), default=OK)
    return {'feed': 'camo-seal-vault/1', 'status': LEVEL[worst], 'updated': int(now),
            'updated_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(now)),
            'problems': [c for c in checks if c['level'] != 'OK'], 'checks': checks}


def main():
    p = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    p.add_argument('--out', required=True, help='report file (JSON)')
    p.add_argument('--site', default='https://camocoin.org')
    p.add_argument('--skip-downloads', action='store_true', help='check signatures and links, not file hashes')
    a = p.parse_args()
    doc = report(run(a.site.rstrip('/'), os.environ.get('GITHUB_TOKEN'), not a.skip_downloads), time.time())
    tmp = a.out + '.tmp'
    with open(tmp, 'w') as f:
        json.dump(doc, f, indent=1)
        f.write('\n')
    os.replace(tmp, a.out)
    print('Seal Vault: %s' % doc['status'])
    for c in doc['checks']:
        print('  %-4s %-12s %s' % (c['level'], c['check'], c['message']))


if __name__ == '__main__':
    main()
