# CAMO compliance pack: privacy by default, proof by choice

For exchanges, payment services, auditors and anyone asking "can a privacy coin be used lawfully?". Written
Nov 30, 2026. **This is not legal advice.** Laws differ by country and change often; the dated notes below are a
starting point for your own lawyer, not a conclusion.

Short version: CAMO hides payments from the public, not from the people a user chooses to show. Every CAMO wallet can
produce cryptographic proofs of a payment, a balance or a full history, on request, to an exchange, an auditor or a
court. Exchanges keep doing what anti-money-laundering rules ask of them, identifying their customers and keeping
records, at the account level instead of by tracing coins on a public chain.

## What CAMO is, and is not

- Open-source software (BSD-3), a fork of Monero v0.18.5.4 with new parameters and **no new cryptography**. Everything
  below works exactly as it does in Monero, with CAMO's binaries (`camo-wallet-cli`, `camo-wallet-rpc`).
- **Fair launch**: no presale, no ICO, no airdrop, no token on any other chain. Coins come from mining. One disclosed
  allocation is fixed in block 1 by consensus: 489,600 CAMO (founder) and 54,400 (marketing), 3% of the main emission,
  plus 96,000 provably burned (`contrib/camo/ALLOCATION.md`; anyone can audit the burn with its public view key).
- The project **does not hold anyone's coins**, run an exchange, sell coins, or run a mixing service. The Seals (the
  project's watch team) watch the network, the software and the website; they never collect personal data and never
  try to identify users.
- The project will **never** add a backdoor, a master key, or a "transparent mode". A backdoor is a key someone will
  steal. A transparent mode makes every private user stand out and did not keep other coins listed. Both would also
  change the cryptography, which this project does not do.

## The selective-disclosure toolkit (every wallet has it)

A user can prove exactly what is needed, to whom they choose, without giving away spending power. Commands are for
`camo-wallet-cli`; the wallet RPC has the same calls (`get_tx_proof`, `check_tx_proof`, `get_reserve_proof`, ...).

| Need | Who makes it (`camo-wallet-cli`) | Who checks it | Shows |
| --- | --- | --- | --- |
| "I paid you" | sender: `get_tx_proof <txid> <recipient address> [message]` | recipient, exchange, auditor: `check_tx_proof <txid> <address> camo_tx_proof [message]` | that this transaction paid that address this amount |
| "I received this" | recipient: `get_tx_proof <txid> <own address> [message]` | anyone: `check_tx_proof` as above | the amount that reached that address |
| "This transaction is mine" | sender: `get_spend_proof <txid> [message]` | anyone: `check_spend_proof <txid> camo_spend_proof [message]` | that the signer spent the inputs |
| "I hold at least X" (proof of funds) | holder: `get_reserve_proof <amount> [message]` (or `all`) | anyone: `check_reserve_proof <address> camo_reserve_proof [message]` | that at least that much is unspent and owned |
| "I sent this", with the transaction key | sender: `get_tx_key <txid>` | recipient: `check_tx_key <txid> <tx key> <address>` | the amount sent to that address |
| Full read-only audit (accountant, auditor, court order) | holder: `viewkey` and the primary address; for spends also `export_key_images <file>` | auditor: `camo-wallet-cli --generate-from-view-key <wallet>`, then `import_key_images <file>` | all incoming payments; with the key images, also what was spent and the true balance |

The `get_*_proof` commands write the signature to a small file in the folder you started the wallet from (`camo_tx_proof`,
`camo_spend_proof`, `camo_reserve_proof`; wallets older than v1.0.0 named them `monero_*`). Send that file; the checker
passes its path. The wallet RPC returns the signature as text instead (`get_tx_proof` / `check_tx_proof` and the
others).

None of these can move coins. A view key never allows spending: a view-only wallet can at most prepare an unsigned
transaction that only the owner's own wallet could sign (tested: `contrib/camo/tools/test_proofs.sh`). Messages bound into a proof (e.g. an exchange ticket
number) stop it being reused elsewhere.

