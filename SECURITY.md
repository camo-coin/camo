# CAMO security

No coin or wallet is "hack-proof", and anyone who promises that is selling something. CAMO's goal is narrower and
achievable: be as hard to attack as the best privacy coins, and close the gaps that usually sink new ones.

## Reporting a vulnerability

Do not open a public issue. Email **camocoin@proton.me** with steps to reproduce. You will get a reply within 72 hours.
Fixes ship as a point release; the reporter is credited unless they ask not to be. You can also use GitHub's private
vulnerability reporting on camo-coin/camo.

## Bug bounty (from launch, Dec 15, 2026)

Paid in CAMO from the public marketing wallet (its published view key shows the coins it receives; its balance is
proven with a published reserve proof, since a view key alone cannot show spending). Budget for
2027: **15,000 CAMO** in total; when it is used up, the program pauses until the next year. Amounts below apply
to reports received from Dec 20, 2026.

| Level | Examples | Reward |
| --- | --- | --- |
| Critical (very urgent) | creating coins out of nothing (inflation), stealing or freezing others' funds, breaking transaction privacy, getting around the block-1 allocation rule, a remote code execution in `camod` or the wallets | **300 CAMO** |
| High | crashing or splitting nodes across the network, a wallet leaking keys or seed words, forging a signed release | **150 CAMO** |
| Medium | security holes in Ghillie, camocoin.org, the release or signing process, the Seals' status feed | **75 CAMO** |
| Low | minor issues, hardening suggestions | thanks and a place in the hall of fame below |

Rules:
- Report privately first (above) and give us time to fix it; we agree a disclosure date with you, normally within
  90 days.
- Test only on the stagenet or your own regtest. Never attack the mainnet, other people's coins or nodes, or anyone's
  privacy.
- The first reporter of a bug is paid, after the fix has shipped. The amount depends on impact and report quality;
  duplicates and already-known issues are not paid.
- Several findings in the same component, in one report or a batch sent together, are paid as one reward at the
  highest level among them.
- CAMO runs Monero's code. A bug that also affects Monero is reported to Monero's security process as well (we help);
  the CAMO reward still applies to CAMO's impact.
- No rewards for social engineering, spam, denial of service by flooding, or issues in third-party services.
- Rewards are paid to a CAMO address you give us. You are responsible for any taxes where you live. The project may
  stop or change the program; reports already accepted are honored.

