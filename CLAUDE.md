# CAMO — project guide for Claude Code

CAMO is a privacy coin: a rebranded fork of **Monero v0.18.5.4** (C++), owned by Gh0st (GitHub thedifference7717-sys).
Mainnet **Dec 15, 2026 18:00 UTC** (mining opens 18:00 for everyone from v1.0.1: launch-day 2-minute future limit). Public stagenet since Nov 11.
**Full history, decisions, server details and test results: `contrib/camo/PROJECT-LOG.md`** (read the part you need).
Runbooks: `contrib/camo/MAINNET-LAUNCH.md`, `STAGENET-LAUNCH.md`; security: `SECURITY.md`; swaps: `contrib/camo/SWAPS-PLAN.md`; quantum: `contrib/camo/QUANTUM-PLAN.md`; compliance: `contrib/camo/COMPLIANCE.md`;
roadmap after launch: `contrib/camo/ROADMAP.md`.

## Working with Gh0st
- ONE small step per message, then wait. End each step with one short expected reply ("Reply **k** when …").
  NO AskUserQuestion boxes. Every command/URL/text he must type goes in its own code block.
- Cloud sessions can't SSH to his servers or reach non-443 ports: he runs commands on his Mac and sends screenshots.
  His Mac: Intel iMac, 8 GB RAM, **python3 = 3.7.7**, Terminal windows: top-left = stagenet miner (don't paste there).
- Merge our own PRs routinely; ask before anything that costs money, can't be undone, or posts publicly as him.
- Keep it free (no paid servers). **The founder's public name is "Gh0st"** (zero, not o; chosen Dec 5 to stay
  anonymous): never write his real name, personal email or location in any public repo, post or file. Commit and tag
  as `Gh0st <camocoin@proton.me>` in every repo. The ntfy topic stays out of repos.
- Never ask for seed words or private keys (public addresses only).
- Long sessions cost more: at a natural break (or when context gets large) write a handoff note to camo-seals
  `ops/HANDOFF.md`, start a fresh session with it, give Gh0st the link, and stop working in the old one.

## Hard rules
- **Never change cryptography.** Changes are parameters only. Crypto/consensus change → stop and explain the risk.
- Keep Monero/CryptoNote copyright headers and `LICENSE` (BSD-3). Cherry-picks: `-x`, original authors kept.
- Merge upstream security fixes (`bash contrib/camo/tools/check_upstream.sh`; base v0.18.5.4, plus the v0.18.5.5 fixes since Dec 4).
- Never commit a test allocation header or test checkpoints.
- One editor at a time: before changing code run `git status` / `git log -3`; unknown uncommitted changes → ask.

## What differs from Monero
Names/binaries (`camod`, `camo-wallet-cli`, …), address prefixes (mainnet starts with `C`, stagenet `Q`, testnet `K/L`),
ports 19740/1/2 (testnet 297xx, stagenet 397xx), network IDs, genesis, hard forks (v1 genesis, v16 from block 1),
no Monero checkpoints/seeds/DNS/update checks, `camo:` URIs, version 1.0.0 "CAMO Genesis", **60 s blocks** (same emission
per minute), **fair-launch rule** (mainnet blocks dated before 1797357600 invalid), and the **block-1 allocation**:
block 1's coinbase is fixed by consensus (`src/cryptonote_core/camo_allocation.h`): 489,600 founder, 54,400 marketing,
96,000 provably burned. Restore founder/marketing wallets from height 0. Ring size 16 (decided). FCMP++ later.

## Build and test
```
mkdir -p build/release && cd build/release
cmake -DARCH=x86-64 -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTS=OFF -DUSE_DEVICE_TREZOR=OFF ../..
make -j$(nproc) daemon simplewallet wallet_rpc_server
```
Always `-DARCH=x86-64` (or armv8-a) for shared builds. Tests: unit tests (7 known failures: 6 DNS + portability_wallet;
`select_outputs.gamma` flaky ~1%; CI `core_tests` fail by design: Monero's generated chains break CAMO's fixed block-1 allocation), `contrib/camo/regtest-demo.sh`, `tools/attack_block1.py`, `allocation-spend-test.sh`,
`stagenet-rehearsal.sh`, `tools/test_camo_health.sh` (incl. offline rule tests), `tools/test_double_spend.sh`, `tools/test_proofs.sh` (payment/reserve proofs, view key), `tools/test_rig_agent.py` (RIG_PYTHON=python3.8 too).
Never pass `--allow-mismatched-daemon-version` in tests. Details: PROJECT-LOG.md "Test".

