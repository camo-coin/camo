# The Seals: CAMO's watch team

The Seals are CAMO's watch team: a set of automated monitors plus regular security reviews. Every Seal watches and
reports only: no Seal changes servers, code, the website or public posts, contacts anyone, or tries to identify users.
The founder decides everything. The Seals cannot control, pause or reverse the chain; nobody can.

What they watch, in general terms:
- **The chain**: double-spend attempts, chain splits, deep reorganizations, stalls, bursts of hidden blocks, sudden
  hashrate swings, and the coin supply against the emission curve.
- **The infrastructure**: the website, its domain and certificate, the seed nodes, and the signed release files.
- **The code**: Monero's security fixes, dependencies, and outside changes to the repositories.
- **Impersonation**: fake sites, apps, accounts and tokens using the CAMO name.

What is public: the network status feed (OK / CAUTION / HOLD) in the `camo-status` repository and on
camocoin.org/status.html, so exchanges, pools and swap services can pause deposits automatically during a possible
attack (see `EXCHANGE-GUIDE.md`). The monitor code used on the seed nodes is open source in `contrib/camo/tools/`.

What is private, by design: the team's internal reports, schedules, instructions and alert thresholds beyond the code,
and how the Seals are themselves checked. Reports can describe weaknesses before they are fixed. (Moved out of this
public file on Dec 2, 2026.)

Found a security problem? See `SECURITY.md`.
