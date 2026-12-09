#!/usr/bin/env python3
# Copyright (c) 2026, The CAMO Project
# BSD-3-Clause, see LICENSE.
"""Outside changes: lists issues and pull requests opened or updated in the last 7 days by anyone other than the
owner on CAMO's public repositories (daily, GitHub Actions in camo-status). Seal Code reads the report.

Pull requests that touch sensitive paths (consensus, cryptography, build/release, seeds, download links) are flagged.
Report only: it changes nothing.

  GITHUB_TOKEN=... python3 seal_outside.py --out outside.json
"""
import argparse
import json
import os
import time
import urllib.request

OWNER = 'camo-coin'
# Our own accounts (their issues/PRs are not outside activity). Repos moved to the camo-coin org on Dec 9.
OWN = {OWNER, 'thedifference7717-sys', 'gh0st-camo'}
REPOS = ['camo', 'ghillie', 'ghillie-mobile', 'camo-website']
SENSITIVE = ('src/crypto', 'src/ringct', 'src/cryptonote_core', 'src/cryptonote_basic', 'src/cryptonote_config.h',
             'src/hardforks', 'src/blockchain_db', 'src/p2p', 'contrib/gitian', 'contrib/depends', '.github/workflows',
             'external/', 'CMakeLists.txt', 'camo_allocation', 'website/', 'download', 'net_node')


def api(path, token=None):
    req = urllib.request.Request('https://api.github.com' + path, headers={
        'User-Agent': 'camo-seal-outside/1', 'Accept': 'application/vnd.github+json',
        **({'Authorization': 'Bearer ' + token} if token else {})})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode())


def sensitive_files(files):
    return sorted({f for f in files if any(s in f for s in SENSITIVE)})


def collect(get, now):
    since = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(now - 7 * 86400))
    items, errors = [], []
    for repo in REPOS:
        try:
            issues = get('/repos/%s/%s/issues?state=all&since=%s&per_page=100' % (OWNER, repo, since))
        except Exception as e:  # noqa: BLE001 (report the failure, keep going)
            errors.append('%s: %s' % (repo, str(e)[:100]))
            continue
        for it in issues:
            author = (it.get('user') or {}).get('login', '')
            if author in OWN or author.endswith('[bot]'):
                continue
            entry = {'repo': repo, 'number': it['number'], 'kind': 'pr' if 'pull_request' in it else 'issue',
                     'title': it.get('title', '')[:120], 'author': author, 'state': it.get('state'),
                     'url': it.get('html_url'), 'updated': it.get('updated_at')}
            if entry['kind'] == 'pr':
                try:
                    files = [f['filename'] for f in get('/repos/%s/%s/pulls/%d/files?per_page=100' %
                                                        (OWNER, repo, it['number']))]
                    entry['sensitive_files'] = sensitive_files(files)
                except Exception as e:  # noqa: BLE001
                    entry['sensitive_files'] = ['(could not list files: %s)' % str(e)[:60]]
            items.append(entry)
    return items, errors


def main():
    p = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    p.add_argument('--out', required=True)
    a = p.parse_args()
    token = os.environ.get('GITHUB_TOKEN')
    now = time.time()
    items, errors = collect(lambda path: api(path, token), now)
    flagged = [i for i in items if i.get('sensitive_files')]
    status = 'WARN' if flagged or errors else 'OK'
    doc = {'feed': 'camo-seal-outside/1', 'status': status, 'updated': int(now),
           'updated_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(now)), 'window_days': 7,
           'repos': REPOS, 'items': items, 'flagged': len(flagged), 'errors': errors}
    tmp = a.out + '.tmp'
    with open(tmp, 'w') as f:
        json.dump(doc, f, indent=1)
        f.write('\n')
    os.replace(tmp, a.out)
    print('Seal outside: %s, %d items, %d flagged, %d errors' % (status, len(items), len(flagged), len(errors)))


if __name__ == '__main__':
    main()
