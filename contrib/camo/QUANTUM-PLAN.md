# CAMO and quantum computers: the plan

Written Nov 30, 2026 (Anthony: "can we front run this and be fully prepared"). Review this plan once a year, and
whenever Monero publishes post-quantum news.

## Short version
- Today, no quantum computer can break CAMO, Monero or Bitcoin. Serious estimates for one that could break 256-bit
  elliptic-curve keys range from about 10 years to never. Nobody can promise a date.
- CAMO uses Monero's audited cryptography unchanged. It is elliptic-curve cryptography, like Bitcoin's, so a large
  enough quantum computer would threaten it too.
- **We do not invent our own post-quantum cryptography.** New, unreviewed cryptography is a far bigger and nearer risk
  than a quantum computer (`CLAUDE.md` hard rule: never change cryptography). We follow Monero's post-quantum path
  and take each step only after Monero has reviewed, audited and activated it.
- We prepare the parts that don't touch cryptography: early warning, a ready playbook, honest wording and clear
  advice for users.

## Update Dec 3, 2026 (level stays WATCH)
- No quantum computer has broken any elliptic-curve key used by Bitcoin, Monero or CAMO.
- Late Nov / early Dec scare: Anthropic research found a weakness in a *lattice-based* post-quantum scheme, i.e. the
  new cryptography meant to replace elliptic curves, not today's wallet keys. It supports our rule: brand-new
  "quantum-resistant" cryptography can fail on its own, so we only adopt what Monero has reviewed, audited and activated.
- An NSA post-quantum advisory was widely misread as a Bitcoin warning (Adam Back: not a new threat).
- Estimates are falling (the trend that matters): Google researchers (Mar 2026) estimated < 500,000 physical qubits
  could break 256-bit elliptic-curve keys in minutes; a Caltech/Oratomic paper, ~26,000 neutral-atom qubits over
  ~10 days. No such machine exists yet.
- Bitcoin has started acting (Fireblocks post-quantum BTC format, Dec 1).
- Monero: FCMP++ with Carrot still in testing/audits (draft activation ~spring 2027). Carrot's symmetric derivations
  help privacy against a quantum attacker; the post-quantum "turnstile" for moving coins to quantum-safe keys is still
  research. Our path above is unchanged.
- Changes made today: the quantum research watch starts now instead of after launch (Seal Scout, monthly), and the
  website FAQ answers "Is CAMO quantum-safe?" honestly.

## What a quantum computer could do to a Monero-style coin
| Threat | What it means | How bad |
|---|---|---|
| Theft | Work out a private key from a public key on the chain, then spend that output. Every CAMO output has a one-time public key on the chain. | Serious, but only once a machine exists. Coins would have to move to safe keys before then. |
| Old privacy | Unmask past transactions afterwards ("harvest now, decrypt later"). The risk is highest for people whose address is publicly known. | Can't be undone for history that's already on the chain. This is why the address scheme matters (below). |
| Hidden inflation | Forge amount commitments and create coins nobody can see, because amounts are hidden. | The worst one for any private coin. Bitcoin doesn't have it, because its amounts are public. |

Bitcoin's main risk is the theft of coins whose public key is exposed. CAMO has the theft risk, the privacy risk and
the hidden-inflation risk. That is the reason to plan early, not a reason to panic.

## Our path (no cryptography changes by us)
1. **Now, at launch (Dec 15):** nothing changes. CAMO launches with Monero v0.18.5.4 cryptography, ring size 16.
2. **FCMP++ and its new address scheme (already on our "later" list):** Monero's next big upgrade replaces ring
   signatures and comes with a new address scheme (Carrot). As we understand Monero's published research, that scheme
   is designed to (a) protect the privacy of people whose address isn't public, even against a quantum attacker, and
   (b) leave a path to move coins to quantum-safe keys later. We take it from Monero once it's audited and live there,
   as a planned hard fork that Anthony decides on, with the usual tests and a stagenet run first.
3. **Post-quantum migration:** when Monero ships a quantum-safe spend or migration scheme, we follow it the same way.
   Before mainnet use we check the details (sizes, fees, wallet support in Ghillie).
4. **Never:** a homemade lattice or hash signature scheme, or a "quantum-resistant" fork of someone else's unaudited
   code.

## Early warning (Seals)
A real quantum break would probably show up somewhere public before it reached CAMO. Watch for these:
- **Bitcoin canary coins:** the early pay-to-public-key coins from 2009–2011 (about 1.7 million BTC, public keys on
  the chain, mostly dormant). Many of them moving at once would be a strong warning sign. A single one moving is
  probably just its owner. **Seal Quantum, LIVE since Dec 3, 2026** (`tools/seal_quantum.py`, daily in the
  `camo-status` Actions, report `quantum.json` on branch `seals`): watches the coinbase coins of 200 blocks from 2009-10;
  one moving = WARN, several moving at once = CRIT (go to ACT below). Seal Command reads it.
- **Research milestones:** a public demonstration of breaking elliptic-curve keys of growing size, or a credible
  announcement of thousands of error-corrected logical qubits. Seal Scout checks monthly (LIVE since Dec 3, 2026).
