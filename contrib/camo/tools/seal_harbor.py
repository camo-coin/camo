#!/usr/bin/env python3
# Copyright (c) 2026, The CAMO Project
# BSD-3-Clause, see LICENSE.
"""Seal Harbor: watches CAMO's public infrastructure from the outside (hourly, GitHub Actions in camo-status).

Checks: camocoin.org still points at GitHub Pages (a changed address or name server can mean a domain hijack), its
HTTPS certificate is valid and not about to expire, the main pages answer, and the seed nodes accept connections.
Report only: it changes nothing. Writes a small JSON report (OK / WARN / CRIT) that Seal Command reads.
The seed's own disk space is checked on the seed itself (camo_health.py --disk).

  python3 seal_harbor.py --out harbor.json --state harbor-state.json [--seed HOST:PORT ...]
"""
import argparse
import json
import os
import socket
import ssl
import subprocess
import time
import urllib.request

OK, WARN, CRIT = 0, 1, 2
LEVEL = {OK: 'OK', WARN: 'WARN', CRIT: 'CRIT'}
SITE = 'camocoin.org'
PAGES_IPS = {'185.199.108.153', '185.199.109.153', '185.199.110.153', '185.199.111.153'}   # GitHub Pages
PAGES_HOST = 'thedifference7717-sys.github.io.'
PAGES = ['/', '/home.html', '/status.html', '/verify.html']
SEEDS = ['34.171.218.2:39740', '3.134.132.214:39740']      # stagenet P2P; mainnet: 19740 from Dec 14
UA = 'camo-seal-harbor/1'


def dns_verdict(ips):
    """camocoin.org's A records must all be GitHub Pages addresses."""
    if not ips:
        return CRIT, '%s has no address (DNS broken or the domain lapsed)' % SITE
    other = sorted(set(ips) - PAGES_IPS)
    if other:
        return CRIT, '%s points to %s, not GitHub Pages: possible domain hijack' % (SITE, ', '.join(other))
    return OK, '%s -> GitHub Pages (%s)' % (SITE, ', '.join(sorted(ips)))


def ns_verdict(old, new):
    """Name servers rarely change; a change nobody planned can mean the domain account was taken over."""
    if not new:
        return WARN, 'could not read the name servers of %s' % SITE
    if old and sorted(old) != sorted(new):
        return WARN, 'name servers of %s changed from %s to %s: check the domain account' % (
            SITE, ', '.join(sorted(old)), ', '.join(sorted(new)))
    return OK, 'name servers %s' % ', '.join(sorted(new))


def cert_verdict(days_left):
    if days_left is None:
        return CRIT, 'HTTPS certificate of %s did not validate' % SITE
    if days_left < 3:
        return CRIT, 'HTTPS certificate of %s expires in %.1f days' % (SITE, days_left)
    if days_left < 14:
        return WARN, 'HTTPS certificate of %s expires in %.0f days (GitHub Pages renews it; check if it does not)' % (
            SITE, days_left)
    return OK, 'HTTPS certificate valid for %.0f more days' % days_left


def seeds_verdict(results):
    """results: {'host:port': True/False}. One seed down is WARN, all down is CRIT."""
    down = sorted(s for s, up in results.items() if not up)
    if results and len(down) == len(results):
        return CRIT, 'no seed node accepts connections (%s)' % ', '.join(down)
    if down:
        return WARN, 'seed node not reachable: %s' % ', '.join(down)
    return OK, 'seed nodes reachable (%d)' % len(results)


def dig(name, rtype):
    try:
        out = subprocess.run(['dig', '+short', rtype, name], capture_output=True, text=True, timeout=20).stdout
    except (OSError, subprocess.TimeoutExpired):
        return []
    return [l.strip() for l in out.splitlines() if l.strip() and not l.startswith(';')]


def a_records(name):
    recs = [r for r in dig(name, 'A') if r.count('.') == 3 and r.replace('.', '').isdigit()]
    if recs:
        return recs
    try:
        return sorted({ai[4][0] for ai in socket.getaddrinfo(name, 443, socket.AF_INET)})
    except OSError:
        return []


def cert_days_left(host):
    try:
        ctx = ssl.create_default_context()
        with socket.create_connection((host, 443), timeout=15) as sock:
            with ctx.wrap_socket(sock, server_hostname=host) as tls:
                cert = tls.getpeercert()
        return (ssl.cert_time_to_seconds(cert['notAfter']) - time.time()) / 86400
    except (OSError, ssl.SSLError, KeyError, ValueError):
        return None


def page_ok(url):
    try:
        req = urllib.request.Request(url, headers={'User-Agent': UA})
        with urllib.request.urlopen(req, timeout=20) as r:
            body = r.read(200000).decode('utf-8', 'replace')
            return r.status == 200 and 'CAMO' in body, 'HTTP %d' % r.status
    except Exception as e:  # noqa: BLE001 (any failure is the finding)
        return False, str(e)[:120]


def tcp_up(spec):
    host, port = spec.rsplit(':', 1)
    try:
        with socket.create_connection((host, int(port)), timeout=10):
            return True
    except OSError:
        return False


def run(seeds, state):
    checks = []

    def add(level, name, msg):
        checks.append({'level': LEVEL[level], 'check': name, 'message': msg})

    lvl, msg = dns_verdict(a_records(SITE))
    add(lvl, 'dns', msg)
    ns = sorted(n.lower() for n in dig(SITE, 'NS'))
    lvl, msg = ns_verdict(state.get('ns'), ns)
    add(lvl, 'nameservers', msg)
    if ns and lvl == OK:
        state['ns'] = ns
    www = dig('www.' + SITE, 'CNAME')
    if www and www[0].lower() != PAGES_HOST:
        add(WARN, 'www', 'www.%s points to %s, not GitHub Pages' % (SITE, www[0]))
    lvl, msg = cert_verdict(cert_days_left(SITE))
    add(lvl, 'certificate', msg)
    for path in PAGES:
        good, why = page_ok('https://%s%s' % (SITE, path))
        if not good:
            add(CRIT if path == '/' else WARN, 'page', 'https://%s%s does not load properly (%s)' % (SITE, path, why))
    lvl, msg = seeds_verdict({s: tcp_up(s) for s in seeds})
    add(lvl, 'seeds', msg)
    return checks, state


def report(checks, now, feed):
    worst = max((k for k, v in LEVEL.items() for c in checks if c['level'] == v), default=OK)
    return {'feed': feed, 'status': LEVEL[worst], 'updated': int(now),
            'updated_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(now)),
            'problems': [c for c in checks if c['level'] != 'OK'], 'checks': checks}


def save(path, doc):
    tmp = path + '.tmp'
    with open(tmp, 'w') as f:
        json.dump(doc, f, indent=1)
        f.write('\n')
    os.replace(tmp, path)


def main():
    p = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    p.add_argument('--out', required=True, help='report file (JSON)')
    p.add_argument('--state', required=True, help='state file (remembers the name servers)')
    p.add_argument('--seed', action='append', help='seed HOST:PORT to test (repeatable; default: the stagenet seeds)')
    a = p.parse_args()
    try:
        with open(a.state) as f:
            state = json.load(f)
    except (OSError, ValueError):
        state = {}
    checks, state = run(a.seed or SEEDS, state)
    doc = report(checks, time.time(), 'camo-seal-harbor/1')
    save(a.out, doc)
    save(a.state, state)
    print('Seal Harbor: %s' % doc['status'])
    for c in checks:
        print('  %-4s %-12s %s' % (c['level'], c['check'], c['message']))


if __name__ == '__main__':
    main()