## Repos and services (details in PROJECT-LOG.md)
- `camo` (public, this repo), website `camo-website` → camocoin.org (edit `website/` here, copy there).
- Ghillie desktop `ghillie` (public, monero-gui fork, v0.9.0). Ghillie mobile `ghillie-mobile` (public, Flutter; real
  engine on iPhone; run on his iPhone with `cd ~/ghillie-mobile && git pull && ~/flutter/bin/flutter run --release -d iPhone`).
- Private: `camo-explorer`, `camo-pool`, `camo-swap` (GPL-3.0 eigenwallet fork; BTC↔CAMO swaps work on regtest and stagenet).
- Stagenet seeds: Google 34.171.218.2, AWS 3.134.132.214 (phone RPC 39749, ntfy alarm). Both go mainnet Dec 14.
- Release key fingerprint `5F1A 8350 C748 BC43 AD19 2472 AF13 7B28 E11A 0857` (backups on 2 encrypted USB sticks).
  Quantum-safe release key (SLH-DSA-SHA2-256s, Dec 4): `573180D3 C3BA4835 0115AE79 5A3C1603 D4975B46 AC4772F5 F60C359B 9CE072FF`, public key `contrib/camo/camo-release-pq.pub`,
  secret key ~/camo-pq on the iMac + both USB sticks; sign with `contrib/camo/tools/pq_release.sh`.

## Open items (Nov 24)
- Swaps: eigenwallet 5.0.5 + electrum-client hang patch merged Nov 27 (55/55 docker tests; 2nd stagenet swap PASSED Nov 27 with fixed price + Seal gate). 42/42 docker tests + first stagenet swap PASSED Nov 18 (camo-taker, iMac build); fixed CAMO price option added
  Nov 21 (camo-swap PR #6, try it live on stagenet); before a real maker: outside review, lawyer.
- BitcoinTalk [ANN] POSTED Dec 1: https://bitcointalk.org/index.php?topic=5601453.0; Telegram channel t.me/CAMO_Coin + linked group "CAMO Community" (Dec 2: anonymous admin, pinned safety msg, Rose captcha, links off) (reply to questions there; marketing
  posts await Gh0st's approval, campaign doc in PROJECT-LOG.md).
- **v1.0.0 RELEASED Dec 4** (GitHub release, 9 archives + SHA256SUMS.asc/.slhdsa; iMac gitian = GitHub on all files inside the
  archives; GitHub names archives `efebe06ad` because actions/checkout makes the tag lightweight). **Ghillie v0.9.0 released Dec 5**
  (ghillie tag push -> CI draft release -> sign SHA256SUMS on the iMac -> publish). Download links live on camocoin.org.
  Explorer: prebuilt + deploy ready (PR #94), needs AWS console (ports 80/443) or another host.
- AWS seed account: console login lost (root sign-in with the inbox that got the AWS welcome mail says "does not
  exist"); recovery form SENT Nov 24, awaiting reply. Fallback if still locked Dec 12:
  MAINNET-LAUNCH.md D5 (`--public-rpc-port 39749`, explorer over Tor first).
- Seals watch team (MAINNET-LAUNCH.md, panic page there too): GitHub protection DONE Nov 19 (4 public repos);
  Seal Watch on both stagenet seeds (phone alarm) with double-spend + block-burst checks and the public status feed
  (OK/CAUTION/HOLD -> repo `camo-status`, camocoin.org/status.html; deploy keys seal-watch-seed1/2); HOLD drill passed
  Nov 24; re-install with `--mainnet --status seedN` Dec 14 and drill again. camo-swap maker pauses on HOLD
  (`seal_watch_urls`). Exchange guide: contrib/camo/EXCHANGE-GUIDE.md. Seal Code and Seal Scout weekly; daily Dec 10-22.
  Nov 30: roster of 11 Seals locked (SEALS.md); Ledger + Harbor + Vault built (Harbor/Vault live via camo-status
  Actions, branch `seals`); Seal Command LIVE (daily brief, private repo `camo-seals` attached to the
  Command/Code/Scout scheduled tasks; full roster/prompts now private in camo-seals ops/, Dec 2). Compliance pack: contrib/camo/COMPLIANCE.md.
