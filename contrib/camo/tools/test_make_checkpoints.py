#!/usr/bin/env python3
# Copyright (c) 2026, The CAMO Project
# BSD-3-Clause, see LICENSE.
"""Offline tests for make_checkpoints.py: fake nodes, a copy of checkpoints.cpp, no network.
  python3 contrib/camo/tools/test_make_checkpoints.py"""
import os
import shutil
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_checkpoints as mc  # noqa: E402

GOOD = 'ab' * 32


class FakeNode:
    hash_at = {}  # height -> hash override (to simulate a bad node)

    def __init__(self, spec, port, timeout):
        self.name = spec.split('=')[0]

    def info(self):
        return {'nettype': mc.NETS['mainnet'][2], 'synchronized': True, 'height': 3000}

    def rpc(self, method, height):
        hsh = mc.NETS['mainnet'][1] if height == 0 else FakeNode.hash_at.get(height, GOOD)
        return {'block_header': {'hash': hsh, 'wide_cumulative_difficulty': '0x%x' % (height * 1000 + 1)}}


class Test(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.cpp = os.path.join(self.dir, 'checkpoints.cpp')
        shutil.copy(mc.CPP, self.cpp)
        FakeNode.hash_at = {}

    def tearDown(self):
        shutil.rmtree(self.dir)

    def run_main(self, *argv):
        with mock.patch.object(mc, 'Node', FakeNode), mock.patch.object(sys, 'argv', ['x', '--file', self.cpp] + list(argv)):
            mc.main()

    def test_good_run(self):
        self.run_main('--write', 'a=ssh://root@10.0.0.1', 'b=ssh://root@10.0.0.2')
        self.assertIn('ADD_CHECKPOINT2(1, "%s", "0x3e9");' % GOOD, open(self.cpp).read())

    def test_bad_hash_is_refused(self):
        before = open(self.cpp).read()
        FakeNode.hash_at = {1: GOOD[:-4] + '"); system("x'}
        with self.assertRaises(ValueError):
            self.run_main('--write', 'a=ssh://root@10.0.0.1', 'b=ssh://root@10.0.0.2')
        self.assertEqual(before, open(self.cpp).read())

    def test_one_node_refused_on_mainnet(self):
        with self.assertRaises(SystemExit):
            self.run_main('a=ssh://root@10.0.0.1')

    def test_same_node_twice_refused(self):
        with self.assertRaises(SystemExit):
            self.run_main('a=ssh://root@10.0.0.1', 'b=ssh://root@10.0.0.1')

    def test_local_aliases_are_one_machine(self):  # REKT CHILD report 10
        with self.assertRaises(SystemExit):
            self.run_main('a=http://127.0.0.1:19741', 'b=http://localhost:19741')

    def test_port_does_not_make_another_machine(self):
        with self.assertRaises(SystemExit):
            self.run_main('a=ssh://root@10.0.0.1', 'b=ssh://root@10.0.0.1:19741')

    def test_duplicate_name_refused(self):
        with self.assertRaises(SystemExit):
            self.run_main('a=ssh://root@10.0.0.1', 'a=ssh://root@10.0.0.2')

    def test_unnamed_same_host_refused(self):
        with self.assertRaises(SystemExit):
            self.run_main('ssh://root@10.0.0.1', 'ssh://admin@10.0.0.1')

    def test_plain_http_remote_refused(self):
        with self.assertRaises(SystemExit):
            self.run_main('a=http://34.171.218.2:19741', 'b=ssh://root@10.0.0.2')

    def test_http_userinfo_refused(self):  # reported by tuyul7224 (Dec 19) and riki13371337 (Dec 20)
        for spec in ('a=http://127.0.0.1:19741@203.0.113.9', 'a=http://localhost@203.0.113.9:19741',
                     'a=https://127.0.0.1@203.0.113.9', 'a=ssh://root@127.0.0.1@203.0.113.9'):
            with self.assertRaises(SystemExit):
                self.run_main(spec, 'b=ssh://root@10.0.0.2')

    def test_local_http_allowed(self):
        self.run_main('a=http://127.0.0.1:19741', 'b=ssh://root@10.0.0.2')

    def test_bad_difficulty_refused(self):
        with self.assertRaises(ValueError):
            mc.header(type('N', (), {'name': 'n', 'rpc': lambda self, m, height: {'block_header': {
                'hash': GOOD, 'wide_cumulative_difficulty': '0x1"); x("'}}})(), 5)


if __name__ == '__main__':
    unittest.main()