- **Monero's own warnings:** posts from the Monero Research Lab or a Monero security advisory about post-quantum
  issues. Seal Code already reads Monero's changes weekly.

Levels:
- **WATCH (normal):** yearly review of this plan.
- **PREPARE:** a credible milestone, or a Monero post-quantum release. Plan the upgrade, test it on stagenet, update
  Ghillie, and brief exchanges.
- **ACT:** canary coins moving in bulk, or a public break. Follow the playbook below.


## Quantum-safe infrastructure (things we CAN build ourselves; Dec 3, 2026)
These use only standard, audited, NIST-approved tools and never touch CAMO's consensus cryptography.
1. **Quantum-safe release signature.** Each release's `SHA256SUMS` gets a second signature with **SLH-DSA**
   (NIST FIPS 205, hash-based: secure against quantum computers because it relies only on hash functions), next to the
   GPG signature. Tool: `contrib/camo/tools/pq_release.sh` (keygen / sign / verify / fingerprint; OpenSSL 3.5+, on
   the Mac `OPENSSL=$(brew --prefix openssl@3)/bin/openssl`). The key is made once on Anthony's iMac, passphrase
   protected, backed up on both encrypted USB sticks with the GPG key; the public key and its fingerprint go on
   camocoin.org/verify.html and in the repo. Releases then ship `SHA256SUMS`, `SHA256SUMS.asc` (GPG) and
   `SHA256SUMS.slhdsa`. Seal Vault and Ghillie check it later. First use: the v1.0.0 signing (Dec 5).
2. **Quantum-safe server logins (SSH).** OpenSSH 9.0+ already uses a hybrid post-quantum key exchange
   (sntrup761x25519) by default, and 10.0+ uses ML-KEM (mlkem768x25519). Check from the Mac:
   `ssh -v <seed> exit 2>&1 | grep "kex: algorithm"` (want `sntrup761x25519` or `mlkem768x25519`). Once both seeds
   and the Mac show it, pin it on each seed (keep the current session open while testing a new one):
   `/etc/ssh/sshd_config.d/camo-pq.conf` with
   `KexAlgorithms mlkem768x25519-sha256,sntrup761x25519-sha512@openssh.com,sntrup761x25519-sha512`, then
   `sudo sshd -t && sudo systemctl reload ssh`. This protects server access against "record now, decrypt later".
3. **Quantum canary:** Seal Quantum (above).
4. **Wallet habits:** Ghillie gives a fresh subaddress for each payment request by default, so the main address is
   never published (a published address is what a future quantum attacker could study first).
5. **Quantum HOLD drill** (below), on stagenet, before launch and once a year.

## Quantum HOLD drill (stagenet; rehearses the ACT playbook)
Takes ~30 min, Anthony + Claude, no real users affected.
1. Pretend Seal Quantum went CRIT (Claude shows a sample CRIT report; nothing real is changed).
2. Raise HOLD on one stagenet seed with the drill file (as in the Nov 24 HOLD drill); check
   camocoin.org/status.html shows HOLD and the camo-swap maker pauses.
3. Draft (don't post) the three warnings: website banner, X, BitcoinTalk/Telegram: "Possible quantum attack on
   elliptic-curve keys reported. CAMO network on HOLD. Don't move large amounts; never type your seed into any site
   or 'migration service'; wait for the official upgrade."
4. Draft the exchange/pool notice (pause deposits and withdrawals).
5. Walk through "ship the prepared upgrade": where the FCMP++ lab and Monero's migration release would come in.
6. Clear HOLD (`sudo touch /run/camo-status/clear-hold`), check OK returns. Log the drill in PROJECT-LOG.md.

## Playbook if a quantum break looks real (ACT)
Same order as the panic page in `MAINNET-LAUNCH.md`. Anthony decides each step.
1. **Warn:** post on the website banner, X and BitcoinTalk; set the status feed to HOLD (Seal Watch drill file or a
   manual HOLD); pause the swap maker (it pauses on HOLD by itself).
2. **Tell exchanges and pools** to pause deposits and withdrawals until the upgrade.
3. **Ship the prepared upgrade:** by then this should be Monero's migration scheme, already tested on stagenet. Any
   consensus change, such as limiting spends from old-style outputs after a migration window, is a hard fork. It needs
   the community, exchanges and miners on board, and a clear date.
4. **Advise users:** update Ghillie and move coins with the migration tool. Never type your seed into any website or
   "migration service".

## Advice for users (website FAQ, when asked)
- CAMO is **not** "quantum-resistant" today, and neither is Bitcoin or Monero. Never say otherwise in marketing.
- What we say: "CAMO follows Monero's audited cryptography and its post-quantum migration path, and has a published
  plan."
- For large long-term savings: don't publish the address you keep them at; use a separate subaddress for public
  donations or payments.

## Wording rules
- Never: "quantum-proof", "quantum-safe", "quantum-resistant".
- OK: "on Monero's post-quantum migration path", "we have a published quantum plan".
