# CAMO

CAMO is a privacy cryptocurrency forked from Monero v0.18. Every transaction hides the sender (CLSAG ring signatures, ring size 16), the receiver (stealth addresses, view tags) and the amount (RingCT with Bulletproofs+). CAMO does not change any of Monero's cryptography.

Website: https://camocoin.org · Releases: https://github.com/thedifference7717-sys/camo/releases · Security: [SECURITY.md](SECURITY.md)

| | |
|---|---|
| Ticker | CAMO |
| Mainnet launch | Dec 15, 2026, 18:00 UTC (fair launch: blocks dated earlier are invalid) |
| Block time | 1 minute (60 s) |
| Proof of work | RandomX (CPU-friendly) |
| Emission | 18.13M main emission over ~8 years (about 17 CAMO per block at launch, falling smoothly), then a tail emission of 0.3 CAMO per block forever |
| Block-1 allocation | Disclosed and fixed by consensus (`src/cryptonote_core/camo_allocation.h`): 489,600 CAMO founder, 54,400 CAMO public marketing wallet (together 3.0% of the main emission), 96,000 CAMO provably burned. No sale of any kind. Details: `contrib/camo/ALLOCATION.md` |
| Genesis | The genesis reward goes to a key nobody holds and is burned |
| Address prefix | `C...` (stagenet `Q...`, testnet `K...`/`L...`) |
| Ports | P2P 19740, RPC 19741, ZMQ 19742 (testnet 297xx, stagenet 397xx) |
| Binaries | `camod`, `camo-wallet-cli`, `camo-wallet-rpc` |

## Build

Prebuilt, signed and reproducible binaries are on the releases page; check them with https://camocoin.org/verify.html.
To build from source on Ubuntu 24.04:

```
sudo apt install build-essential cmake pkg-config libssl-dev libzmq3-dev libunbound-dev \
  libsodium-dev libunwind8-dev liblzma-dev libreadline-dev libexpat1-dev libpgm-dev \
  libhidapi-dev libusb-1.0-0-dev libprotobuf-dev protobuf-compiler libudev-dev libboost-all-dev
git clone --recurse-submodules https://github.com/thedifference7717-sys/camo.git && cd camo
mkdir -p build/release && cd build/release
cmake -DARCH=x86-64 -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTS=OFF -DUSE_DEVICE_TREZOR=OFF ../..
make -j$(nproc) daemon simplewallet wallet_rpc_server
```

Use `-DARCH=armv8-a` on ARM. Binaries end up in `build/release/bin`.

## Reproducible builds

Release binaries are built with gitian (`contrib/gitian`, see `contrib/gitian/DOCKRUN.md`). Anyone can rebuild a
release and compare hashes; signed build results are published in
https://github.com/thedifference7717-sys/camo-gitian.sigs.

## License

BSD-3-Clause, see [LICENSE](LICENSE). CAMO keeps the Monero Project's and the CryptoNote developers' copyright notices.