## For exchanges and payment services

1. **Know your customer at the account**, as for any asset: identity, risk rating, limits.
2. **One subaddress per customer** (`create_address`). Every deposit to it is attributed to that customer; the
   exchange sees the amount and time of each deposit in its own wallet. This is the record the rules ask for.
3. **Source of funds on request.** For large or unusual deposits, ask the customer for a payment proof (`get_tx_proof`
   with your ticket number as the message), a reserve proof, or a read-only view key of the sending wallet. Refuse the
   deposit (return it, under your policy) if they won't provide it.
4. **Withdrawals**: record the destination address, amount, time and customer, as for any asset. For transfers to
   another exchange, the **Travel Rule** data (originator and beneficiary) goes between the two companies off-chain,
   through the usual Travel Rule networks; it does not depend on the chain being transparent.
5. **What you cannot do**, and what replaces it: chain-analytics scoring of where coins came from does not work on CAMO
   or Monero. Customer-level controls replace it: KYC, limits, proofs on request, behaviour monitoring, and refusing
   customers who won't prove source of funds.
6. **Network safety**: follow `EXCHANGE-GUIDE.md` (confirmations, own node, and the Seals' HOLD feed that pauses
   deposits automatically during a possible double-spend or chain split).

## For merchants

Give each invoice its own subaddress (or a `camo:` payment URI). In a dispute, the customer's `get_tx_proof` settles
it. Keep a read-only view-key wallet for your accountant.

## Without exchanges at all

Listings can change with the law. CAMO does not depend on them:
- **BTC → CAMO atomic swaps** (camo-swap) work on regtest and stagenet today: peer to peer, no custody, no account.
  Public use waits for an outside security review and a lawyer's review.
- **CAMO → BTC → USDC in one tap** (planned for the Ghillie wallet, see `SWAPS-PLAN.md`): an atomic swap to bitcoin,
  then a non-custodial swap from bitcoin to a stablecoin. Neither step holds anyone's funds.
- People trading face to face or on peer-to-peer markets, as with any cash.

## Where the rules stand (as we understand them, Nov 2026: check with a lawyer)

- **Japan, South Korea, Dubai (VARA)**: licensed exchanges are not allowed to list privacy coins.
- **European Union**: the new anti-money-laundering regulation is set to bar crypto-asset service providers from
  holding "anonymity-enhancing" coins from July 2027. Personal use is not banned.
- **United States**: no federal ban on privacy coins. Exchanges follow the Bank Secrecy Act (FinCEN) and state money
  transmitter rules, so listing decisions are their own risk calls.
- Several large exchanges have delisted Monero in some or all regions; others, especially smaller and regional
  exchanges, still list it. Peer-to-peer markets and atomic swaps keep working everywhere.
- Rules for **using** CAMO are generally the same as for cash: legal in most places, with the usual tax and
  sanctions duties. Users follow the laws where they live.

## How we talk about CAMO

- Say: financial privacy, private by default, proof by choice, lawful use, fair launch.
- Never say: untraceable, anonymous from authorities, evade, launder, "can't be seized", or anything that sounds like
  a way around the law or an investment promise.

## Questions for the project's lawyer

1. The disclosed block-1 allocation (founder and marketing): any securities or tax questions in the founder's country?
2. Running a public swap maker (`asb`) that trades BTC for CAMO: is it a money transmitter / crypto-asset service in
   the maker's country? What does it need (registration, KYC thresholds, sanctions screening)?
3. A wrapped CAMO token (CAMO held in reserve, a 1:1 token on another chain; idea of Nov 30): who would have to be
   licensed, and is it better done only by a licensed partner? (Our view: not now; custody is a hack and legal target.)
4. Website and app wording: disclaimers, geography (sanctioned countries), and the Seals' public status feed.
5. Anything the project should publish to make listings easier (this pack, audits, a contact for law enforcement
   requests: camocoin@proton.me, noting the project holds no user data).
