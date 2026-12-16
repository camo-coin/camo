# CAMO genesis allocation (public record)

Block 1 (the first mined block) pays 640,000 CAMO in three fixed outputs, enforced by consensus (src/cryptonote_core/camo_allocation.h). The genesis block (block 0) is a 17.59 CAMO placeholder sent to an unspendable key.
Coinbase amounts are public on chain; anyone can check them.

| Output | Amount | Address (CAMO mainnet) |
|---|---|---|
| 0 Founder | 489,600 CAMO | `CdffG2fKbjRKAPaePe7DJU5eja5CvpLtqByQtzegwKawKYifqATBXkFAivzmGyM4meVzGRkF7d6UpRorehPmMqrXHkgGx9D` |
| 1 Marketing | 54,400 CAMO | `Cfbe7EfJzZW4H6Li6bvsmfTvjdQE5gsGvTf1PhS9MvnnEHpQUwgxVvFJd79u6KsgibPht4u2PRyj2fU7awZCoaPc6FaAtK4` |
| 2 Burn (15%) | 96,000 CAMO | `Cdqd3jC3ocP6H1BX4G2Uis8qVYj6ddShVfqGaxkvCE64YEgGgZTt5RjLZ4toVBJ3pae1HJR1AcWQxBmSRi55ePTv4dxHzs8` |

Founder + marketing = 544,000 CAMO = 3.0% of the 18.13M main emission.

- Burn address view key (public): `4846a9442b62be63ac514878acb76bc3ede0468f7f3d3b0710d191fcedf57f09`
  Reproduce: `python3 contrib/camo/tools/make_burn_address.py`
- Founder view key (public, published Dec 16, 2026): `e6d64f231ba98551996c0878ff87428dc0a4df19cfe26c1a12c3e062e89ed207`
- Marketing view key (public, published Dec 16, 2026): `8e306b6df3c2ed946949cf63339e3b33aaf3a90d8aa9cda662c042acda917c01`
  Each was checked to derive the public view key inside its address. A view key shows coins coming **in** only; it
  cannot spend and cannot show what was spent. Spending is shown with a reserve proof when needed (see SECURITY.md).
  Watch a wallet yourself (restore height 0):
  `camo-wallet-cli --generate-from-view-key founder-watch` then paste the address and the view key.
- If an official mining pool runs later (none at launch), its 1% fee is paid to the marketing address.
- Regenerate the allocation: `contrib/camo/tools/make_allocation.py` (the one-time tx key is random, so the
  hex differs on each run; what is fixed is the three amounts and the three recipients).