Hall of fame:
- **Netzfehler** (Dec 5, 2026): reported the launch-window pre-mining issue privately; fixed in v1.0.1. Thanked with 500 CAMO after launch (the report came before the bounty started).
- **Harsha Sai Reddy** ([harsha-sai-q](https://github.com/harsha-sai-q)) (Dec 8, 2026): private review of the repository before launch; found outdated public docs (CAMO.md, README), operational details in a public file, leftover Monero Tor/I2P seeds and deployment hardening items. Thanked with 200 CAMO after launch (the report came before the bounty started).
- **Pixel** (Dec 15, 2026): three private reports, all fixed within a day. (1) Ghillie Mobile marked remote nodes as
  trusted, which would let a node choose the decoys of a send; it now never trusts a remote node (pre-release app, no
  released version affected). (2) The checkpoint generator wrote node replies into the source without checking them;
  it now validates every hash and difficulty, refuses plain http to other machines and needs two nodes on mainnet.
  (3) The Seals status feed: one seed's key could write the whole status repository, and a report dated in the future
  stayed "fresh" forever; each seed now writes only its own feed repository, and readers ignore future-dated reports.
  Reward to follow (bounty program).
- **Pixel** (Dec 2026, later reports): the wallet trusted a remote node's fork information (a malicious node could
  lower the ring size), and its height estimate was anchored before launch; independent confirmation of the
  height-202612 finding. Fixed in v1.0.2.
- **Takumi** (Dec 2026): InProofs for transactions the wallet sent disclosed the change output and amount; the wallet
  accepted unbounded fee estimates from the daemon. Fixed in v1.0.2. Rewarded 750 CAMO.
- **Ibnu76** (Dec 2026): the download verification steps checked hashes outside the signed part of SHA256SUMS.asc
  (fixed Dec 17). Rewarded 200 CAMO.
- **Limene** (Dec 14, 2026): Monero's hardcoded proof-of-work value for block 202612 would have made that CAMO block
  free (or impossible) to mine. Fixed in v1.0.2, long before that height. Rewarded 500 CAMO.
- **Rekt** (Dec 2026): the checkpoint tool counted one machine twice; block 1 skipped the block-size limit; the Seals
  feed reported OK while blind, and one malformed seed report could hide the other's HOLD. Fixed in v1.0.2. Rewarded
  500 CAMO.
- **Radzshinwoo** (Dec 2026): the Seals double-spend watch missed fork blocks after a long release; dead competing
  branches kept the feed in HOLD; the verify page's quantum-safe check was not tied to the file. Fixed. Rewarded
  900 CAMO.
- **Susanto** (Dec 2026): Ghillie Mobile "Send max" could send more than reviewed, the restore screen lacked capture
  protection and auto-lock left recovery words open (all before its release); Ghillie desktop shared Monero GUI's link
  socket and kept Monero's update-verification keys. Rewarded 900 CAMO.
- **Sikontol** (Dec 2026): the checkpoint tool accepted a user@ part in node addresses, which could slip past its
  local-machine check. Fixed in v1.0.2. Rewarded (with later reports) 400 CAMO.

## Where the risk actually is

| Layer | Risk | Status / defense |
|---|---|---|
| Cryptography (ring signatures, stealth addresses, RingCT, Bulletproofs+) | A flaw lets someone trace payments or print coins | Monero's audited code, **unchanged**. Rule: CAMO never edits cryptography (CLAUDE.md). |
| CAMO's own consensus code (block-1 allocation) | Someone redirects or inflates the allocation | Hash-pinned to the published transaction. Adversarial test `contrib/camo/tools/attack_block1.py`: forged blocks (miner keeps reward, founder output redirected, tx key swapped) are all rejected; the honest block is accepted. Re-run before every release. |
| Upstream Monero bugs | A Monero bug is also a CAMO bug | Track `upstream/release-v0.18`; merge security fixes within days. Checked Nov 3, 2026: no new commits since the fork base. |
| 51% attack in the first months | Recent payments reversed with rented RandomX hashrate | Checkpoints compiled into each point release, exchanges and merchants wait 60+ confirmations (~1 hour), monitor hashrate and reorg depth, grow miners before any listing. |
| Seed nodes | Servers taken over or knocked offline | `contrib/camo/deploy-seed-node.sh`: default-deny firewall, RPC on localhost only, SSH key-only, fail2ban, automatic security updates, sandboxed unprivileged service. 3 nodes on different providers/regions. |
| Fake downloads | Users install malware posing as CAMO | Reproducible builds (`contrib/gitian`), GPG-signed SHA256 hashes, downloads only from the official site and GitHub releases. |
| Founder and marketing keys | Theft of the allocation | See below. |
| Users' own devices | Malware, phishing, seed words photographed | Ghillie rules below, plus user education on the website. |

## Founder and marketing wallets

- Seed words exist **only on paper**, in two separate secure places. Never typed into a phone, cloud note, email or chat.
- The founder wallet stays cold: day-to-day spending goes through a separate small "hot" wallet topped up as needed.
- Marketing wallet: publish its view key (shows incoming coins) and a reserve proof (proves the current balance, so
  spending is visible as the balance goes down). Move to multisig (e.g. 2-of-3 between Gh0st
  and trusted holders) before it pays for anything significant; Monero multisig is supported in the wallet CLI.
- Public addresses and view keys can be shared; spend keys and seed words never are. Claude never needs them.

## Ghillie wallet security requirements (v1.1)

1. **Non-custodial.** Keys are generated and kept on the user's device. No server can move funds. No account, no email.
2. **Encrypted at rest** with the device keychain / secure enclave, unlocked by PIN or biometrics.
3. **No send fees, no telemetry, no analytics SDKs.** Nothing that phones home with user data.
4. **Remote mining control can never spend.** The phone↔computer link only starts/stops mining and reads stats; it uses
   an end-to-end encrypted pairing (QR code on the computer), and the miner never has access to wallet keys.
5. **Address-poisoning and clipboard defenses:** show addresses in full with a checksum chunk, warn on look-alike
   addresses, never auto-paste.
6. **Open source and reproducible**, built by CI from tagged commits, signed releases, published hashes.
7. **Independent security audit before v1.1 ships**, and again before swaps (v1.2) handle other people's BTC.
8. **Swaps stay peer-to-peer** (atomic swaps): Ghillie never holds anyone's coins.

## Before every release (checklist)

- [ ] `contrib/camo/regtest-demo.sh` passes (private transfer, ring 16, hidden amounts)
- [ ] `contrib/camo/tools/attack_block1.py` passes on a fresh regtest node
- [ ] `git log upstream/release-v0.18` checked; any security fixes merged
- [ ] Reproducible build matches across two machines; hashes signed and published
- [ ] Checkpoints updated (after launch)

## Fair launch
On mainnet, every block after genesis must be dated at or after Dec 15 2026 18:00 UTC (`CAMO_LAUNCH_TIMESTAMP`).
From v1.0.1, until 2 hours after the launch time (by the node's own clock), nodes refuse blocks dated more than
2 minutes ahead of their clock (`CAMO_LAUNCH_FUTURE_TIME_LIMIT`; the normal limit is 2 hours). With the old 2-hour limit,
blocks dated 18:00-20:00 could be mined days ahead and released at 18:00 (on our difficulty formula, about a thousand
blocks for very little work), and only miners with clocks set ahead could start at 16:00 (reported privately by
Netzfehler, Dec 5, 2026). Now a pre-mined chain must be dated within 2 minutes of its release, which keeps it to a few
dozen blocks and makes its difficulty climb fast. Mining opens at 18:00 UTC for everyone.
