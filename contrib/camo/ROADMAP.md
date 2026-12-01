# CAMO roadmap after launch

Decided Dec 1, 2026 (Anthony: "123456"). None of these changes CAMO's cryptography; FCMP++ is Monero's own upgrade,
taken only after Monero has audited and activated it. Launch itself (Dec 15) gets nothing new: stability first.
Public version: the timeline on camocoin.org (home page, "The mission plan").

| # | What | Why it matters | When | Notes |
| --- | --- | --- | --- | --- |
| 1 | **Ghillie private by default**: Tor for wallet-to-node connections (on by default, can be turned off), and a fresh subaddress for every "receive" | Most real-world leaks are IP addresses and reused addresses, not the chain. Monero's apps leave both to the user | Q1 2027 (with Ghillie for phones; desktop update too) | Tor via Arti or the system Tor; fall back clearly if Tor is blocked, never silently |
| 2 | **FCMP++ fast-follow** | Each spend hidden among every output on the chain instead of 16; with Carrot addresses (see QUANTUM-PLAN.md) | When audited and live on Monero; prepare earlier | Track Monero's FCMP++ branches; stagenet rehearsal of the hard fork before mainnet; Ghillie support ready the same day |
| 3 | **Bug bounty**, paid from the public marketing wallet | Free in cash, more eyes on the code, a trust signal | From launch (terms approved Dec 1) | Terms in SECURITY.md: up to 5,000 / 2,000 / 500 CAMO, 15,000 budget for 2027; private reports to camocoin@proton.me / GitHub private reporting |
| 4 | **More nodes**: one-click pruned node in Ghillie desktop, public node map | More honest nodes make spying and eclipse attacks harder | Q2 2027 | The map shows only public seed/remote nodes that opt in; never user nodes |
| 5 | **Spy-node watch** (part of Seal Watch) | Detects nodes that connect a lot but don't relay, or many peers from one network | Q1 2027 | Report only; ban lists are advice to node operators, never automatic in consensus |
| 6 | **Private checkout for shops**: BTCPay Server plugin (from Monero's), WooCommerce later | Shoppers' payments stay private; merchants get invoices and payment proofs | Q2 2027 | Uses subaddress-per-invoice and the wallet RPC; see COMPLIANCE.md for merchants |

Also planned (earlier decisions): Ghillie for phones, mine-while-idle and remote mining control (Q1 2027); BTC ↔ CAMO
swaps in Ghillie (Q2 2027); one-tap CAMO ↔ USDC via BTC, buy direction first (SWAPS-PLAN.md).
